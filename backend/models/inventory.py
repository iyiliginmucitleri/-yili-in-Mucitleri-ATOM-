"""
Envanter veri modelleri
"""
from datetime import datetime
from bson import ObjectId

class InventoryModel:
    """Envanter veri modeli"""
    
    # Atölye türleri
    WORKSHOPS = [
        "Necmettin Erbakan Teknoloji Atölyesi",
        "Aksaray Hanımlar Binası",
        "Diğer"
    ]
    
    # Envanter kategorileri
    CATEGORIES = [
        "Elektronik",
        "El Aletleri",
        "Bilgisayar ve Yazılım",
        "Malzeme",
        "Mobilya",
        "Diğer"
    ]
    
    # Envanter durumları
    CONDITION = ["Yeni", "İyi", "Orta", "Bakım Gerekli", "Arızalı"]
    
    # Ödünç durumları
    BORROW_STATUS = ["Mevcut", "Ödünç Verildi", "Bakımda", "Kayıp"]
    
    @staticmethod
    def create_item(data):
        """Yeni envanter öğesi oluştur"""
        return {
            "name": data.get("name"),
            "category": data.get("category"),
            "workshop": data.get("workshop"),
            "quantity": int(data.get("quantity", 1)),
            "unit": data.get("unit", "Adet"),
            "condition": data.get("condition", "İyi"),
            "status": data.get("status", "Mevcut"),
            "location": data.get("location", ""),
            "description": data.get("description", ""),
            "serialNumber": data.get("serialNumber", ""),
            "purchaseDate": data.get("purchaseDate"),
            "purchasePrice": float(data.get("purchasePrice", 0)),
            "supplier": data.get("supplier", ""),
            "imageUrl": data.get("imageUrl", ""),
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": data.get("createdBy"),
            "lastCheckedDate": None,
            "lastCheckedBy": None
        }
    
    @staticmethod
    def create_borrow_record(data):
        """Ödünç alma kaydı oluştur"""
        return {
            "itemId": data.get("itemId"),
            "itemName": data.get("itemName"),
            "borrowerName": data.get("borrowerName"),
            "borrowerEmail": data.get("borrowerEmail"),
            "borrowerPhone": data.get("borrowerPhone", ""),
            "department": data.get("department", ""),
            "quantity": int(data.get("quantity", 1)),
            "borrowDate": datetime.utcnow(),
            "expectedReturnDate": data.get("expectedReturnDate"),
            "actualReturnDate": None,
            "borrowPhotos": data.get("borrowPhotos", []),
            "returnPhotos": data.get("returnPhotos", []),
            "borrowCondition": data.get("borrowCondition", "İyi"),
            "returnCondition": None,
            "notes": data.get("notes", ""),
            "status": "active",  # active, returned, overdue
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "approvedBy": data.get("approvedBy"),
            "returnedBy": None
        }
    
    @staticmethod
    def create_monthly_check(data):
        """Aylık kontrol kaydı oluştur"""
        return {
            "workshop": data.get("workshop"),
            "checkDate": datetime.utcnow(),
            "checkedBy": data.get("checkedBy"),
            "items": data.get("items", []),  # [{itemId, name, expectedQty, actualQty, condition, notes}]
            "totalItems": len(data.get("items", [])),
            "discrepancies": data.get("discrepancies", []),
            "notes": data.get("notes", ""),
            "status": "completed",
            "createdAt": datetime.utcnow()
        }
    
    @staticmethod
    def validate_item(data):
        """Envanter öğesi verilerini doğrula"""
        required_fields = ["name", "category", "workshop", "quantity"]
        for field in required_fields:
            if not data.get(field):
                return False, f"{field} alanı gereklidir"
        
        if data.get("category") not in InventoryModel.CATEGORIES:
            return False, "Geçersiz kategori"
        
        if data.get("workshop") not in InventoryModel.WORKSHOPS:
            return False, "Geçersiz atölye"
        
        try:
            quantity = int(data.get("quantity", 0))
            if quantity < 0:
                return False, "Miktar negatif olamaz"
        except ValueError:
            return False, "Geçersiz miktar"
        
        return True, None
    
    @staticmethod
    def validate_borrow(data):
        """Ödünç alma verilerini doğrula"""
        required_fields = ["itemId", "itemName", "borrowerName", "borrowerEmail", "quantity", "expectedReturnDate"]
        for field in required_fields:
            if not data.get(field):
                return False, f"{field} alanı gereklidir"
        
        try:
            quantity = int(data.get("quantity", 0))
            if quantity <= 0:
                return False, "Miktar sıfırdan büyük olmalıdır"
        except ValueError:
            return False, "Geçersiz miktar"
        
        return True, None
