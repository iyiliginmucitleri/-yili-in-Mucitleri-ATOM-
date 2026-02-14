"""
Randevu hizmetleri - iş mantığı
"""
from datetime import datetime
from bson import ObjectId
from models.appointment import AppointmentModel

class AppointmentService:
    """Randevu işlemleri için hizmet sınıfı"""
    
    def __init__(self, db):
        """
        Veritabanı referansını başlat
        
        Args:
            db: MongoDB veritabanı nesnesi
        """
        self.db = db
        self.appointments_collection = db['appointments']
    
    # ============ TEKNOLOJİ ATÖLYESI RANDEVULARI ============
    
    def create_tech_lab_appointment(self, data):
        """Atölye randevusu oluştur"""
        try:
            appointment = AppointmentModel.create_tech_lab_appointment(data)
            result = self.appointments_collection.insert_one(appointment)
            appointment['_id'] = str(result.inserted_id)
            return {"success": True, "appointment": appointment}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_tech_lab_appointments(self, status=None, user_email=None):
        """Atölye randevularını getir"""
        try:
            query = {"type": "tech_lab"}
            
            if status:
                query["status"] = status
            
            if user_email:
                query["created_by"] = user_email
            
            appointments = list(self.appointments_collection.find(query).sort("appointment_date", -1))
            
            for apt in appointments:
                AppointmentModel.get_appointment_dict(apt)
            
            return {"success": True, "appointments": appointments}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_tech_lab_appointment_by_id(self, appointment_id):
        """ID'ye göre atölye randevusu getir"""
        try:
            appointment = self.appointments_collection.find_one({
                "_id": ObjectId(appointment_id),
                "type": "tech_lab"
            })
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            AppointmentModel.get_appointment_dict(appointment)
            return {"success": True, "appointment": appointment}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def update_tech_lab_appointment(self, appointment_id, data, user_email):
        """Atölye randevusu güncelle (sadece pending durumda)"""
        try:
            appointment = self.appointments_collection.find_one({
                "_id": ObjectId(appointment_id),
                "type": "tech_lab"
            })
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            if appointment["status"] != "pending":
                return {"success": False, "error": "Sadece beklemede olan randevular düzenlenebilir"}
            
            if appointment["created_by"] != user_email:
                return {"success": False, "error": "Bu randevuyu düzenleme yetkiniz yok"}
            
            update_data = {
                "full_name": data.get("full_name", appointment.get("full_name")),
                "purpose": data.get("purpose", appointment.get("purpose")),
                "team_members": data.get("team_members", appointment.get("team_members")),
                "appointment_date": data.get("appointment_date", appointment.get("appointment_date")),
                "appointment_time": data.get("appointment_time", appointment.get("appointment_time")),
                "participant_count": data.get("participant_count", appointment.get("participant_count")),
                "notes": data.get("notes", appointment.get("notes", "")),
                "updated_at": datetime.utcnow()
            }
            
            self.appointments_collection.update_one(
                {"_id": ObjectId(appointment_id)},
                {"$set": update_data}
            )
            
            return {"success": True, "message": "Randevu güncellendi"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def cancel_tech_lab_appointment(self, appointment_id, user_email):
        """Atölye randevusu iptal et"""
        try:
            appointment = self.appointments_collection.find_one({
                "_id": ObjectId(appointment_id),
                "type": "tech_lab"
            })
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            if appointment["created_by"] != user_email and appointment["status"] == "pending":
                return {"success": False, "error": "Bu randevuyu iptal etme yetkiniz yok"}
            
            self.appointments_collection.update_one(
                {"_id": ObjectId(appointment_id)},
                {"$set": {"status": "cancelled", "updated_at": datetime.utcnow()}}
            )
            
            return {"success": True, "message": "Randevu iptal edildi"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============ AKSARAY BINASI RANDEVULARI ============
    
    def create_aksaray_appointment(self, data):
        """Aksaray Binası randevusu oluştur"""
        try:
            appointment = AppointmentModel.create_aksaray_appointment(data)
            result = self.appointments_collection.insert_one(appointment)
            appointment['_id'] = str(result.inserted_id)
            return {"success": True, "appointment": appointment}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_aksaray_appointments(self, status=None, room_id=None, user_email=None):
        """Aksaray randevularını getir"""
        try:
            query = {"type": "aksaray_building"}
            
            if status:
                query["status"] = status
            
            if room_id:
                query["requested_room"] = room_id
            
            if user_email:
                query["created_by"] = user_email
            
            appointments = list(self.appointments_collection.find(query).sort("appointment_date", -1))
            
            for apt in appointments:
                AppointmentModel.get_appointment_dict(apt)
            
            return {"success": True, "appointments": appointments}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_aksaray_appointment_by_id(self, appointment_id):
        """ID'ye göre Aksaray randevusu getir"""
        try:
            appointment = self.appointments_collection.find_one({
                "_id": ObjectId(appointment_id),
                "type": "aksaray_building"
            })
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            AppointmentModel.get_appointment_dict(appointment)
            return {"success": True, "appointment": appointment}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def update_aksaray_appointment(self, appointment_id, data, user_email):
        """Aksaray randevusu güncelle (sadece pending durumda)"""
        try:
            appointment = self.appointments_collection.find_one({
                "_id": ObjectId(appointment_id),
                "type": "aksaray_building"
            })
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            if appointment["status"] != "pending":
                return {"success": False, "error": "Sadece beklemede olan randevular düzenlenebilir"}
            
            if appointment["created_by"] != user_email:
                return {"success": False, "error": "Bu randevuyu düzenleme yetkiniz yok"}
            
            update_data = {
                "first_name": data.get("first_name", appointment.get("first_name")),
                "last_name": data.get("last_name", appointment.get("last_name")),
                "phone": data.get("phone", appointment.get("phone")),
                "email": data.get("email", appointment.get("email")),
                "event_type": data.get("event_type", appointment.get("event_type")),
                "unit_responsible_notification": data.get("unit_responsible_notification", appointment.get("unit_responsible_notification")),
                "participant_count": data.get("participant_count", appointment.get("participant_count")),
                "requested_room": data.get("requested_room", appointment.get("requested_room")),
                "requesting_unit": data.get("requesting_unit", appointment.get("requesting_unit")),
                "requesting_person": data.get("requesting_person", appointment.get("requesting_person")),
                "request_reason": data.get("request_reason", appointment.get("request_reason")),
                "appointment_date": data.get("appointment_date", appointment.get("appointment_date")),
                "appointment_time": data.get("appointment_time", appointment.get("appointment_time")),
                "kitchen_use": data.get("kitchen_use", appointment.get("kitchen_use", False)),
                "other_preferences": data.get("other_preferences", appointment.get("other_preferences", "")),
                "updated_at": datetime.utcnow()
            }
            
            self.appointments_collection.update_one(
                {"_id": ObjectId(appointment_id)},
                {"$set": update_data}
            )
            
            return {"success": True, "message": "Randevu güncellendi"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def cancel_aksaray_appointment(self, appointment_id, user_email):
        """Aksaray randevusu iptal et"""
        try:
            appointment = self.appointments_collection.find_one({
                "_id": ObjectId(appointment_id),
                "type": "aksaray_building"
            })
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            if appointment["created_by"] != user_email and appointment["status"] == "pending":
                return {"success": False, "error": "Bu randevuyu iptal etme yetkiniz yok"}
            
            self.appointments_collection.update_one(
                {"_id": ObjectId(appointment_id)},
                {"$set": {"status": "cancelled", "updated_at": datetime.utcnow()}}
            )
            
            return {"success": True, "message": "Randevu iptal edildi"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============ ADMIN İŞLEMLERİ ============
    
    def approve_appointment(self, appointment_id, admin_email):
        """Randevuyu onayla (Admin)"""
        try:
            appointment = self.appointments_collection.find_one({"_id": ObjectId(appointment_id)})
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            if appointment["status"] != "pending":
                return {"success": False, "error": "Sadece beklemede olan randevular onaylanabilir"}
            
            self.appointments_collection.update_one(
                {"_id": ObjectId(appointment_id)},
                {
                    "$set": {
                        "status": "approved",
                        "approved_by": admin_email,
                        "approved_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            return {"success": True, "message": "Randevu onaylandı"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def reject_appointment(self, appointment_id, admin_email, reason=""):
        """Randevuyu reddet (Admin)"""
        try:
            appointment = self.appointments_collection.find_one({"_id": ObjectId(appointment_id)})
            
            if not appointment:
                return {"success": False, "error": "Randevu bulunamadı"}
            
            if appointment["status"] != "pending":
                return {"success": False, "error": "Sadece beklemede olan randevular reddedilebilir"}
            
            self.appointments_collection.update_one(
                {"_id": ObjectId(appointment_id)},
                {
                    "$set": {
                        "status": "rejected",
                        "approved_by": admin_email,
                        "approved_at": datetime.utcnow(),
                        "rejection_reason": reason,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            return {"success": True, "message": "Randevu reddedildi"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_all_appointments(self, appointment_type=None, status=None):
        """Tüm randevuları getir (Admin)"""
        try:
            query = {}
            
            if appointment_type:
                query["type"] = appointment_type
            
            if status:
                query["status"] = status
            
            appointments = list(self.appointments_collection.find(query).sort("appointment_date", -1))
            
            for apt in appointments:
                AppointmentModel.get_appointment_dict(apt)
            
            return {"success": True, "appointments": appointments}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_calendar_data(self, appointment_type=None, status="approved"):
        """Takvim için randevu verisi getir"""
        try:
            query = {"status": status}
            
            if appointment_type:
                query["type"] = appointment_type
            
            appointments = list(self.appointments_collection.find(query).sort("appointment_date", 1))
            
            calendar_events = []
            for apt in appointments:
                AppointmentModel.get_appointment_dict(apt)
                
                # Takvim olayı oluştur
                if apt["type"] == "tech_lab":
                    event = {
                        "_id": apt["_id"],
                        "title": f"{apt['full_name']} - {apt['facility_name']}",
                        "date": apt["appointment_date"],
                        "time": apt["appointment_time"],
                        "facility": "tech_lab",
                        "facility_name": apt["facility_name"],
                        "status": apt["status"]
                    }
                else:
                    event = {
                        "_id": apt["_id"],
                        "title": f"{apt['first_name']} {apt['last_name']} - {apt['facility_name']}",
                        "date": apt["appointment_date"],
                        "time": apt["appointment_time"],
                        "facility": "aksaray_building",
                        "facility_name": apt["facility_name"],
                        "room": apt.get("requested_room"),
                        "status": apt["status"]
                    }
                
                calendar_events.append(event)
            
            return {"success": True, "events": calendar_events}
        except Exception as e:
            return {"success": False, "error": str(e)}
