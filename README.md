HEAD
npm install
# SkillUp

SkillUp, modern web teknolojileriyle geliştirilmiş, kurs ve eğitim yönetimi sağlayan bir platformdur.

## Özellikler

- Kullanıcı kayıt ve giriş sistemi
- Kurs listeleme ve detay sayfası
- **Admin Paneli** - Kullanıcı ve kurs yönetimi
- **Eğitmen Paneli** - Ders ekleme ve öğrenci yönetimi
- **Blog/Forum Sistemi** - Ders bazında soru-cevap ve tartışma
- Mobil uyumlu ve modern arayüz
- Python (Flask) backend ve MongoDB veritabanı
- JWT benzeri token ile oturum yönetimi
- Responsive tasarım
- Rol tabanlı erişim kontrolü (Admin/Eğitmen/Öğrenci)

## Başlarken

- Gereksinimler: Python 3.10+, Node.js 18+, npm 9+, Git, MongoDB erişimi.
- Klonla: `git clone https://github.com/zeybit/ihhatom.git && cd ihhatom`
- Whitelist: Mevcut MongoDB Atlas kümesine erişim için e-posta ve IP bilgisini iletin (aşağıdaki MongoDB notuna bakın) veya kendi kümenizi oluşturun.

## Ortam Değişkenleri

Hem backend hem frontend için .env dosyalarını doldurmanız gerekir. Aşağıdaki örnekleri değerlerinizle değiştirip gerçek gizli anahtarları commit etmeyin.

### Backend (.env)

Bu dosyayı `backend/.env` yoluna koyun (örnek: `backend/.env.example`).

```
MONGODB_URI=mongodb+srv://<user>:<pass>@<cluster>/<db>?retryWrites=true&w=majority
DB_NAME=ihh
CLIENT_URL=http://localhost:3000
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=<gmail_or_smtp_user>
SMTP_PASSWORD=<app_password_or_smtp_password>
SMTP_FROM=<from_email_optional>
GMAIL_APP_PASSWORD=<gmail_app_password_optional>
GOOGLE_CLIENT_ID=<google_oauth_client_id>
GOOGLE_CLIENT_SECRET=<google_oauth_client_secret>
GOOGLE_REDIRECT_URI=http://localhost:5000/api/google-auth-callback
```

### Frontend (.env)

Bu dosyayı depo kökünde `.env` olarak oluşturun (CRA için `REACT_APP_` prefix gerekli).

```
REACT_APP_API_URL=http://localhost:5000/api
CLIENT_URL=http://localhost:3000
```

## MongoDB Erişimi

- Ortak Atlas kümesini kullanacaksanız, IP veya e-posta bilginizi iletmeniz gerekir; izin eklenmeden bağlantı reddedilir.
- Kendi Atlas kümenizi kuracaksanız yukarıdaki `MONGODB_URI` ve `DB_NAME` değerlerini kendi kümenize göre güncelleyin.

## Backend Kurulumu (Windows örneği)

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt

# Opsiyonel: örnek veri yükle
python setup_data.py
python setup_inventory_data.py

# Çalıştır
python app.py
```

Mac/Linux için aktivasyon komutu `source venv/bin/activate` şeklindedir.

## Frontend Kurulumu

```bash
cd <repo-koku>

# veya bağımlılıkları tek tek görmek için frontend-requirements.txt dosyasına bakın
npm start
```

## Kullanım

- İlk açılışta giriş veya kayıt ekranı gelir.
- Kayıt olduktan/giriş yaptıktan sonra kurslara erişebilirsiniz.
- Mobil ve masaüstü uyumludur.

### Kullanıcı Rolleri

Sistem 3 farklı kullanıcı rolüne sahiptir:

#### Admin Paneli
- **E-posta:** admin@ihh.org
- **Şifre:** admin123

Admin panelinde şunları yapabilirsiniz:
- Dashboard'da sistem istatistiklerini görüntüleme
- Kullanıcı listesi ve yönetimi (rol değiştirme)
- Kurs listesi ve yönetimi
- Yeni kurs ekleme ve eğitmen atama
- Kullanıcı/kurs silme işlemleri

#### Eğitmen Paneli
- **E-posta:** egitmen@example.com
- **Şifre:** Egitmen123

Eğitmen panelinde şunları yapabilirsiniz:
- Atanan kursları görüntüleme
- Kurslara ders ekleme/düzenleme
- Ders silme işlemleri
- Kursa kayıtlı öğrencileri görüntüleme
- Video URL'leri ve ders süreleri yönetimi

#### Öğrenci Hesabı
- **E-posta:** student@example.com
- **Şifre:** student123

Öğrenciler:
- Kursları görüntüleyebilir
- Kurslara kayıt olabilir
- Ders içeriklerine erişebilir
- Kurs forumlarında soru sorabilir ve tartışmalara katılabilir

### Forum/Blog Sistemi

Her kursun kendine özel forum alanı bulunur:

#### Özellikler
- Sorular: Dersler hakkında soru sorma
- Tartışmalar: Genel tartışma konuları
- Duyurular: Eğitmen/Admin duyuruları (sadece yetkili kullanıcılar)
- Yorumlama: Her gönderiye yorum yapabilme
- Kategori Filtreleme: Gönderi türlerine göre filtreleme

#### Erişim
- Kurs detay sayfasından "Forum & Sorular" butonu
- Ana sayfada her kurs kartında forum ikonu
- URL: `/blog/{courseId}`

**Tüm kullanıcılar soru sorabilir ve tartışmalara katılabilir. Sadece eğitmenler ve adminler duyuru yayınlayabilir.**

## Ödevler (Assignments)

Eğitmenler kurslara ödev (assignment) ekleyebilir ve belirli öğrencilere atama yapabilir. Öğrenciler, kendilerine atanan ödevleri kullanıcı panelinden görebilir ve teslim edebilir (ödev teslim mekanizması bu sürümde basittir — gelecekte dosya yükleme veya zengin teslimat eklenecektir).

- Eğitmen akışları:
  - Eğitmen kursuna yeni ödev ekleyebilir (başlık, açıklama, son teslim tarihi ve atanan öğrenci e-postaları).
  - Eğitmen bir kullanıcıyı kursa atayarak (enroll) kursa kayıtlı hale getirebilir.

- Örnek API uç noktaları (backend Flask):
  - POST /api/instructor/courses/{courseId}/assign-student — body: { "email": "student@example.com" }
  - POST /api/instructor/courses/{courseId}/assignments — body: { "title": "Ödev", "description": "...", "dueDate": "YYYY-MM-DD", "assignedTo": ["student@example.com"] }
  - GET  /api/instructor/courses/{courseId}/assignments — eğitmen için kurs ödevlerini listeler
  - GET  /api/user/assignments — giriş yapmış kullanıcı için atanmış ödevleri döner

Not: Mevcut setup script'i (`backend/setup_data.py`) örnek ödevler ekler, böylece yerel çalıştırmada ödev özellikleri test edilebilir.

## Katkı

Katkıda bulunmak için fork'layın ve pull request gönderin.

## Lisans

MIT
5676853d1807dcb5a7a181eca21128622023cb7
