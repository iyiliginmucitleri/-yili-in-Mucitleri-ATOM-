# Envanter Yönetim Sistemi - Kurulum ve Kullanım Rehberi

## 📋 Genel Bakış

Envanter yönetim sistemi, atölyelerdeki malzemelerin takibi, ödünç işlemleri ve aylık kontroller için geliştirilmiş kapsamlı bir yönetim aracıdır.

## ✨ Özellikler

### 1. Envanter Yönetimi
- ✅ Malzeme ekleme, düzenleme, silme
- ✅ Kategori ve atölye bazlı filtreleme
- ✅ Detaylı envanter bilgileri (seri no, alış tarihi, fiyat, tedarikçi, vb.)
- ✅ Fotoğraf yükleme desteği
- ✅ Arama ve filtreleme özellikleri

### 2. Ödünç İşlemleri
- ✅ Malzeme ödünç verme
- ✅ Ödünç alırken fotoğraf çekme ve yükleme
- ✅ İade işlemleri
- ✅ İade ederken fotoğraf çekme ve yükleme
- ✅ Ödünç geçmişi takibi
- ✅ Gecikmiş iade uyarıları

### 3. Aylık Kontroller
- ✅ Aylık envanter sayımı
- ✅ Tutarsızlık tespiti
- ✅ Kontrol geçmişi

### 4. İstatistikler ve Raporlama
- ✅ Kategori bazlı dağılım
- ✅ Durum istatistikleri
- ✅ Aktif ödünç sayısı
- ✅ Gecikmiş iade sayısı

### 5. Yetkilendirme
- ✅ Sadece Admin erişebilir


## 🚀 Kurulum

### Backend Kurulumu

1. **Gerekli Python paketlerini yükleyin:**

```bash
cd backend
pip install -r requirements.txt
```

Yeni eklenen paketler:
- `marshmallow`: Veri validasyonu için
- `pillow`: Resim işleme için

2. **Kullanıcı rollerini güncelleyin (MongoDB):**

Admin kullanıcılar için:

```javascript
// MongoDB shell veya MongoDB Compass üzerinden:

// Admin yetkisi vermek için:
db.users.updateOne(
  { email: "admin@example.com" },
  { $set: { role: "admin" } }
)

```

3. **Backend'i başlatın:**

```bash
python app.py
```

### Frontend Kurulumu

Frontend'de herhangi bir ek paket kurulumu gerekmez. Mevcut React uygulamanız hazır.

## 📱 Kullanım

### Admin Paneline Erişim

1. Sisteme admin olarak giriş yapın
2. Admin sayfasına gidin
3. **"📦 Envanter"** sekmesine tıklayın

### Yeni Envanter Öğesi Ekleme

1. **"➕ Yeni Öğe"** butonuna tıklayın
2. Formu doldurun:
   - **İsim*** (Zorunlu)
   - **Kategori*** (Zorunlu): Elektronik, El Aletleri, vb.
   - **Atölye*** (Zorunlu): Hangi atölyeye ait
   - **Miktar*** (Zorunlu)
   - Birim (Adet, Paket, vb.)
   - Durum (Yeni, İyi, Orta, vb.)
   - Konum (Raf, çekmece bilgisi)
   - Seri No
   - Alış Tarihi
   - Alış Fiyatı
   - Tedarikçi
   - Açıklama
   - Fotoğraf
3. **"Oluştur"** butonuna tıklayın

### Ödünç Verme İşlemi

1. Envanter listesinden ödünç vermek istediğiniz öğenin yanındaki **🤝** butonuna tıklayın
2. Ödünç formu açılır:
   - **Ödünç Alan*** (İsim)
   - **E-posta*** 
   - Telefon
   - Birim
   - **Miktar***
   - **Beklenen İade Tarihi***
   - Ödünç Alırken Durum
   - Not
   - **Fotoğraflar** (Önemli: Ödünç alırken mutlaka fotoğraf çekin!)
3. **"Ödünç Ver"** butonuna tıklayın

### İade İşlemi

1. **"🤝 Ödünç İşlemleri"** sekmesine gidin
2. İade edilecek öğenin yanındaki **"↩️ İade"** butonuna tıklayın
3. İade formunu doldurun:
   - İade Durumu (Öğenin mevcut durumu)
   - İade Notu (Varsa hasarlar veya notlar)
   - **İade Fotoğrafları** (Önemli: İade ederken mutlaka fotoğraf çekin!)
4. **"İade Tamamla"** butonuna tıklayın

### Aylık Kontrol

1. **"📊 İstatistikler"** sekmesinde genel durumu görüntüleyin
2. Her ay düzenli olarak envanter sayımı yapın
3. Tutarsızlıkları kaydedin


## 📂 Dosya Yapısı

### Backend

```
backend/
├── models/
│   └── inventory.py              # Envanter veri modelleri
├── routes/
│   └── inventory.py              # Envanter API route'ları
├── services/
│   └── inventory_service.py      # İş mantığı servisleri
├── schemas/
│   └── inventory_schema.py       # Veri validasyon şemaları
├── uploads/
│   └── inventory/                # Yüklenen fotoğraflar
├── app.py                        # Ana uygulama (güncellenmiş)
├── requirements.txt              # Python bağımlılıkları (güncellenmiş)
└── INVENTORY_API_DOCS.md         # API dokümantasyonu
```

### Frontend

```
src/
├── pages/
│   ├── InventoryManagement.jsx   # Ana envanter sayfası
│   └── AdminPage.jsx             # Admin paneli (güncellenmiş)
├── services/
│   └── inventoryService.js       # Envanter API servisi
└── styles/
    └── inventory.css             # Envanter stilleri
```

## 🌐 API Endpoints

Detaylı API dokümantasyonu için: [INVENTORY_API_DOCS.md](./INVENTORY_API_DOCS.md)

**Base URL:** `http://localhost:5000/api/inventory`

### Önemli Endpoint'ler:

- `GET /items` - Envanter listesi
- `POST /items` - Yeni öğe ekle
- `PUT /items/:id` - Öğe güncelle
- `DELETE /items/:id` - Öğe sil
- `GET /borrows` - Ödünç kayıtları
- `POST /borrows` - Ödünç ver
- `PUT /borrows/:id/return` - İade et
- `POST /upload-photo` - Fotoğraf yükle
- `GET /statistics` - İstatistikler

## 📸 Fotoğraf Yükleme

Sistem PNG, JPG, JPEG ve GIF formatlarını destekler.

**Önemli:**
- Ödünç alırken mutlaka fotoğraf çekin
- İade ederken mutlaka fotoğraf çekin
- Bu fotoğraflar kayıt altına alınır ve sonradan görüntülenebilir
- Malzeme hasarları karşılaştırılabilir

## 🗄️ MongoDB Koleksiyonları

Sistem 3 yeni koleksiyon oluşturur:

1. **inventory** - Envanter öğeleri
2. **inventory_borrows** - Ödünç kayıtları
3. **inventory_monthly_checks** - Aylık kontrol kayıtları

## 🐛 Sorun Giderme


### Fotoğraflar yüklenmiyor

1. `backend/uploads/inventory/` klasörünün var olduğundan emin olun
2. Klasöre yazma yetkisi olduğunu kontrol edin
3. Dosya boyutunu kontrol edin (çok büyük dosyalar sorun çıkarabilir)

### MongoDB bağlantı hatası

`.env` dosyanızda `MONGODB_URI` değişkenini kontrol edin.



