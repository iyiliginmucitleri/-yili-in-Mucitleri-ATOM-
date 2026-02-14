# 🚀 Envanter Sistemi Hızlı Başlangıç

## 1️⃣ Backend'i Başlat

```bash
# Terminal 1
cd backend

# Python paketlerini yükle (ilk seferde)
pip install -r requirements.txt

# Örnek verileri oluştur (ilk seferde)
python setup_inventory_data.py

# Backend'i başlat
python app.py
```

**Çıktı:**
```
📦 Envanter örnek verileri oluşturuluyor...
✅ 8 envanter öğesi eklendi
✅ Admin kullanıcı oluşturuldu (Email: admin@ihh.org, Şifre: admin123)
✅ Atölye sorumlusu oluşturuldu (Email: manager@ihh.org, Şifre: admin123)
🎉 Örnek veriler başarıyla oluşturuldu!

 * Running on http://127.0.0.1:5000
```

---

## 2️⃣ Frontend'i Başlat

```bash
# Terminal 2
npm start
```

---

## 3️⃣ Sisteme Giriş Yap

1. Tarayıcıda `http://localhost:3000` adresine git
2. Giriş yap:
   - **Email:** admin@ihh.org
   - **Şifre:** admin123

---

## 4️⃣ Envanter Sistemine Eriş

1. Admin paneline git
2. **"📦 Envanter"** sekmesine tıkla
3. Envanter yönetim ekranını gör

---

## 5️⃣ Temel İşlemler

### ➕ Yeni Öğe Ekle
1. "➕ Yeni Öğe" butonuna tıkla
2. Formu doldur (en azından * işaretli alanları)
3. İsterseniz fotoğraf yükle
4. "Oluştur" butonuna tıkla

### 🤝 Ödünç Ver
1. Bir öğenin yanındaki 🤝 butonuna tıkla
2. Ödünç alan bilgilerini gir
3. **ÖNEMLİ:** Ödünç alırken fotoğraf yükle!
4. "Ödünç Ver" butonuna tıkla

### ↩️ İade Al
1. "🤝 Ödünç İşlemleri" sekmesine git
2. Aktif ödüncün yanındaki "↩️ İade" butonuna tıkla
3. **ÖNEMLİ:** İade ederken fotoğraf yükle!
4. "İade Tamamla" butonuna tıkla

### 📊 İstatistikleri Gör
1. "📊 İstatistikler" sekmesine git
2. Genel durumu, dağılımları ve aktif ödünçleri gör

---

## 🔑 Test Kullanıcıları

| Rol | Email | Şifre | Yetki |
|-----|-------|-------|-------|
| Admin | admin@ihh.org | admin123 | Tam yetki |
| Eğitmen | egitmen@example.com | Egitmen123 | Görüntüleme, ödünç işlemleri |

---

## 📦 Örnek Envanter Öğeleri

Setup scripti aşağıdaki öğeleri otomatik oluşturur:

1. Arduino Uno R3 (15 adet) - Teknoloji Atölyesi
2. Raspberry Pi 4 (8 adet) - Teknoloji Atölyesi
3. Matkap Bosch (3 adet) - Aksaray Binası
4. LED Strip (20 metre) - Teknoloji Atölyesi
5. 3D Yazıcı (2 adet) - Teknoloji Atölyesi
6. Lehimleme İstasyonu (5 adet) - Teknoloji Atölyesi
7. Toplantı Masası (4 adet) - Aksaray Binası
8. Projeksiyon Cihazı (2 adet) - Aksaray Binası

---

## 🧪 Test Senaryosu

### Tam Test Akışı:

```
1. ✅ Sisteme giriş yap (admin@ihh.org / admin123)
2. ✅ Admin paneline git
3. ✅ "📦 Envanter" sekmesine tıkla
4. ✅ Envanter listesini gör (8 örnek öğe olmalı)
5. ✅ Atölye filtresini kullan (Teknoloji Atölyesi seç)
6. ✅ Kategori filtresini kullan (Elektronik seç)
7. ✅ Arduino Uno'nun yanındaki 🤝 butonuna tıkla
8. ✅ Ödünç formu doldur:
   - Ödünç Alan: Test Kullanıcı
   - E-posta: test@example.com
   - Miktar: 2
   - Beklenen İade: Gelecek bir tarih seç
   - Fotoğraf yükle (herhangi bir resim dosyası)
9. ✅ "Ödünç Ver" butonuna tıkla
10. ✅ "🤝 Ödünç İşlemleri" sekmesine git
11. ✅ Yeni oluşan ödünç kaydını gör
12. ✅ "↩️ İade" butonuna tıkla
13. ✅ İade fotoğrafı yükle
14. ✅ "İade Tamamla" butonuna tıkla
15. ✅ "📊 İstatistikler" sekmesine git
16. ✅ İstatistikleri kontrol et
```

---

## ⚠️ Yaygın Sorunlar

### "Yetkisiz erişim" hatası
**Çözüm:** MongoDB'de kullanıcı rolünü kontrol edin:
```javascript
db.users.findOne({ email: "admin@ihh.org" })
// role: "admin" olmalı
```

### Fotoğraf yüklenmiyor
**Çözüm:** 
1. `backend/uploads/inventory/` klasörünün var olduğunu kontrol edin
2. Klasöre yazma yetkisi olduğunu kontrol edin

### MongoDB bağlantı hatası
**Çözüm:** 
1. MongoDB servisinin çalıştığını kontrol edin
2. `.env` dosyasında `MONGODB_URI` değişkenini kontrol edin

---

## 📞 API Test (Opsiyonel)

### Postman/Insomnia ile Test:

```bash
# Token al (giriş yap)
POST http://localhost:5000/api/login
Content-Type: application/json

{
  "email": "admin@ihh.org",
  "password": "admin123"
}

# Envanter listesi
GET http://localhost:5000/api/inventory/items
Authorization: Bearer YOUR_TOKEN_HERE
```

---

## ✨ Tamamlandı!

Artık envanter sisteminiz tamamen çalışır durumda! 

**Sıradaki adımlar:**
- Gerçek malzemelerinizi sisteme ekleyin
- Atölye sorumluları için kullanıcı hesapları oluşturun
- İlk aylık kontrolünüzü yapın
- Ödünç işlemlerinde fotoğraf çekmeyi unutmayın! 📸

---

**İyi kullanımlar! 🎉**
