"""
Envanter iş mantığı servisleri
"""
from datetime import datetime, timedelta
from bson import ObjectId
from models.inventory import InventoryModel

class InventoryService:
    """Envanter yönetim servisleri"""
    
    def __init__(self, db):
        self.db = db
        self.inventory_collection = db.inventory
        self.borrow_collection = db.inventory_borrows
        self.monthly_checks_collection = db.inventory_monthly_checks
    
    # ============ Envanter Öğeleri ============
    
    def get_all_items(self, filters=None):
        """Tüm envanter öğelerini getir"""
        query = {}
        
        if filters:
            if filters.get("workshop"):
                query["workshop"] = filters["workshop"]
            if filters.get("category"):
                query["category"] = filters["category"]
            if filters.get("status"):
                query["status"] = filters["status"]
            if filters.get("search"):
                search_term = filters["search"]
                query["$or"] = [
                    {"name": {"$regex": search_term, "$options": "i"}},
                    {"description": {"$regex": search_term, "$options": "i"}},
                    {"serialNumber": {"$regex": search_term, "$options": "i"}}
                ]
        
        items = list(self.inventory_collection.find(query).sort("name", 1))
        
        for item in items:
            item["_id"] = str(item["_id"])
        
        return items
    
    def get_item_by_id(self, item_id):
        """ID'ye göre envanter öğesini getir"""
        try:
            item = self.inventory_collection.find_one({"_id": ObjectId(item_id)})
            if item:
                item["_id"] = str(item["_id"])
                # Aktif ödünç kayıtlarını da getir
                borrows = list(self.borrow_collection.find({
                    "itemId": item_id,
                    "status": "active"
                }))
                for borrow in borrows:
                    borrow["_id"] = str(borrow["_id"])
                item["activeBorrows"] = borrows
            return item
        except Exception as e:
            return None
    
    def create_item(self, data, user_email):
        """Yeni envanter öğesi oluştur"""
        # Validasyon
        is_valid, error = InventoryModel.validate_item(data)
        if not is_valid:
            return None, error
        
        # Kullanıcı bilgisini ekle
        data["createdBy"] = user_email
        
        item = InventoryModel.create_item(data)
        result = self.inventory_collection.insert_one(item)
        
        item["_id"] = str(result.inserted_id)
        return item, None
    
    def update_item(self, item_id, data, user_email):
        """Envanter öğesini güncelle"""
        try:
            # _id immutable; frontend'ten gelebilecek _id'yi temizle
            if "_id" in data:
                data = {k: v for k, v in data.items() if k != "_id"}
            data["updatedAt"] = datetime.utcnow()
            
            result = self.inventory_collection.update_one(
                {"_id": ObjectId(item_id)},
                {"$set": data}
            )
            
            if result.matched_count == 0:
                return None, "Öğe bulunamadı"
            
            return self.get_item_by_id(item_id), None
        except Exception as e:
            return None, str(e)
    
    def delete_item(self, item_id):
        """Envanter öğesini sil"""
        try:
            # Aktif ödünç kaydı varsa silmeye izin verme
            active_borrows = self.borrow_collection.count_documents({
                "itemId": item_id,
                "status": "active"
            })
            
            if active_borrows > 0:
                return False, "Bu öğenin aktif ödünç kaydı var, silinemez"
            
            result = self.inventory_collection.delete_one({"_id": ObjectId(item_id)})
            
            if result.deleted_count == 0:
                return False, "Öğe bulunamadı"
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    # ============ Ödünç İşlemleri ============
    
    def create_borrow(self, data, user_email):
        """Yeni ödünç kaydı oluştur"""
        # Validasyon
        is_valid, error = InventoryModel.validate_borrow(data)
        if not is_valid:
            return None, error
        
        # Öğenin mevcut olup olmadığını kontrol et
        item = self.get_item_by_id(data["itemId"])
        if not item:
            return None, "Öğe bulunamadı"
        
        # Yeterli stok var mı kontrol et
        borrowed_qty = self.get_borrowed_quantity(data["itemId"])
        available_qty = item["quantity"] - borrowed_qty
        
        if available_qty < int(data["quantity"]):
            return None, f"Yetersiz stok. Mevcut: {available_qty}"
        
        data["approvedBy"] = user_email
        borrow = InventoryModel.create_borrow_record(data)
        result = self.borrow_collection.insert_one(borrow)
        
        # Öğe durumunu güncelle
        if available_qty == int(data["quantity"]):
            self.inventory_collection.update_one(
                {"_id": ObjectId(data["itemId"])},
                {"$set": {"status": "Ödünç Verildi", "updatedAt": datetime.utcnow()}}
            )
        
        borrow["_id"] = str(result.inserted_id)
        return borrow, None
    
    def return_item(self, borrow_id, data, user_email):
        """Ödünç alınan öğeyi iade et"""
        try:
            borrow = self.borrow_collection.find_one({"_id": ObjectId(borrow_id)})
            if not borrow:
                return None, "Ödünç kaydı bulunamadı"
            
            if borrow["status"] != "active":
                return None, "Bu ödünç kaydı zaten kapatılmış"
            
            update_data = {
                "actualReturnDate": datetime.utcnow(),
                "returnPhotos": data.get("returnPhotos", []),
                "returnCondition": data.get("returnCondition", "İyi"),
                "status": "returned",
                "returnedBy": user_email,
                "updatedAt": datetime.utcnow()
            }
            
            if data.get("returnNotes"):
                update_data["returnNotes"] = data["returnNotes"]
            
            self.borrow_collection.update_one(
                {"_id": ObjectId(borrow_id)},
                {"$set": update_data}
            )
            
            # Öğe durumunu güncelle
            borrowed_qty = self.get_borrowed_quantity(borrow["itemId"])
            if borrowed_qty == 0:
                self.inventory_collection.update_one(
                    {"_id": ObjectId(borrow["itemId"])},
                    {"$set": {"status": "Mevcut", "updatedAt": datetime.utcnow()}}
                )
            
            borrow.update(update_data)
            borrow["_id"] = str(borrow["_id"])
            return borrow, None
        except Exception as e:
            return None, str(e)
    
    def get_all_borrows(self, filters=None):
        """Tüm ödünç kayıtlarını getir"""
        query = {}
        
        if filters:
            if filters.get("status"):
                query["status"] = filters["status"]
            if filters.get("itemId"):
                query["itemId"] = filters["itemId"]
            if filters.get("borrowerEmail"):
                query["borrowerEmail"] = filters["borrowerEmail"]
        
        borrows = list(self.borrow_collection.find(query).sort("borrowDate", -1))
        
        for borrow in borrows:
            borrow["_id"] = str(borrow["_id"])
        
        return borrows
    
    def get_borrowed_quantity(self, item_id):
        """Bir öğenin ödünç verilen miktarını hesapla"""
        pipeline = [
            {"$match": {"itemId": item_id, "status": "active"}},
            {"$group": {"_id": None, "total": {"$sum": "$quantity"}}}
        ]
        
        result = list(self.borrow_collection.aggregate(pipeline))
        return result[0]["total"] if result else 0
    
    # ============ Aylık Kontroller ============
    
    def create_monthly_check(self, data, user_email):
        """Aylık kontrol kaydı oluştur"""
        data["checkedBy"] = user_email
        check = InventoryModel.create_monthly_check(data)
        
        result = self.monthly_checks_collection.insert_one(check)
        
        # Kontrol edilen öğelerin son kontrol tarihini güncelle
        for item in data.get("items", []):
            self.inventory_collection.update_one(
                {"_id": ObjectId(item["itemId"])},
                {
                    "$set": {
                        "lastCheckedDate": datetime.utcnow(),
                        "lastCheckedBy": user_email,
                        "updatedAt": datetime.utcnow()
                    }
                }
            )
        
        check["_id"] = str(result.inserted_id)
        return check, None
    
    def get_monthly_checks(self, workshop=None, limit=10):
        """Aylık kontrol kayıtlarını getir"""
        query = {}
        if workshop:
            query["workshop"] = workshop
        
        checks = list(self.monthly_checks_collection.find(query).sort("checkDate", -1).limit(limit))
        
        for check in checks:
            check["_id"] = str(check["_id"])
        
        return checks
    
    # ============ İstatistikler ============
    
    def get_statistics(self, workshop=None):
        """Envanter istatistikleri"""
        query = {}
        if workshop:
            query["workshop"] = workshop
        
        total_items = self.inventory_collection.count_documents(query)
        
        # Kategoriye göre dağılım
        category_pipeline = [
            {"$match": query},
            {"$group": {"_id": "$category", "count": {"$sum": 1}, "totalValue": {"$sum": "$purchasePrice"}}}
        ]
        categories = list(self.inventory_collection.aggregate(category_pipeline))
        
        # Durum dağılımı
        status_pipeline = [
            {"$match": query},
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]
        statuses = list(self.inventory_collection.aggregate(status_pipeline))
        
        # Aktif ödünç sayısı
        active_borrows = self.borrow_collection.count_documents({"status": "active"})
        
        # Gecikmiş ödünçler
        overdue_borrows = self.borrow_collection.count_documents({
            "status": "active",
            "expectedReturnDate": {"$lt": datetime.utcnow().isoformat()}
        })
        
        return {
            "totalItems": total_items,
            "categoryDistribution": categories,
            "statusDistribution": statuses,
            "activeBorrows": active_borrows,
            "overdueBorrows": overdue_borrows
        }
