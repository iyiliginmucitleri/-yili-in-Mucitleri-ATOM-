# Envanter Yönetim Sistemi API Dokümantasyonu

## Genel Bilgi

Envanter yönetim sistemi, atölyelerdeki malzemelerin takibi, ödünç işlemleri ve aylık kontroller için kullanılır.

**Base URL:** `http://localhost:5000/api/inventory`

**Yetkilendirme:** Tüm endpoint'ler Bearer token ile korunur. Sadece Admin  erişebilir.

---

## Envanter Öğeleri

### 1. Tüm Envanter Öğelerini Getir

**Endpoint:** `GET /items`

**Query Parametreleri:**
- `workshop` (opsiyonel): Atölye filtresi
- `category` (opsiyonel): Kategori filtresi
- `status` (opsiyonel): Durum filtresi
- `search` (opsiyonel): Arama terimi

**Response:**
```json
{
  "items": [
    {
      "_id": "507f1f77bcf86cd799439011",
      "name": "Arduino Uno",
      "category": "Elektronik",
      "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
      "quantity": 15,
      "unit": "Adet",
      "condition": "İyi",
      "status": "Mevcut",
      "location": "Raf 3, Çekmece 2",
      "description": "Arduino Uno R3 geliştirme kartı",
      "serialNumber": "ARD-001-015",
      "purchaseDate": "2024-01-15",
      "purchasePrice": 250.00,
      "supplier": "Robotistan",
      "imageUrl": "/uploads/inventory/arduino.jpg",
      "createdAt": "2024-01-15T10:00:00Z",
      "updatedAt": "2024-01-15T10:00:00Z",
      "createdBy": "admin@example.com",
      "lastCheckedDate": "2024-02-01T10:00:00Z",
      "lastCheckedBy": "manager@example.com"
    }
  ]
}
```

---

### 2. Belirli Bir Envanter Öğesini Getir

