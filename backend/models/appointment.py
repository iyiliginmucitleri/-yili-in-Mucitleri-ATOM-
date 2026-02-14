"""
Randevu veri modelleri
"""
from datetime import datetime
from bson import ObjectId

class AppointmentModel:
    """Randevu veri modeli"""
    
    # Atölye türleri
    FACILITY_TYPES = {
        "tech_lab": "Necmettin Erbakan Teknoloji Atölyesi",
        "aksaray_building": "Aksaray Hanımlar Binası"
    }
    
    # Aksaray Binası odaları
    AKSARAY_ROOMS = [
        {"id": "room_1", "name": "Alt kat toplantı salonu", "capacity": 20},
        {"id": "room_2", "name": "Üst kat toplantı salonu", "capacity": 10},
        {"id": "room_3", "name": "Mescid", "capacity": 15},
        {"id": "room_4", "name": "Sanat atölyesi", "capacity": 15},
        {"id": "room_5", "name": "Diğer", "capacity": None}
    ]
    
    # Etkinlik türleri
    EVENT_TYPES = ["Toplantı", "Eğitim", "Seminer", "Atölye", "Diğer"]
    
    # Birim seçenekleri
    UNITS = [
        "Teşkilatlanma",
        "1. bölge",
        "2. bölge",
        "3. bölge",
        "Eğitim",
        "Sosyal faaliyet",
        "Teknoloji (Atom)",
        "İHH Çocuk",
        "Ortaokul",
        "Lise",
        "Aktif Gençlik",
        "Gönüllü Birimi",
        "Tanıtım ve Medya",
        "Sekreterya",
        "Proje ve Fon",
        "Diğer"
    ]
    
    # Randevu durumları
    STATUSES = ["pending", "approved", "rejected", "cancelled"]
    
    @staticmethod
    def create_tech_lab_appointment(data):
        """Necmettin Erbakan Teknoloji Atölyesi randevusu oluştur"""
        return {
            "_id": ObjectId(),
            "type": "tech_lab",
            "facility_name": AppointmentModel.FACILITY_TYPES["tech_lab"],
            "full_name": data.get("full_name"),
            "purpose": data.get("purpose"),
            "team_members": data.get("team_members", []),
            "appointment_date": data.get("appointment_date"),
            "appointment_time": data.get("appointment_time"),
            "participant_count": data.get("participant_count"),
            "notes": data.get("notes", ""),
            "status": "pending",
            "created_by": data.get("created_by"),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "approved_by": None,
            "approved_at": None,
            "rejection_reason": None
        }
    
    @staticmethod
    def create_aksaray_appointment(data):
        """Aksaray Hanımlar Binası randevusu oluştur"""
        return {
            "_id": ObjectId(),
            "type": "aksaray_building",
            "facility_name": AppointmentModel.FACILITY_TYPES["aksaray_building"],
            "first_name": data.get("first_name"),
            "last_name": data.get("last_name"),
            "phone": data.get("phone"),
            "email": data.get("email"),
            "event_type": data.get("event_type"),  # Toplantı, Eğitim, Seminer, Atölye, Diğer
            "unit_responsible_notification": data.get("unit_responsible_notification"),  # Var/Yok
            "participant_count": data.get("participant_count"),
            "requested_room": data.get("requested_room"),  # Room ID
            "requesting_unit": data.get("requesting_unit"),
            "requesting_person": data.get("requesting_person"),
            "request_reason": data.get("request_reason"),
            "appointment_date": data.get("appointment_date"),
            "appointment_time": data.get("appointment_time"),
            "kitchen_use": data.get("kitchen_use", False),  # Mutfak kullanacak mı?
            "other_preferences": data.get("other_preferences", ""),
            "status": "pending",
            "created_by": data.get("created_by"),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "approved_by": None,
            "approved_at": None,
            "rejection_reason": None
        }
    
    @staticmethod
    def get_appointment_dict(mongo_doc):
        """MongoDB dökümanını JSON-serializable hale getir"""
        if mongo_doc:
            mongo_doc['_id'] = str(mongo_doc.get('_id', ''))
            if isinstance(mongo_doc.get('created_at'), datetime):
                mongo_doc['created_at'] = mongo_doc['created_at'].isoformat()
            if isinstance(mongo_doc.get('updated_at'), datetime):
                mongo_doc['updated_at'] = mongo_doc['updated_at'].isoformat()
            if isinstance(mongo_doc.get('approved_at'), datetime):
                mongo_doc['approved_at'] = mongo_doc['approved_at'].isoformat()
        return mongo_doc
