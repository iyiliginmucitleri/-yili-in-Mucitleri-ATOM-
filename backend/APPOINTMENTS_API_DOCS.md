"""
Randevu Sistemi API Dokumentasyonu

Base URL: http://localhost:5000/api/appointments

Tüm endpoints'ler Bearer token gerektirir:
Header: Authorization: Bearer <token>
"""

# ============ TECHNOLOJİ ATÖLYESI ============

# 1. Atölye Randevusu Oluştur
# POST /api/appointments/tech-lab
# Örnek Body:
{
    "full_name": "Ahmet Yılmaz",
    "purpose": "Yazılım Geliştirme Projesi",
    "team_members": ["Ali", "Ayşe", "Bekir"],
    "appointment_date": "2025-02-15",
    "appointment_time": "14:00",
    "participant_count": 3,
    "notes": "Elektrik tesisatı denetimi gerekli"
}

# 2. Atölye Randevularını Listele
# GET /api/appointments/tech-lab
# Parametreler:
#   - status: pending, approved, rejected, cancelled (opsiyonel)
# Örnek: GET /api/appointments/tech-lab?status=approved

# 3. Atölye Randevusu Detay
# GET /api/appointments/tech-lab/<appointment_id>

# 4. Atölye Randevusu Güncelle (Sadece pending ve kendi randevusu)
# PUT /api/appointments/tech-lab/<appointment_id>
# Örnek Body:
{
    "full_name": "Ahmet Yılmaz Güncellenmiş",
    "appointment_time": "15:00"
}

# 5. Atölye Randevusu İptal
# PUT /api/appointments/tech-lab/<appointment_id>/cancel

# ============ AKSARAY BINASI ============

# 1. Aksaray Randevusu Oluştur
# POST /api/appointments/aksaray
# Örnek Body:
{
    "first_name": "Fatih",
    "last_name": "Kara",
    "phone": "05551234567",
    "email": "fatih.kara@example.com",
    "event_type": "Toplantı",
    "unit_responsible_notification": "Var",
    "participant_count": 15,
    "requested_room": "room_1",
    "requesting_unit": "Eğitim",
    "requesting_person": "Fatih Kara",
    "request_reason": "Yıllık planlama toplantısı yapılacak",
    "appointment_date": "2025-02-20",
    "appointment_time": "10:00",
    "kitchen_use": true,
    "other_preferences": "Projeksiyon cihazı gerekli"
}

# 2. Aksaray Randevularını Listele
# GET /api/appointments/aksaray
# Parametreler:
#   - status: pending, approved, rejected, cancelled (opsiyonel)
#   - room_id: room_1, room_2, room_3, room_4, room_5 (opsiyonel)
# Örnek: GET /api/appointments/aksaray?status=approved&room_id=room_1

# 3. Aksaray Randevusu Detay
# GET /api/appointments/aksaray/<appointment_id>

# 4. Aksaray Randevusu Güncelle (Sadece pending ve kendi randevusu)
# PUT /api/appointments/aksaray/<appointment_id>

# 5. Aksaray Randevusu İptal
# PUT /api/appointments/aksaray/<appointment_id>/cancel

# ============ ADMIN İŞLEMLERİ (Admin yetkisi gerekli) ============

# 1. Randevuyu Onayla
# PUT /api/appointments/<appointment_id>/approve

# 2. Randevuyu Reddet
# PUT /api/appointments/<appointment_id>/reject
# Örnek Body:
{
    "reason": "Salon önceden rezerve edilmiş"
}

# 3. Tüm Randevuları Listele
# GET /api/appointments/admin/all
# Parametreler:
#   - type: tech_lab, aksaray_building (opsiyonel)
#   - status: pending, approved, rejected, cancelled (opsiyonel)

# ============ TAKVIM ============

# 1. Onaylanmış Randevuları Takvim İçin Getir
# GET /api/appointments/calendar
# Parametreler:
#   - type: tech_lab, aksaray_building (opsiyonel)

# ============ SABITLER ============

# 1. Aksaray Binası Odalarını Getir
# GET /api/appointments/data/rooms
# Döner:
{
    "rooms": [
        {"id": "room_1", "name": "Alt kat toplantı salonu", "capacity": 20},
        {"id": "room_2", "name": "Üst kat toplantı salonu", "capacity": 10},
        {"id": "room_3", "name": "Mescid", "capacity": 15},
        {"id": "room_4", "name": "Sanat atölyesi", "capacity": 15},
        {"id": "room_5", "name": "Diğer", "capacity": null}
    ]
}

# 2. Birim Seçeneklerini Getir
# GET /api/appointments/data/units

# 3. Etkinlik Türlerini Getir
# GET /api/appointments/data/event-types

# ============ HATA KODLARI ============
# 200: Başarılı
# 201: Oluşturuldu
# 400: Hatalı istek (doğrulama hatası vb.)
# 401: Geçersiz token
# 403: Yetki yok (Admin işlemi için normal kullanıcı vb.)
# 404: Kaynak bulunamadı
# 503: Veritabanı bağlantısı yok
