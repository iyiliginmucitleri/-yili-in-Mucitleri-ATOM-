"""
Randevu form doğrulaması ve şemaları
"""

class AppointmentSchema:
    """Randevu veri doğrulama şemaları"""
    
    @staticmethod
    def validate_tech_lab_appointment(data):
        """Atölye randevusu doğrulaması"""
        errors = {}
        
        # Gerekli alanlar
        if not data.get("full_name") or not isinstance(data.get("full_name"), str):
            errors["full_name"] = "Geçerli ad/soyad gerekli"
        
        if not data.get("purpose") or not isinstance(data.get("purpose"), str):
            errors["purpose"] = "Geçerli amaç gerekli"
        
        if not data.get("appointment_date") or not isinstance(data.get("appointment_date"), str):
            errors["appointment_date"] = "Geçerli tarih gerekli"
        
        if not data.get("appointment_time") or not isinstance(data.get("appointment_time"), str):
            errors["appointment_time"] = "Geçerli saat gerekli"
        
        if not data.get("participant_count") or not isinstance(data.get("participant_count"), int):
            errors["participant_count"] = "Geçerli kişi sayısı gerekli"
        
        if data.get("participant_count", 0) < 1:
            errors["participant_count"] = "En az 1 kişi olmalı"
        
        # İsteğe bağlı alanlar
        team_members = data.get("team_members", [])
        if not isinstance(team_members, list):
            errors["team_members"] = "Takım üyeleri liste olmalı"
        
        if errors:
            return {"valid": False, "errors": errors}
        
        return {"valid": True}
    
    @staticmethod
    def validate_aksaray_appointment(data):
        """Aksaray Binası randevusu doğrulaması"""
        errors = {}
        
        # Kişi bilgileri
        if not data.get("first_name") or not isinstance(data.get("first_name"), str):
            errors["first_name"] = "Geçerli ad gerekli"
        
        if not data.get("last_name") or not isinstance(data.get("last_name"), str):
            errors["last_name"] = "Geçerli soyad gerekli"
        
        if not data.get("phone") or not isinstance(data.get("phone"), str):
            errors["phone"] = "Geçerli telefon numarası gerekli"
        
        if not data.get("email") or not isinstance(data.get("email"), str):
            errors["email"] = "Geçerli e-posta adresi gerekli"
        
        # Etkinlik türü
        event_types = ["Toplantı", "Eğitim", "Seminer", "Atölye", "Diğer"]
        if not data.get("event_type") or data.get("event_type") not in event_types:
            errors["event_type"] = f"Etkinlik türü şu seçeneklerden biri olmalı: {', '.join(event_types)}"
        
        # Birim Sorumlusu Haberi
        if data.get("unit_responsible_notification") not in ["Var", "Yok"]:
            errors["unit_responsible_notification"] = "Birim Sorumlusu Haberi 'Var' veya 'Yok' olmalı"
        
        # Katılımcı sayısı
        if not data.get("participant_count") or not isinstance(data.get("participant_count"), int):
            errors["participant_count"] = "Geçerli katılımcı sayısı gerekli"
        
        if data.get("participant_count", 0) < 1:
            errors["participant_count"] = "En az 1 katılımcı olmalı"
        
        # Salon
        room_options = ["room_1", "room_2", "room_3", "room_4", "room_5"]
        if not data.get("requested_room") or data.get("requested_room") not in room_options:
            errors["requested_room"] = f"Geçerli salon seçimi gerekli"
        
        # Birim
        units = [
            "Teşkilatlanma", "1. bölge", "2. bölge", "3. bölge",
            "Eğitim", "Sosyal faaliyet", "Teknoloji (Atom)",
            "İHH Çocuk", "Ortaokul", "Lise", "Aktif Gençlik",
            "Gönüllü Birimi", "Tanıtım ve Medya", "Sekreterya",
            "Proje ve Fon", "Diğer"
        ]
        if not data.get("requesting_unit") or data.get("requesting_unit") not in units:
            errors["requesting_unit"] = "Geçerli birim seçimi gerekli"
        
        # Talep eden kişi
        if not data.get("requesting_person") or not isinstance(data.get("requesting_person"), str):
            errors["requesting_person"] = "Talep eden kişi bilgisi gerekli"
        
        # Talep sebebi
        if not data.get("request_reason") or not isinstance(data.get("request_reason"), str):
            errors["request_reason"] = "Talep sebebi gerekli"
        
        # Tarih & Saat
        if not data.get("appointment_date") or not isinstance(data.get("appointment_date"), str):
            errors["appointment_date"] = "Geçerli tarih gerekli"
        
        if not data.get("appointment_time") or not isinstance(data.get("appointment_time"), str):
            errors["appointment_time"] = "Geçerli saat gerekli"
        
        # Mutfak kullanımı
        if not isinstance(data.get("kitchen_use", False), bool):
            errors["kitchen_use"] = "Mutfak kullanımı boolean olmalı"
        
        if errors:
            return {"valid": False, "errors": errors}
        
        return {"valid": True}
