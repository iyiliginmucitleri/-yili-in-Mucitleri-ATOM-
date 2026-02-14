"""
Envanter sistemi için örnek veri oluşturma scripti
"""
import os
from pymongo import MongoClient
from datetime import datetime, timedelta
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv()

MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.environ.get("DB_NAME", "ihh")

# MongoDB bağlantısı
client = MongoClient(MONGODB_URI)
db = client[DB_NAME]

def setup_inventory_data():
    """Örnek envanter verilerini oluştur"""
    
    print("📦 Envanter örnek verileri oluşturuluyor...")
    
    # Mevcut verileri temizle (opsiyonel)
    # db.inventory.delete_many({})
    # db.inventory_borrows.delete_many({})
    # db.inventory_monthly_checks.delete_many({})
    
    # 1. Örnek envanter öğeleri
    sample_items = [
        {
            "name": "Arduino Uno R3",
            "category": "Elektronik",
            "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
            "quantity": 15,
            "unit": "Adet",
            "condition": "İyi",
            "status": "Mevcut",
            "location": "Raf 3, Çekmece 2",
            "description": "Arduino Uno R3 geliştirme kartı - Mikroişlemci tabanlı projeler için",
            "serialNumber": "ARD-UNO-001",
            "purchaseDate": "2024-01-15",
            "purchasePrice": 250.00,
            "supplier": "Robotistan",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": datetime.utcnow() - timedelta(days=5),
            "lastCheckedBy": "manager@ihh.org"
        },
        {
            "name": "Raspberry Pi 4 Model B",
            "category": "Bilgisayar ve Yazılım",
            "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
            "quantity": 8,
            "unit": "Adet",
            "condition": "Yeni",
            "status": "Mevcut",
            "location": "Raf 1, Çekmece 1",
            "description": "Raspberry Pi 4 Model B (4GB RAM) - Programlama ve IoT projeleri için",
            "serialNumber": "RPI4-001",
            "purchaseDate": "2024-01-20",
            "purchasePrice": 850.00,
            "supplier": "Pi Shop",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": None,
            "lastCheckedBy": None
        },
        {
            "name": "Matkap - Bosch GSB 13 RE",
            "category": "El Aletleri",
            "workshop": "Aksaray Hanımlar Binası",
            "quantity": 3,
            "unit": "Adet",
            "condition": "İyi",
            "status": "Mevcut",
            "location": "Dolap 2",
            "description": "Darbeli matkap - Ağaç ve metal için",
            "serialNumber": "MAT-001",
            "purchaseDate": "2023-12-10",
            "purchasePrice": 1200.00,
            "supplier": "Teknik Market",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": datetime.utcnow() - timedelta(days=10),
            "lastCheckedBy": "manager@ihh.org"
        },
        {
            "name": "LED Strip 5050",
            "category": "Elektronik",
            "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
            "quantity": 20,
            "unit": "Metre",
            "condition": "İyi",
            "status": "Mevcut",
            "location": "Raf 5",
            "description": "RGB LED şerit - 12V",
            "serialNumber": "LED-5050-001",
            "purchaseDate": "2024-01-05",
            "purchasePrice": 15.00,
            "supplier": "Elektronik Dünyası",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": None,
            "lastCheckedBy": None
        },
        {
            "name": "3D Yazıcı - Creality Ender 3",
            "category": "Elektronik",
            "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
            "quantity": 2,
            "unit": "Adet",
            "condition": "İyi",
            "status": "Mevcut",
            "location": "Masa 1",
            "description": "FDM 3D Yazıcı - PLA/ABS uyumlu",
            "serialNumber": "3DP-ENDER3-001",
            "purchaseDate": "2023-11-20",
            "purchasePrice": 4500.00,
            "supplier": "3D Teknoloji",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": datetime.utcnow() - timedelta(days=3),
            "lastCheckedBy": "manager@ihh.org"
        },
        {
            "name": "Lehimleme İstasyonu",
            "category": "El Aletleri",
            "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
            "quantity": 5,
            "unit": "Adet",
            "condition": "İyi",
            "status": "Mevcut",
            "location": "Masa 2",
            "description": "Dijital ekranlı lehimleme istasyonu",
            "serialNumber": "LEHIM-001",
            "purchaseDate": "2023-10-15",
            "purchasePrice": 650.00,
            "supplier": "Elektronik Market",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": datetime.utcnow() - timedelta(days=7),
            "lastCheckedBy": "manager@ihh.org"
        },
        {
            "name": "Toplantı Masası",
            "category": "Mobilya",
            "workshop": "Aksaray Hanımlar Binası",
            "quantity": 4,
            "unit": "Adet",
            "condition": "İyi",
            "status": "Mevcut",
            "location": "Alt kat toplantı salonu",
            "description": "Büyük toplantı masası - 8 kişilik",
            "serialNumber": "MOB-MASA-001",
            "purchaseDate": "2023-09-01",
            "purchasePrice": 2500.00,
            "supplier": "Ofis Mobilya",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": datetime.utcnow() - timedelta(days=15),
            "lastCheckedBy": "manager@ihh.org"
        },
        {
            "name": "Projeksiyon Cihazı - Epson EB-X41",
            "category": "Elektronik",
            "workshop": "Aksaray Hanımlar Binası",
            "quantity": 2,
            "unit": "Adet",
            "condition": "İyi",
            "status": "Mevcut",
            "location": "Dolap 1",
            "description": "Taşınabilir projeksiyon cihazı - HDMI uyumlu",
            "serialNumber": "PROJ-001",
            "purchaseDate": "2023-08-20",
            "purchasePrice": 5500.00,
            "supplier": "Teknoloji Mağazası",
            "imageUrl": "",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "createdBy": "admin@ihh.org",
            "lastCheckedDate": datetime.utcnow() - timedelta(days=20),
            "lastCheckedBy": "manager@ihh.org"
        }
    ]
    
    # Verileri ekle
    if db.inventory.count_documents({}) == 0:
        result = db.inventory.insert_many(sample_items)
        print(f"✅ {len(result.inserted_ids)} envanter öğesi eklendi")
    else:
        print("ℹ️  Envanter verileri zaten mevcut")
    
    # 2. Örnek kullanıcı rollerini güncelle
    print("\n👥 Kullanıcı rolleri kontrol ediliyor...")
    
    # Admin kullanıcı
    admin_user = db.users.find_one({"email": "admin@ihh.org"})
    if not admin_user:
        db.users.insert_one({
            "name": "Admin Kullanıcı",
            "email": "admin@ihh.org",
            "passwordHash": generate_password_hash("admin123"),
            "role": "admin",
            "enrolledCourses": [],
            "createdAt": datetime.now().isoformat()
        })
        print("✅ Admin kullanıcı oluşturuldu (Email: admin@ihh.org, Şifre: admin123)")
    else:
        # Mevcut kullanıcıyı güncelle (passwordHash ekle ve rol ayarla)
        db.users.update_one(
            {"email": "admin@ihh.org"},
            {"$set": {"role": "admin", "passwordHash": generate_password_hash("admin123")}}
        )
        print("✅ admin@ihh.org kullanıcısı güncellendi (Şifre: admin123)")
    
    # Atölye sorumlusu
    manager_user = db.users.find_one({"email": "manager@ihh.org"})
    if not manager_user:
        db.users.insert_one({
            "name": "Atölye Sorumlusu",
            "email": "manager@ihh.org",
            "passwordHash": generate_password_hash("manager123"),
            "role": "workshop_manager",
            "enrolledCourses": [],
            "createdAt": datetime.now().isoformat()
        })
        print("✅ Atölye sorumlusu oluşturuldu (Email: manager@ihh.org, Şifre: manager123)")
    else:
        # Mevcut kullanıcıyı güncelle (passwordHash ekle ve rol ayarla)
        db.users.update_one(
            {"email": "manager@ihh.org"},
            {"$set": {"role": "workshop_manager", "passwordHash": generate_password_hash("manager123")}}
        )
        print("✅ manager@ihh.org kullanıcısı güncellendi (Şifre: manager123)")
    
    print("\n🎉 Örnek veriler başarıyla oluşturuldu!")
    print("\n📝 Giriş Bilgileri:")
    print("   Admin:")
    print("   - Email: admin@ihh.org")
    print("   - Şifre: admin123")
    print("\n   Atölye Sorumlusu:")
    print("   - Email: manager@ihh.org")
    print("   - Şifre: manager123")

if __name__ == "__main__":
    setup_inventory_data()