**Endpoint:** `GET /items/:itemId`

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "Arduino Uno",
  "category": "Elektronik",
  ...
  "activeBorrows": [
    {
      "_id": "607f1f77bcf86cd799439022",
      "borrowerName": "Ahmet Yılmaz",
      "quantity": 2,
      "borrowDate": "2024-01-20T10:00:00Z",
      "expectedReturnDate": "2024-01-30"
    }
  ]
}
```

---

### 3. Yeni Envanter Öğesi Oluştur

**Endpoint:** `POST /items`

**Request Body:**
```json
{
  "name": "Arduino Uno",
  "category": "Elektronik",
  "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
  "quantity": 15,
  "unit": "Adet",
  "condition": "İyi",
  "status": "Mevcut",
  "location": "Raf 3, Çekmece 2",
  "description": "Arduino Uno R3 geliştirme kartı",
  "serialNumber": "ARD-001-015",
  "purchaseDate": "2024-01-15",
  "purchasePrice": 250.00,
  "supplier": "Robotistan",
  "imageUrl": "/uploads/inventory/arduino.jpg"
}
```

**Response:** Oluşturulan öğe

---

### 4. Envanter Öğesini Güncelle

**Endpoint:** `PUT /items/:itemId`

**Request Body:** Güncellenecek alanlar

**Response:** Güncellenmiş öğe

---

### 5. Envanter Öğesini Sil

**Endpoint:** `DELETE /items/:itemId`

**Not:** Aktif ödünç kaydı olan öğeler silinemez.

**Response:**
```json
{
  "message": "Öğe silindi"
}
```

---

## Ödünç İşlemleri

### 1. Tüm Ödünç Kayıtlarını Getir

**Endpoint:** `GET /borrows`

**Query Parametreleri:**
- `status` (opsiyonel): active, returned
- `itemId` (opsiyonel): Belirli bir öğenin ödünç kayıtları
- `borrowerEmail` (opsiyonel): Belirli bir kullanıcının ödünç kayıtları

**Response:**
```json
{
  "borrows": [
    {
      "_id": "607f1f77bcf86cd799439022",
      "itemId": "507f1f77bcf86cd799439011",
      "itemName": "Arduino Uno",
      "borrowerName": "Ahmet Yılmaz",
      "borrowerEmail": "ahmet@example.com",
      "borrowerPhone": "05551234567",
      "department": "Teknoloji (Atom)",
      "quantity": 2,
      "borrowDate": "2024-01-20T10:00:00Z",
      "expectedReturnDate": "2024-01-30",
      "actualReturnDate": null,
      "borrowPhotos": [
        "/uploads/inventory/borrow_20240120_001.jpg",
        "/uploads/inventory/borrow_20240120_002.jpg"
      ],
      "returnPhotos": [],
      "borrowCondition": "İyi",
      "returnCondition": null,
      "notes": "Proje için kullanılacak",
      "status": "active",
      "createdAt": "2024-01-20T10:00:00Z",
      "updatedAt": "2024-01-20T10:00:00Z",
      "approvedBy": "manager@example.com",
      "returnedBy": null
    }
  ]
}
```

---

### 2. Yeni Ödünç Kaydı Oluştur

**Endpoint:** `POST /borrows`

**Request Body:**
```json
{
  "itemId": "507f1f77bcf86cd799439011",
  "itemName": "Arduino Uno",
  "borrowerName": "Ahmet Yılmaz",
  "borrowerEmail": "ahmet@example.com",
  "borrowerPhone": "05551234567",
  "department": "Teknoloji (Atom)",
  "quantity": 2,
  "expectedReturnDate": "2024-01-30",
  "borrowCondition": "İyi",
  "borrowPhotos": [
    "/uploads/inventory/borrow_20240120_001.jpg",
    "/uploads/inventory/borrow_20240120_002.jpg"
  ],
  "notes": "Proje için kullanılacak"
}
```

**Response:** Oluşturulan ödünç kaydı

---

### 3. Ödünç Alınan Öğeyi İade Et

**Endpoint:** `PUT /borrows/:borrowId/return`

**Request Body:**
```json
{
  "returnPhotos": [
    "/uploads/inventory/return_20240125_001.jpg",
    "/uploads/inventory/return_20240125_002.jpg"
  ],
  "returnCondition": "İyi",
  "returnNotes": "Hiçbir hasar yok"
}
```

**Response:** Güncellenmiş ödünç kaydı

---

## Aylık Kontroller

### 1. Aylık Kontrol Kayıtlarını Getir

**Endpoint:** `GET /monthly-checks`

**Query Parametreleri:**
- `workshop` (opsiyonel): Atölye filtresi
- `limit` (opsiyonel): Maksimum kayıt sayısı (varsayılan: 10)

**Response:**
```json
{
  "checks": [
    {
      "_id": "707f1f77bcf86cd799439033",
      "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
      "checkDate": "2024-02-01T10:00:00Z",
      "checkedBy": "manager@example.com",
      "items": [
        {
          "itemId": "507f1f77bcf86cd799439011",
          "name": "Arduino Uno",
          "expectedQty": 15,
          "actualQty": 13,
          "condition": "İyi",
          "notes": "2 adet ödünç verilmiş"
        }
      ],
      "totalItems": 50,
      "discrepancies": [
        {
          "itemId": "607f1f77bcf86cd799439044",
          "name": "LED Strip",
          "issue": "Eksik 5 adet"
        }
      ],
      "notes": "Genel durum iyi",
      "status": "completed",
      "createdAt": "2024-02-01T10:00:00Z"
    }
  ]
}
```

---

### 2. Yeni Aylık Kontrol Kaydı Oluştur

**Endpoint:** `POST /monthly-checks`

**Request Body:**
```json
{
  "workshop": "Necmettin Erbakan Teknoloji Atölyesi",
  "items": [
    {
      "itemId": "507f1f77bcf86cd799439011",
      "name": "Arduino Uno",
      "expectedQty": 15,
      "actualQty": 13,
      "condition": "İyi",
      "notes": "2 adet ödünç verilmiş"
    }
  ],
  "discrepancies": [
    {
      "itemId": "607f1f77bcf86cd799439044",
      "name": "LED Strip",
      "issue": "Eksik 5 adet"
    }
  ],
  "notes": "Genel durum iyi"
}
```

**Response:** Oluşturulan kontrol kaydı

---

## İstatistikler

### İstatistikleri Getir

**Endpoint:** `GET /statistics`

**Query Parametreleri:**
- `workshop` (opsiyonel): Belirli bir atölye için istatistikler

**Response:**
```json
{
  "totalItems": 150,
  "categoryDistribution": [
    {
      "_id": "Elektronik",
      "count": 45,
      "totalValue": 12500.00
    },
    {
      "_id": "El Aletleri",
      "count": 30,
      "totalValue": 5000.00
    }
  ],
  "statusDistribution": [
    {
      "_id": "Mevcut",
      "count": 120
    },
    {
      "_id": "Ödünç Verildi",
      "count": 25
    },
    {
      "_id": "Bakımda",
      "count": 5
    }
  ],
  "activeBorrows": 25,
  "overdueBorrows": 3
}
```

---

## Fotoğraf Yükleme

### Fotoğraf Yükle

**Endpoint:** `POST /upload-photo`

**Content-Type:** `multipart/form-data`

**Form Data:**
- `photo`: Yüklenecek dosya (PNG, JPG, JPEG, GIF)

**Response:**
```json
{
  "message": "Fotoğraf yüklendi",
  "url": "/uploads/inventory/inventory_20240120_120530_arduino.jpg",
  "filename": "inventory_20240120_120530_arduino.jpg"
}
```

---

## Hata Kodları

- `401 Unauthorized`: Geçersiz veya eksik token
- `403 Forbidden`: Yetkisiz erişim (Sadece admin )
- `404 Not Found`: Öğe veya kayıt bulunamadı
- `400 Bad Request`: Geçersiz veri veya validasyon hatası

---

## Sabitler

### Atölye Türleri
- Necmettin Erbakan Teknoloji Atölyesi
- Aksaray Hanımlar Binası
- Diğer

### Kategoriler
- Elektronik
- El Aletleri
- Bilgisayar ve Yazılım
- Malzeme
- Mobilya
- Diğer

### Durum (Condition)
- Yeni
- İyi
- Orta
- Bakım Gerekli
- Arızalı

### Envanter Durumu (Status)
- Mevcut
- Ödünç Verildi
- Bakımda
- Kayıp
