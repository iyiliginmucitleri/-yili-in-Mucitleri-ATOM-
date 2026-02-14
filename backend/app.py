from flask import Flask, jsonify, request, redirect
from flask_cors import CORS
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import os
import smtplib
from email.mime.text import MIMEText
import uuid
from datetime import datetime
from dotenv import load_dotenv
import requests

# Randevu sistemi imports
from routes.appointments import create_appointment_routes
from routes.inventory import create_inventory_routes

load_dotenv()

# SMTP ayarları (ödev e-postaları ve diğer bildirimler için)
SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER") or os.environ.get("EMAIL_USER")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD") or os.environ.get("GMAIL_APP_PASSWORD")
SMTP_FROM = os.environ.get("SMTP_FROM") or SMTP_USER

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
# CORS: allow all methods for /api/* endpoints
CORS(app, origins="*", supports_credentials=True, methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"])
# Change course instructor (Admin)
@app.route("/api/admin/courses/<course_id>/instructor", methods=["PUT", "OPTIONS"])
def change_course_instructor(course_id):
    # Handle CORS preflight
    if request.method == "OPTIONS":
        return '', 200
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    data = request.json or {}
    instructor_email = data.get("instructorEmail")
    instructor_name = data.get("instructor")
    if not instructor_email or not instructor_name:
        return jsonify({"error": "Eğitmen bilgisi eksik"}), 400
    # Check instructor exists and is instructor role
    instructor = db.users.find_one({"email": instructor_email, "role": "instructor"})
    if not instructor:
        return jsonify({"error": "Eğitmen bulunamadı veya rolü uygun değil"}), 404
    # Update course
    result = db.courses.update_one({"_id": course_id}, {"$set": {"instructorEmail": instructor_email, "instructor": instructor_name}})
    if result.matched_count == 0:
        return jsonify({"error": "Kurs bulunamadı"}), 404
    return jsonify({"message": "Eğitmen güncellendi"})

MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.environ.get("DB_NAME", "ihh")

# --- Değiştirilen bölüm: güvenli Mongo bağlantısı ve fallback ---
client = None
db = None
try:
    # Kısa timeout ile bağlantıyı zorla doğrula
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=20000)
    client.server_info()  # bağlantı kurulamazsa exception fırlatır
    db = client[DB_NAME]
    print("MongoDB bağlantısı sağlandı.")
except Exception as e:
    # Development için hata yazdır; production'da loglayın
    print("MongoDB bağlantı hatası:", e)
    db = None

# Google OAuth ayarları
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.environ.get("GOOGLE_REDIRECT_URI")

# Google ile giriş endpointi (OAuth2 akışı başlatır)
@app.route("/api/google-login", methods=["GET"])
def google_login():
    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={GOOGLE_CLIENT_ID}"
        f"&redirect_uri={GOOGLE_REDIRECT_URI}"
        "&response_type=code"
        "&scope=openid%20email%20profile"
        "&access_type=offline"
        "&prompt=select_account"
    )
    return jsonify({"url": google_auth_url})

# Google OAuth2 callback endpointi (frontend bu endpointi çağırır, kodu gönderir)
# Google OAuth2 callback endpointi (frontend bu endpointi çağırır, kodu gönderir)
@app.route("/api/google-auth-callback", methods=["GET"]) # POST metodu kaldırıldı, Google GET ile döner.
def google_auth_callback():
    # Google, yetkilendirme kodunu URL sorgu parametresi olarak (request.args) gönderir.
    # request.json kullanımı 415 hatasına neden olur.
    code = request.args.get("code")

    if not code:
        # Hata durumunu da kontrol et, Google bazen 'error' parametresiyle dönebilir
        error = request.args.get("error")
        if error:
            # Burası genellikle kullanıcının izni reddettiği durumdur
            return redirect(os.getenv("CLIENT_URL") + f"/login?error={error}")

        return jsonify({"error": "Google kodu eksik."}), 400
    
    # Not: Başarılı bir callback'ten sonra backend'den frontend'e bir yönlendirme (redirect)
    # yapmanız en yaygın ve güvenli yöntemdir. JWT tokenını URL ile gönderebilirsiniz.
    
    # Geri kalan token ve kullanıcı bilgisi alma işlemleri doğru
    # Google'dan access_token ve id_token al
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code"
    }
    
    # Orijinal POST işlemi burada devam ediyor
    token_resp = requests.post(token_url, data=token_data)
    
    if not token_resp.ok:
        # Hata detaylarını loglamak faydalı olabilir
        # print(f"Token Hatası: {token_resp.text}") 
        return jsonify({"error": "Google token alınamadı."}), 400
        
    tokens = token_resp.json()
    id_token = tokens.get("id_token")
    access_token = tokens.get("access_token")
    
    if not id_token or not access_token:
        return jsonify({"error": "Google token alınamadı (id_token/access_token eksik)."}), 400
        
    # Google'dan kullanıcı bilgilerini al
    userinfo_resp = requests.get(
        "https://www.googleapis.com/oauth2/v3/userinfo",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    if not userinfo_resp.ok:
        return jsonify({"error": "Google kullanıcı bilgisi alınamadı."}), 400
        
    userinfo = userinfo_resp.json()
    email = userinfo.get("email")
    name = userinfo.get("name", "")
    
    if not email:
        return jsonify({"error": "Google hesabında e-posta bulunamadı."}), 400
        
    # Kullanıcıyı bul veya oluştur
    user = db.users.find_one({"email": email})
    if not user:
        user = {
            "name": name,
            "email": email,
            "role": "student",
            "enrolledCourses": [],
            "createdAt": datetime.now().isoformat(),
            "googleAuth": True
        }
        db.users.insert_one(user)
        
    # Token üret (basit uuid)
    token = str(uuid.uuid4())
    user_tokens[token] = email
    
    # EN İYİ UYGULAMA: Frontend'e yönlendirme yapın ve token'ı URL/çerez ile gönderin
    # Bunu kullanmak için 'os.getenv("CLIENT_URL")' değişkeninin .env dosyanızda tanımlı olması gerekir.
    # Örn: CLIENT_URL=http://localhost:3000
    
    client_url = os.getenv("CLIENT_URL")
    if client_url:
        # Token'ı frontend'e yönlendirerek gönder
        return redirect(f"{client_url}/auth-success?token={token}&name={name}&email={email}")
        
    # Eğer CLIENT_URL yoksa veya yönlendirme yapmak istemiyorsanız:
    return jsonify({"token": token, "email": email, "name": name})

@app.before_request
def ensure_db_available():
    # Tüm /api/ istekleri için DB yoksa 503 döndür
    if request.path.startswith("/api/") and db is None:
        return jsonify({"error": "Veritabanı bağlantısı yok. MONGODB_URI ve ağ ayarlarını kontrol edin."}), 503

@app.route("/api/courses", methods=["GET"])
def get_courses():
    courses = list(db.courses.find({}, {"_id": 1, "title": 1, "description": 1, "image": 1}))
    for c in courses:
        c["_id"] = str(c["_id"])
    return jsonify(courses)

@app.route("/api/courses/<course_id>", methods=["GET"])
def get_course_detail(course_id):
    # Hem string ID hem ObjectId'yi dene
    from bson import ObjectId
    course = db.courses.find_one({"_id": course_id})
    if not course:
        try:
            course = db.courses.find_one({"_id": ObjectId(course_id)})
        except:
            pass
    if course:
        course["_id"] = str(course["_id"])
        return jsonify(course)
    return jsonify({"error": "Course not found"}), 404

@app.route("/api/courses/<course_id>/lessons", methods=["GET"])
def get_course_lessons_public(course_id):
    # Herkes kurs derslerini görebilir (public endpoint)
    lessons = list(db.lessons.find({"courseId": course_id}))
    for lesson in lessons:
        lesson["_id"] = str(lesson["_id"])
    return jsonify(lessons)

@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    birth_date = data.get("birth_date")
    parent_email = data.get("parent_email")
    if not name or not email or not password:
        return jsonify({"error": "Tüm alanlar zorunlu."}), 400
    if not birth_date:
        return jsonify({"error": "Doğum tarihi zorunludur."}), 400

    def _calculate_age(date_str):
        try:
            dob = datetime.fromisoformat(date_str).date()
        except Exception:
            return None
        today = datetime.utcnow().date()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    age = _calculate_age(birth_date)
    if age is None:
        return jsonify({"error": "Geçerli bir doğum tarihi giriniz."}), 400
    if age <= 5:
        return jsonify({"error": "Kayıt olmak için 5 yaşından büyük olmalısınız."}), 400
    if age < 15 and not parent_email:
        return jsonify({"error": "15 yaş altı için ebeveyn e-postası zorunludur."}), 400
    if len(password) < 8:
        return jsonify({"error": "Şifre en az 8 karakter olmalı."}), 400
    if db.users.find_one({"email": email}):
        return jsonify({"error": "Bu e-posta ile zaten kayıtlı bir kullanıcı var."}), 400
    password_hash = generate_password_hash(password)
    user = {
        "name": name,
        "email": email,
        "passwordHash": password_hash,
        "birthDate": birth_date,
        "parentEmail": parent_email if age < 15 else None,
        "role": "admin" if email == "admin@example.com" else "student",
        "enrolledCourses": [],
        "createdAt": datetime.now().isoformat()
    }
    db.users.insert_one(user)
    # Basit token örneği (gerçek projede JWT kullanın)
    token = str(uuid.uuid4())
    user_tokens[token] = email
    return jsonify({"token": token})

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "E-posta ve şifre zorunlu."}), 400
    user = db.users.find_one({"email": email})
    # Kullanıcı yoksa veya passwordHash alanı yoksa (Google OAuth kullanıcıları) veya şifre yanlışsa
    if not user:
        return jsonify({"error": "E-posta veya şifre hatalı."}), 401
    
    # passwordHash alanı kontrolü
    password_hash = user.get("passwordHash")
    if not password_hash:
        return jsonify({"error": "Bu e-posta ile parolaya dayalı giriş yapılamaz. Google ile giriş yapınız."}), 401
    
    # Şifre kontrolü
    if not check_password_hash(password_hash, password):
        return jsonify({"error": "E-posta veya şifre hatalı."}), 401
    
    if len(password) < 8:
        return jsonify({"error": "Şifre en az 8 karakter olmalı."}), 400
    # Basit token örneği (gerçek projede JWT kullanın)
    token = str(uuid.uuid4())
    user_tokens[token] = email
    return jsonify({"token": token})

# Token ile kullanıcı eşleştirmesi için basit bir depolama
# Gerçek projede Redis veya veritabanı kullanılmalı
user_tokens = {}

# Token doğrulama fonksiyonu (basit versiyon)
def verify_token(token):
    return token in user_tokens

# Admin kontrolü fonksiyonu
def check_admin(email):
    user = db.users.find_one({"email": email})
    return user and user.get("role") == "admin"

# Atölye sorumlusu kontrolü fonksiyonu
def check_workshop_manager(email):
    user = db.users.find_one({"email": email})
    return user and user.get("role") in ["admin", "workshop_manager", "provincial_manager"]

# ============ BLUEPRINT KAYITLARI ============
# Randevu sistemi blueprint'ini kaydet
appointment_routes = create_appointment_routes(db, verify_token, check_admin, user_tokens)
app.register_blueprint(appointment_routes)

# Envanter sistemi blueprint'ini kaydet
inventory_routes = create_inventory_routes(db, verify_token, user_tokens, check_admin, check_workshop_manager, UPLOAD_FOLDER)
app.register_blueprint(inventory_routes, url_prefix='/api/inventory')
# ============ ============ ============ ============

def send_email(to_email, subject, body):
    """Basit SMTP üzerinden e-posta gönderimi."""
    if not SMTP_USER or not SMTP_PASSWORD:
        print("E-posta gönderimi için SMTP_USER/SMTP_PASSWORD tanımlı değil.")
        return False

    try:
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = SMTP_FROM or SMTP_USER
        msg["To"] = to_email

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(msg["From"], [to_email], msg.as_string())
        return True
    except Exception as e:
        print("E-posta gönderilemedi:", e)
        return False

@app.route("/api/user/profile", methods=["GET", "PUT"])
def get_user_profile():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not user_email:
        return jsonify({"error": "Kullanıcı bulunamadı"}), 404

    if request.method == "PUT":
        data = request.json or {}
        update_fields = {}
        for field in ["name", "bio", "phone"]:
            if field in data:
                update_fields[field] = data[field]
        if not update_fields:
            return jsonify({"error": "Güncellenecek veri yok"}), 400
        db.users.update_one({"email": user_email}, {"$set": update_fields})

    user = db.users.find_one({"email": user_email}, {"passwordHash": 0})
    if user:
        user["_id"] = str(user["_id"])
        if not user.get("role"):
            user["role"] = "student"
        return jsonify(user)
    return jsonify({"error": "Kullanıcı bulunamadı"}), 404
# ==================== CONTACT MANAGEMENT ENDPOINTS ====================

@app.route("/api/contact/admin/list", methods=["GET"])
def get_contact_list():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    try:
        # Filtre parametreleri
        status_filter = request.args.get("status", "")
        search_filter = request.args.get("search", "")
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
        
        # Filtre sorgusu oluştur
        query = {}
        
        if status_filter:
            query["status"] = status_filter
        
        if search_filter:
            query["$or"] = [
                {"name": {"$regex": search_filter, "$options": "i"}},
                {"email": {"$regex": search_filter, "$options": "i"}},
                {"subject": {"$regex": search_filter, "$options": "i"}},
                {"message": {"$regex": search_filter, "$options": "i"}}
            ]
        
        # Toplam sayı
        total = db.contacts.count_documents(query)
        total_pages = (total + limit - 1) // limit
        
        # Sayfalama
        skip = (page - 1) * limit
        
        # Verileri getir
        contacts = list(db.contacts.find(query)
            .sort("createdAt", -1)
            .skip(skip)
            .limit(limit))
        
        # _id'leri string'e çevir
        for contact in contacts:
            contact["_id"] = str(contact["_id"])
            # Varsayılan status değeri
            if "status" not in contact:
                contact["status"] = "pending"
        
        return jsonify({
            "success": True,
            "contacts": contacts,
            "total": total,
            "page": page,
            "limit": limit,
            "totalPages": total_pages
        })
        
    except Exception as e:
        print(f"Contact listesi alınırken hata: {e}")
        return jsonify({"success": False, "error": "Liste alınamadı"}), 500

@app.route("/api/contact/admin/stats", methods=["GET"])
def get_contact_stats():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    try:
        # Toplam sayı
        total = db.contacts.count_documents({})
        
        # Status'lere göre sayılar
        by_status = {
            "pending": db.contacts.count_documents({"status": "pending"}),
            "reviewed": db.contacts.count_documents({"status": "reviewed"}),
            "contacted": db.contacts.count_documents({"status": "contacted"}),
            "processed": db.contacts.count_documents({"status": "processed"}),
            "rejected": db.contacts.count_documents({"status": "rejected"})
        }
        
        # Son 7 gün için tarih hesapla
        from datetime import datetime, timedelta
        last_7_days = []
        
        for i in range(6, -1, -1):
            date = datetime.now() - timedelta(days=i)
            start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = date.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            # MongoDB'deki createdAt formatını kontrol et
            count = db.contacts.count_documents({
                "createdAt": {
                    "$gte": start_date.isoformat(),
                    "$lte": end_date.isoformat()
                }
            })
            
            last_7_days.append({
                "date": date.strftime("%Y-%m-%d"),
                "day": date.strftime("%a"),
                "count": count
            })
        
        return jsonify({
            "success": True,
            "stats": {
                "total": total,
                "byStatus": by_status,
                "last7Days": last_7_days
            }
        })
        
    except Exception as e:
        print(f"Contact istatistikleri alınırken hata: {e}")
        return jsonify({"success": False, "error": "İstatistikler alınamadı"}), 500

@app.route("/api/contact/admin/<contact_id>", methods=["GET"])
def get_contact_details(contact_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    try:
        from bson import ObjectId
        
        # Hem string hem ObjectId ile ara
        contact = db.contacts.find_one({"_id": contact_id})
        if not contact:
            try:
                contact = db.contacts.find_one({"_id": ObjectId(contact_id)})
            except:
                pass
        
        if not contact:
            return jsonify({"success": False, "error": "Form bulunamadı"}), 404
        
        # _id'yi string'e çevir
        contact["_id"] = str(contact["_id"])
        
        # submittedAt alanını kontrol et (eskiler için)
        if "submittedAt" not in contact and "createdAt" in contact:
            contact["submittedAt"] = contact["createdAt"]
        
        return jsonify({
            "success": True,
            "contact": contact
        })
        
    except Exception as e:
        print(f"Contact detayları alınırken hata: {e}")
        return jsonify({"success": False, "error": "Detaylar alınamadı"}), 500

@app.route("/api/contact/admin/<contact_id>/status", methods=["PATCH"])
def update_contact_status(contact_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    try:
        data = request.json or {}
        status = data.get("status")
        admin_notes = data.get("adminNotes")
        
        from bson import ObjectId
        
        # Güncelleme verisi
        update_data = {}
        if status:
            update_data["status"] = status
        if admin_notes is not None:
            update_data["adminNotes"] = admin_notes
        
        if not update_data:
            return jsonify({"success": False, "error": "Güncelleme verisi gerekli"}), 400
        
        # Contact'ı bul ve güncelle
        result = db.contacts.update_one({"_id": contact_id}, {"$set": update_data})
        if result.matched_count == 0:
            try:
                result = db.contacts.update_one({"_id": ObjectId(contact_id)}, {"$set": update_data})
            except:
                pass
        
        if result.matched_count == 0:
            return jsonify({"success": False, "error": "Form bulunamadı"}), 404
        
        # Güncellenmiş contact'ı getir
        contact = db.contacts.find_one({"_id": contact_id})
        if not contact:
            try:
                contact = db.contacts.find_one({"_id": ObjectId(contact_id)})
            except:
                pass
        
        contact["_id"] = str(contact["_id"])
        
        return jsonify({
            "success": True,
            "message": "Form güncellendi",
            "contact": contact
        })
        
    except Exception as e:
        print(f"Contact güncellenirken hata: {e}")
        return jsonify({"success": False, "error": "Güncelleme başarısız"}), 500

@app.route("/api/contact/admin/<contact_id>", methods=["DELETE"])
def delete_contact(contact_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    try:
        from bson import ObjectId
        
        # Contact'ı sil
        result = db.contacts.delete_one({"_id": contact_id})
        if result.deleted_count == 0:
            try:
                result = db.contacts.delete_one({"_id": ObjectId(contact_id)})
            except:
                pass
        
        if result.deleted_count > 0:
            return jsonify({"success": True, "message": "Form silindi"})
        else:
            return jsonify({"success": False, "error": "Form bulunamadı"}), 404
        
    except Exception as e:
        print(f"Contact silinirken hata: {e}")
        return jsonify({"success": False, "error": "Silme başarısız"}), 500
    
@app.route("/api/contact/submit", methods=["POST"])
def submit_contact_form():
    try:
        # CORS preflight isteği için
        if request.method == "OPTIONS":
            return '', 200
            
        data = request.json or {}
        
        # Gerekli alanları kontrol et
        required_fields = ["name", "email", "subject", "message"]
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"{field} alanı zorunludur"}), 400
        
        # Tüm form alanlarını al
        contact_data = {
            "_id": str(uuid.uuid4()),
            "name": data.get("name", "").strip(),
            "email": data.get("email", "").strip(),
            "phone": data.get("phone", "").strip(),
            "schoolInfo": data.get("schoolInfo", "").strip(),
            "birthDate": data.get("birthDate", ""),
            "subject": data.get("subject", "").strip(),
            "message": data.get("message", "").strip(),
            "contactMethod": data.get("contactMethod", "email"),
            "subscribe": data.get("subscribe", False),
            "createdAt": datetime.now().isoformat()
        }
        
        # Veritabanına kaydet
        db.contacts.insert_one(contact_data)
        
        # Başarılı yanıt
        return jsonify({
            "success": True,
            "message": "İletişim formunuz başarıyla gönderildi",
            "contactId": contact_data["_id"]
        }), 201
        
    except Exception as e:
        print(f"İletişim formu kaydetme hatası: {e}")
        return jsonify({
            "success": False,
            "message": "Form gönderilirken bir hata oluştu"
        }), 500
@app.route("/api/admin/users", methods=["GET"])
def get_all_users():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    users = list(db.users.find({}, {"passwordHash": 0}))
    for user in users:
        user["_id"] = str(user["_id"])
    return jsonify(users)

@app.route("/api/admin/courses", methods=["GET"])
def get_all_courses_admin():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    courses = list(db.courses.find({}))
    for course in courses:
        course["_id"] = str(course["_id"])
        # Kayıtlı öğrenci sayısı
        course["enrollmentCount"] = db.users.count_documents({"enrolledCourses": course["_id"], "role": "student"})
    return jsonify(courses)

@app.route("/api/admin/courses", methods=["POST"])
def create_course():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    data = request.json
    price_raw = data.get("price", 0)
    try:
        price = float(price_raw) if str(price_raw).strip() != "" else 0.0
    except (TypeError, ValueError):
        return jsonify({"error": "Fiyat sayısal olmalı"}), 400

    course = {
        "_id": str(uuid.uuid4()),
        "title": data.get("title"),
        "description": data.get("description"),
        "instructor": data.get("instructor"),
        "instructorEmail": data.get("instructorEmail", ""),
        "duration": data.get("duration"),
        "level": data.get("level", "Beginner"),
        "price": price,
        "image": "https://via.placeholder.com/300x200",
        "createdAt": datetime.now().isoformat(),
        "topics": []
    }
    
    db.courses.insert_one(course)
    course["_id"] = str(course["_id"])
    return jsonify(course)

@app.route("/api/admin/users/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    # Hem string ID hem ObjectId'yi dene
    from bson import ObjectId
    result = db.users.delete_one({"_id": user_id})
    if result.deleted_count == 0:
        try:
            result = db.users.delete_one({"_id": ObjectId(user_id)})
        except:
            pass
    
    if result.deleted_count > 0:
        return jsonify({"message": "Kullanıcı silindi"})
    return jsonify({"error": "Kullanıcı bulunamadı"}), 404

@app.route("/api/admin/courses/<course_id>", methods=["DELETE"])
def delete_course(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    # Hem string ID hem ObjectId'yi dene
    from bson import ObjectId
    result = db.courses.delete_one({"_id": course_id})
    if result.deleted_count == 0:
        try:
            result = db.courses.delete_one({"_id": ObjectId(course_id)})
        except:
            pass
    
    if result.deleted_count > 0:
        return jsonify({"message": "Kurs silindi"})
    return jsonify({"error": "Kurs bulunamadı"}), 404

@app.route("/api/admin/stats", methods=["GET"])
def get_admin_stats():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    total_users = db.users.count_documents({})
    total_courses = db.courses.count_documents({})
    
    # Toplam kayıt sayısını hesapla (her kullanıcının enrolledCourses array'inin toplamı)
    users_with_enrollments = list(db.users.find({}, {"enrolledCourses": 1}))
    total_enrollments = sum(len(user.get("enrolledCourses", [])) for user in users_with_enrollments)
    
    return jsonify({
        "totalUsers": total_users,
        "totalCourses": total_courses,
        "totalEnrollments": total_enrollments
    })

@app.route("/api/admin/instructors", methods=["GET"])
def get_instructors():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    instructors = list(db.users.find(
        {"role": {"$in": ["instructor", "admin"]}}, 
        {"passwordHash": 0}
    ))
    for instructor in instructors:
        instructor["_id"] = str(instructor["_id"])
    return jsonify(instructors)

@app.route("/api/admin/users/<user_id>/role", methods=["PUT"])
def update_user_role(user_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_admin(user_email):
        return jsonify({"error": "Admin yetkisi gerekli"}), 403
    
    data = request.json
    new_role = data.get("role")
    
    if new_role not in ["student", "instructor", "admin"]:
        return jsonify({"error": "Geçersiz rol"}), 400
    
    # Hem string ID hem ObjectId'yi dene
    from bson import ObjectId
    result = db.users.update_one({"_id": user_id}, {"$set": {"role": new_role}})
    if result.matched_count == 0:
        try:
            result = db.users.update_one({"_id": ObjectId(user_id)}, {"$set": {"role": new_role}})
        except:
            pass
    
    if result.matched_count > 0:
        return jsonify({"message": "Kullanıcı rolü güncellendi"})
    return jsonify({"error": "Kullanıcı bulunamadı"}), 404

# Blog/Forum API Endpoints

@app.route("/api/blog/course/<course_id>", methods=["GET"])
def get_course_blog_posts(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    posts = list(db.blog_posts.find({"courseId": course_id}).sort("createdAt", -1))
    for post in posts:
        post["_id"] = str(post["_id"])
        # Yorumları da ekle
        comments = list(db.blog_comments.find({"postId": post["_id"]}).sort("createdAt", 1))
        for comment in comments:
            comment["_id"] = str(comment["_id"])
        post["comments"] = comments
    
    return jsonify(posts)

@app.route("/api/blog/course/<course_id>", methods=["POST"])
def create_blog_post(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    user = db.users.find_one({"email": user_email})
    if not user:
        return jsonify({"error": "Kullanıcı bulunamadı"}), 404
    
    data = request.json
    
    # Duyuru sadece eğitmen/admin yazabilir
    if data.get("category") == "announcement" and user.get("role") not in ["instructor", "admin"]:
        return jsonify({"error": "Duyuru oluşturma yetkisi yok"}), 403
    
    post = {
        "_id": str(uuid.uuid4()),
        "courseId": course_id,
        "title": data.get("title"),
        "content": data.get("content"),
        "category": data.get("category", "question"),
        "authorEmail": user_email,
        "authorName": user.get("name", "Kullanıcı"),
        "authorRole": user.get("role", "student"),
        "createdAt": datetime.now().isoformat()
    }
    
    db.blog_posts.insert_one(post)
    post["_id"] = str(post["_id"])
    post["comments"] = []
    return jsonify(post)

@app.route("/api/blog/posts/<post_id>/comments", methods=["POST"])
def add_comment_to_post(post_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    user = db.users.find_one({"email": user_email})
    if not user:
        return jsonify({"error": "Kullanıcı bulunamadı"}), 404
    
    data = request.json
    comment = {
        "_id": str(uuid.uuid4()),
        "postId": post_id,
        "content": data.get("content"),
        "authorEmail": user_email,
        "authorName": user.get("name", "Kullanıcı"),
        "authorRole": user.get("role", "student"),
        "createdAt": datetime.now().isoformat()
    }
    
    db.blog_comments.insert_one(comment)
    comment["_id"] = str(comment["_id"])
    return jsonify(comment)

# Eğitmen kontrolü fonksiyonu
def check_instructor(email):
    user = db.users.find_one({"email": email})
    return user and user.get("role") in ["instructor", "admin"]

@app.route("/api/instructor/courses", methods=["GET"])
def get_instructor_courses():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403
    
    # Eğitmenin atandığı kursları getir
    user = db.users.find_one({"email": user_email})
    if user.get("role") == "admin":
        # Admin tüm kursları görebilir
        courses = list(db.courses.find({}))
    else:
        # Eğitmen sadece kendine atanan kursları görebilir
        courses = list(db.courses.find({"instructorEmail": user_email}))
    
    for course in courses:
        course["_id"] = str(course["_id"])
    return jsonify(courses)

@app.route("/api/instructor/courses/<course_id>/lessons", methods=["GET"])
def get_course_lessons(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403
    
    lessons = list(db.lessons.find({"courseId": course_id}))
    for lesson in lessons:
        lesson["_id"] = str(lesson["_id"])
    return jsonify(lessons)

@app.route("/api/instructor/courses/<course_id>/lessons", methods=["POST"])
def create_lesson(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403
    
    data = request.json
    lesson = {
        "_id": str(uuid.uuid4()),
        "courseId": course_id,
        "title": data.get("title"),
        "description": data.get("description"),
        "videoUrl": data.get("videoUrl", ""),
        "duration": data.get("duration"),
        "order": int(data.get("order", 1)),
        "createdAt": datetime.now().isoformat()
    }
    
    db.lessons.insert_one(lesson)
    lesson["_id"] = str(lesson["_id"])
    return jsonify(lesson)

@app.route("/api/instructor/courses/<course_id>/students", methods=["GET"])
def get_course_students(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    from bson import ObjectId
    query_ids = [course_id]
    try:
        query_ids.append(ObjectId(course_id))
    except Exception:
        pass

    students = list(db.users.find(
        {
            "enrolledCourses": {"$in": query_ids},
            "role": "student"
        },
        {"passwordHash": 0}
    ))

    for student in students:
        student["_id"] = str(student["_id"])
        student["enrolledAt"] = student.get("createdAt")

    return jsonify(students)

@app.route("/api/instructor/courses/<course_id>/assign-student", methods=["POST"])
def assign_student_to_course(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    data = request.json or {}
    # Accept either email or userId
    target_email = data.get("email")
    target_id = data.get("userId")

    if not target_email and not target_id:
        return jsonify({"error": "email veya userId gerekli"}), 400

    # Bul kullanıcı
    user = None
    from bson import ObjectId
    if target_email:
        user = db.users.find_one({"email": target_email})
    else:
        user = db.users.find_one({"_id": target_id})
        if not user:
            try:
                user = db.users.find_one({"_id": ObjectId(target_id)})
            except:
                pass

    if not user:
        return jsonify({"error": "Kullanıcı bulunamadı"}), 404

    # Kursu kullanıcıya ekle (varsa tekrar ekleme)
    enrolled = user.get("enrolledCourses", [])
    if course_id not in enrolled:
        db.users.update_one({"_id": user.get("_id")}, {"$push": {"enrolledCourses": course_id}})
        # Yeni atama e-postası gönder
        try:
            course = db.courses.find_one({"_id": course_id})
            if not course:
                try:
                    course = db.courses.find_one({"_id": ObjectId(course_id)})
                except Exception:
                    course = None
            course_title = course.get("title") if course else "Kurs"
            instructor_name = course.get("instructor") if course else "Eğitmen"
            client_url = os.environ.get("CLIENT_URL", "http://localhost:3000")
            subject = f"Yeni kurs ataması: {course_title}"
            body = (
                "Merhaba,\n\n"
                f"{course_title} kursuna atandınız.\n"
                f"Eğitmen: {instructor_name}\n"
                f"Kursa giriş: {client_url}\n\n"
                "Başarılar."
            )
            if user.get("email"):
                send_email(user.get("email"), subject, body)
        except Exception as e:
            print("Atama e-postası gönderilemedi:", e)
        return jsonify({"message": "Öğrenci kursa atandı", "userEmail": user.get("email")})

    return jsonify({"message": "Öğrenci zaten bu kursa kayıtlı"})


# ============ YOKLAMA (ATTENDANCE) ENDPOINT'LERİ ============
@app.route("/api/instructor/courses/<course_id>/attendance", methods=["GET"])
def get_course_attendance(course_id):
    """Seçili kursun yoklama geçmişini ve temel istatistiklerini döner."""
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    # Kayıtları en yeni tarihe göre sırala
    records = list(db.attendance_records.find({"courseId": course_id}).sort("createdAt", -1))

    for record in records:
        record["_id"] = str(record.get("_id"))

    # İstatistikleri hesapla
    distinct_lessons = {rec.get("lessonId") for rec in records if rec.get("lessonId")}
    total_records = len(records)

    percentages = []
    for rec in records:
        attendance = rec.get("attendance") or {}
        total = len(attendance)
        if total == 0:
            continue
        present = len([v for v in attendance.values() if v == "present"])
        percentages.append((present / total) * 100)

    avg_attendance = round(sum(percentages) / len(percentages)) if percentages else 0

    stats = {
        "totalLessons": len(distinct_lessons),
        "totalAttendanceRecords": total_records,
        "averageAttendance": avg_attendance,
    }

    return jsonify({"attendance": records, "stats": stats})


@app.route("/api/instructor/courses/<course_id>/lessons/<lesson_id>/attendance", methods=["POST"])
def save_attendance(course_id, lesson_id):
    """Ders için yoklama kaydeder."""
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    data = request.json or {}
    attendance = data.get("attendance") or {}

    if not isinstance(attendance, dict) or len(attendance) == 0:
        return jsonify({"error": "Geçerli yoklama verisi gönderin"}), 400

    now_iso = datetime.utcnow().isoformat()
    record = {
        "_id": str(uuid.uuid4()),
        "courseId": course_id,
        "lessonId": lesson_id,
        "attendance": attendance,
        "date": now_iso,
        "createdAt": now_iso,
    }

    db.attendance_records.insert_one(record)

    # Öğrencinin devamsızlığı %50'nin altına düştüyse ebeveyne e-posta gönder
    try:
        try:
            from bson import ObjectId
        except Exception:
            ObjectId = None

        course = db.courses.find_one({"_id": course_id})
        if not course and ObjectId:
            try:
                course = db.courses.find_one({"_id": ObjectId(course_id)})
            except Exception:
                course = None

        course_title = course.get("title", "Kurs") if course else "Kurs"
        instructor_name = course.get("instructor", "Eğitmen") if course else "Eğitmen"

        course_records = list(db.attendance_records.find({"courseId": course_id}))

        for student_id in attendance.keys():
            student = db.users.find_one({"_id": student_id})
            if not student and ObjectId:
                try:
                    student = db.users.find_one({"_id": ObjectId(student_id)})
                except Exception:
                    student = None
            if not student:
                continue

            parent_email = student.get("parentEmail")
            if not parent_email:
                continue

            present_count = 0
            total_count = 0
            for rec in course_records:
                att_map = rec.get("attendance") or {}
                if student_id in att_map:
                    total_count += 1
                    if att_map.get(student_id) == "present":
                        present_count += 1
            if total_count == 0:
                continue

            percentage = round((present_count / total_count) * 100)
            if percentage < 50:
                subject = f"Devamsızlık Uyarısı - {course_title}"
                body = (
                    "Merhaba,\n\n"
                    f"{student.get('name', 'Öğrenci')} adlı öğrencinin {course_title} dersindeki katılım oranı %{percentage}'nin altındadır.\n"
                    f"Eğitmen: {instructor_name}\n"
                    "Lütfen öğrencinizin derse katılımını takip ediniz.\n\n"
                    "İyi günler."
                )
                send_email(parent_email, subject, body)
    except Exception as e:
        print("Devamsızlık e-posta uyarısı gönderilemedi:", e)

    return jsonify({"success": True, "record": record})


def collect_assignment_recipients(assigned_to, course_id):
    """assigned_to boşsa kursa kayıtlı tüm öğrencileri hedefle, değilse listedeki kullanıcıları e-posta adresine çevir."""
    recipients = set()
    parent_recipients = set()
    try:
        from bson import ObjectId
    except Exception:
        ObjectId = None

    if assigned_to:
        for target in assigned_to:
            if not target:
                continue
            # Doğrudan e-posta verildiyse
            if isinstance(target, str) and "@" in target:
                recipients.add(target)
                continue
            # ID verildiyse kullanıcıyı bulmaya çalış
            user = db.users.find_one({"_id": target})
            if not user and ObjectId:
                try:
                    user = db.users.find_one({"_id": ObjectId(target)})
                except Exception:
                    user = None
            if not user:
                user = db.users.find_one({"email": target})
            if user and user.get("email"):
                recipients.add(user.get("email"))
                if user.get("parentEmail"):
                    parent_recipients.add(user.get("parentEmail"))
    else:
        query_ids = [course_id]
        if ObjectId:
            try:
                query_ids.append(ObjectId(course_id))
            except Exception:
                pass
        for student in db.users.find({"enrolledCourses": {"$in": query_ids}, "role": "student"}):
            if student.get("email"):
                recipients.add(student.get("email"))
            if student.get("parentEmail"):
                parent_recipients.add(student.get("parentEmail"))

    return list(recipients), list(parent_recipients)


@app.route("/api/instructor/courses/<course_id>/assignments", methods=["POST"])
def create_assignment_for_course(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    data = request.json or {}
    title = data.get("title")
    description = data.get("description", "")
    dueDate = data.get("dueDate")
    assignedTo = data.get("assignedTo", [])  # array of emails or userIds

    if not title:
        return jsonify({"error": "Başlık gerekli"}), 400

    assignment = {
        "_id": str(uuid.uuid4()),
        "courseId": course_id,
        "title": title,
        "description": description,
        "dueDate": dueDate,
        "assignedTo": assignedTo,
        "createdBy": user_email,
        "createdAt": datetime.now().isoformat()
    }

    db.assignments.insert_one(assignment)
    # Ödev ataması yapıldığında e-posta ile bilgilendir
    try:
        recipients, parent_recipients = collect_assignment_recipients(assignedTo, course_id)
        course = db.courses.find_one({"_id": course_id})
        if not course:
            try:
                from bson import ObjectId
                course = db.courses.find_one({"_id": ObjectId(course_id)})
            except Exception:
                course = None

        course_title = course.get("title") if course else "Kurs"
        client_url = os.environ.get("CLIENT_URL", "http://localhost:3000")
        deadline_text = dueDate or "Belirtilmedi"

        subject = f"Yeni ödev: {title}"
        body_template = (
            "Merhaba,\n\n"
            f"{course_title} dersi için size yeni bir ödev atandı.\n\n"
            f"Ödev: {title}\n"
            f"Açıklama: {description or 'Açıklama yok'}\n"
            f"Son tarih: {deadline_text}\n"
            f"Kursa giriş: {client_url}/assignments\n\n"
            "Başarılar."
        )

        for recipient in recipients:
            send_email(recipient, subject, body_template)
        for parent_recipient in parent_recipients:
            parent_body = (
                "Merhaba ebeveyn,\n\n"
                f"{course_title} dersi için çocuğunuza yeni bir ödev atandı.\n\n"
                f"Ödev: {title}\n"
                f"Açıklama: {description or 'Açıklama yok'}\n"
                f"Son tarih: {deadline_text}\n"
                f"Detaylar: {client_url}/assignments\n\n"
                "Bilginize sunarız."
            )
            send_email(parent_recipient, subject, parent_body)
    except Exception as e:
        # Bildirim hatasını loglayıp devam et
        print("Ödev e-posta bildirimi başarısız:", e)

    assignment["_id"] = str(assignment["_id"])
    return jsonify(assignment)


@app.route("/api/instructor/courses/<course_id>/assignments", methods=["GET"])
def list_course_assignments(course_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    assignments = list(db.assignments.find({"courseId": course_id}))
    for a in assignments:
        a["_id"] = str(a["_id"])
    return jsonify(assignments)


@app.route("/api/instructor/courses/<course_id>/assignments/<assignment_id>", methods=["PUT", "PATCH"])
def update_assignment(course_id, assignment_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    data = request.json or {}
    updates = {}
    for field in ["title", "description", "dueDate"]:
        if field in data:
            updates[field] = data.get(field)

    if not updates:
        return jsonify({"error": "Güncellenecek alan belirtilmedi"}), 400

    assignment = db.assignments.find_one({"_id": assignment_id})
    if not assignment:
        try:
            from bson import ObjectId
            assignment = db.assignments.find_one({"_id": ObjectId(assignment_id)})
        except Exception:
            assignment = None
    if not assignment:
        return jsonify({"error": "Ödev bulunamadı"}), 404

    if assignment.get("courseId") != course_id:
        return jsonify({"error": "Bu kursa ait ödev değil"}), 403

    if updates.get("dueDate") == "":
        updates["dueDate"] = None

    db.assignments.update_one({"_id": assignment.get("_id")}, {"$set": updates})
    updated = db.assignments.find_one({"_id": assignment.get("_id")})
    if updated:
        updated["_id"] = str(updated["_id"])
    return jsonify(updated or {"message": "Güncellendi"})


@app.route("/api/instructor/courses/<course_id>/assignments/<assignment_id>", methods=["DELETE"])
def delete_assignment(course_id, assignment_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    assignment = db.assignments.find_one({"_id": assignment_id})
    if not assignment:
        try:
            from bson import ObjectId
            assignment = db.assignments.find_one({"_id": ObjectId(assignment_id)})
        except Exception:
            assignment = None
    if not assignment:
        return jsonify({"error": "Ödev bulunamadı"}), 404

    if assignment.get("courseId") != course_id:
        return jsonify({"error": "Bu kursa ait ödev değil"}), 403

    db.assignments.delete_one({"_id": assignment.get("_id")})
    try:
        db.submissions.delete_many({"assignmentId": assignment.get("_id")})
    except Exception:
        # Eğer submissions koleksiyonu yoksa sessizce geç
        pass
    return jsonify({"message": "Ödev silindi"})


@app.route("/api/user/assignments", methods=["GET"])
def get_user_assignments():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    user = db.users.find_one({"email": user_email})
    if not user:
        return jsonify({"error": "Kullanıcı bulunamadı"}), 404

    # Atanan ödevler: ya assignedTo içinde e-posta varsa ya da kullanıcının enrolledCourses içindeki kurslar
    assigned = list(db.assignments.find({
        "$or": [
            {"assignedTo": user_email},
            {"courseId": {"$in": user.get("enrolledCourses", [])}}
        ]
    }))
    for a in assigned:
        a["_id"] = str(a["_id"])
        # attach course info (title/description) when available to help frontend
        course = None
        try:
            from bson import ObjectId
            course = db.courses.find_one({"_id": a.get("courseId")})
            if not course and a.get("courseId"):
                try:
                    course = db.courses.find_one({"_id": ObjectId(a.get("courseId"))})
                except:
                    course = None
        except Exception:
            # bson may not be available or lookup failed; ignore and continue
            course = db.courses.find_one({"_id": a.get("courseId")}) if a.get("courseId") else None
        if course:
            a["courseTitle"] = course.get("title")
            a["courseDescription"] = course.get("description")
        else:
            a["courseTitle"] = None
            a["courseDescription"] = None

        # attach submission status for this user if exists (latest submission)
        try:
            submission = db.submissions.find_one({"assignmentId": a["_id"], "studentEmail": user_email}, sort=[("submittedAt", -1)])
        except Exception:
            submission = db.submissions.find_one({"assignmentId": a["_id"], "studentEmail": user_email})
        # attach submission count (how many times user submitted this assignment)
        try:
            count = db.submissions.count_documents({"assignmentId": a["_id"], "studentEmail": user_email})
        except Exception:
            count = 0
        a["submissionCount"] = int(count)
        if submission:
            submission["_id"] = str(submission["_id"])
            a["submission"] = submission
        else:
            a["submission"] = None
    return jsonify(assigned)


@app.route("/api/assignments/<assignment_id>/submit", methods=["POST"])
def submit_assignment(assignment_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    user = db.users.find_one({"email": user_email})
    if not user:
        return jsonify({"error": "Kullanıcı bulunamadı"}), 404

    data = request.json or {}
    content = data.get("content", "")
    if not content:
        return jsonify({"error": "İçerik gerekli"}), 400

    # Find assignment
    from bson import ObjectId
    assignment = db.assignments.find_one({"_id": assignment_id})
    if not assignment:
        try:
            assignment = db.assignments.find_one({"_id": ObjectId(assignment_id)})
        except:
            pass
    if not assignment:
        return jsonify({"error": "Ödev bulunamadı"}), 404

    # Check student is allowed: either assignedTo contains email or enrolledCourses contains courseId
    allowed = False
    if user_email in assignment.get("assignedTo", []):
        allowed = True
    if assignment.get("courseId") in user.get("enrolledCourses", []):
        allowed = True
    if not allowed:
        return jsonify({"error": "Ödev teslim etme yetkiniz yok"}), 403

    # Enforce deadline and max attempts (max 3)
    now_dt = datetime.now()
    if assignment.get("dueDate"):
        try:
            due_dt = datetime.fromisoformat(assignment.get("dueDate"))
            if now_dt > due_dt:
                return jsonify({"error": "Son tarih geçti. Teslim kabul edilmiyor."}), 403
        except Exception:
            # if dueDate not parseable, ignore strict check
            pass

    # count previous submissions
    try:
        existing_count = db.submissions.count_documents({"assignmentId": assignment["_id"], "studentEmail": user_email})
    except Exception:
        existing_count = 0
    if existing_count >= 3:
        return jsonify({"error": "Maksimum 3 deneme hakkı doldu."}), 403

    # create a new text submission record (we keep history of attempts)
    now_iso = now_dt.isoformat()
    new_sub = {
        "_id": str(uuid.uuid4()),
        "assignmentId": assignment["_id"],
        "studentEmail": user_email,
        "content": content,
        "fileName": None,
        "fileUrl": None,
        "submittedAt": now_iso,
        "grade": None,
        "feedback": None
    }
    db.submissions.insert_one(new_sub)
    new_sub["_id"] = str(new_sub["_id"])

    # Teslim sonrası öğrenciye bilgilendirme e-postası
    try:
        course = None
        try:
            from bson import ObjectId
            course = db.courses.find_one({"_id": assignment.get("courseId")}) or db.courses.find_one({"_id": ObjectId(assignment.get("courseId"))})
        except Exception:
            course = db.courses.find_one({"_id": assignment.get("courseId")})

        course_title = course.get("title") if course else "Kurs"
        subject = f"Ödev teslim edildi: {assignment.get('title')}"
        body = (
            "Merhaba,\n\n"
            f"{course_title} için '{assignment.get('title')}' ödevini teslim ettiniz.\n"
            f"Teslim tarihi: {now_iso}\n\n"
            "Başarılar."
        )
        send_email(user_email, subject, body)
    except Exception as e:
        print("Teslim bildirimi e-postası gönderilemedi:", e)

    return jsonify(new_sub)


@app.route("/api/assignments/<assignment_id>/submissions", methods=["GET"])
def list_submissions_for_assignment(assignment_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    submissions = list(db.submissions.find({"assignmentId": assignment_id}))
    for s in submissions:
        s["_id"] = str(s["_id"])
    return jsonify(submissions)


@app.route("/api/assignments/<assignment_id>/my-submissions", methods=["GET"])
def my_submissions_for_assignment(assignment_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    submissions = list(db.submissions.find({"assignmentId": assignment_id, "studentEmail": user_email}))
    for s in submissions:
        s["_id"] = str(s["_id"])
    return jsonify(submissions)


@app.route("/api/assignments/<assignment_id>/submit-file", methods=["POST"])
def submit_assignment_file(assignment_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    user = db.users.find_one({"email": user_email})
    if not user:
        return jsonify({"error": "Kullanıcı bulunamadı"}), 404

    # Find assignment
    from bson import ObjectId
    assignment = db.assignments.find_one({"_id": assignment_id})
    if not assignment:
        try:
            assignment = db.assignments.find_one({"_id": ObjectId(assignment_id)})
        except:
            pass
    if not assignment:
        return jsonify({"error": "Ödev bulunamadı"}), 404

    # Check permission
    allowed = False
    if user_email in assignment.get("assignedTo", []):
        allowed = True
    if assignment.get("courseId") in user.get("enrolledCourses", []):
        allowed = True
    if not allowed:
        return jsonify({"error": "Ödev teslim etme yetkiniz yok"}), 403
    # Enforce deadline and max attempts BEFORE saving file
    now_dt = datetime.now()
    if assignment.get("dueDate"):
        try:
            due_dt = datetime.fromisoformat(assignment.get("dueDate"))
            if now_dt > due_dt:
                return jsonify({"error": "Son tarih geçti. Teslim kabul edilmiyor."}), 403
        except Exception:
            pass

    try:
        existing_count = db.submissions.count_documents({"assignmentId": assignment["_id"], "studentEmail": user_email})
    except Exception:
        existing_count = 0
    if existing_count >= 3:
        return jsonify({"error": "Maksimum 3 deneme hakkı doldu."}), 403

    # Handle file
    if 'file' not in request.files:
        return jsonify({"error": "file alanı gerekli"}), 400
    f = request.files['file']
    if f.filename == '':
        return jsonify({"error": "Geçersiz dosya adı"}), 400
    # save file
    ext = os.path.splitext(f.filename)[1]
    fname = f"{uuid.uuid4()}{ext}"
    save_path = os.path.join(UPLOAD_FOLDER, fname)
    f.save(save_path)
    # Return absolute URL to the uploaded file so frontend (different origin) can access it
    from flask import request as _flask_request
    file_url = _flask_request.url_root.rstrip('/') + f"/uploads/{fname}"

    content = request.form.get('content', '')
    now = now_dt.isoformat()
    new_sub = {
        "_id": str(uuid.uuid4()),
        "assignmentId": assignment["_id"],
        "studentEmail": user_email,
        "content": content,
        "fileName": f.filename,
        "fileUrl": file_url,
        "submittedAt": now,
        "grade": None,
        "feedback": None
    }
    db.submissions.insert_one(new_sub)
    new_sub["_id"] = str(new_sub["_id"])
    return jsonify(new_sub)


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route('/api/submissions/<submission_id>/grade', methods=["POST"])
def grade_submission(submission_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401

    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403

    data = request.json or {}
    grade = data.get('grade')
    feedback = data.get('feedback')
    if grade is None:
        return jsonify({"error": "grade gerekli"}), 400

    # update submission
    from bson import ObjectId
    result = db.submissions.update_one({"_id": submission_id}, {"$set": {"grade": grade, "feedback": feedback}})
    if result.matched_count == 0:
        try:
            result = db.submissions.update_one({"_id": ObjectId(submission_id)}, {"$set": {"grade": grade, "feedback": feedback}})
        except:
            pass

    if result.matched_count == 0:
        return jsonify({"error": "Submission bulunamadı"}), 404

    sub = db.submissions.find_one({"_id": submission_id})
    if not sub:
        try:
            sub = db.submissions.find_one({"_id": ObjectId(submission_id)})
        except:
            pass
    if not sub:
        return jsonify({"error": "Submission bulunamadı"}), 404
    sub["_id"] = str(sub["_id"])

    # Not girildiğinde öğrenciye bilgilendirme e-postası gönder
    try:
        assignment = db.assignments.find_one({"_id": sub.get("assignmentId")})
        course = None
        if assignment and assignment.get("courseId"):
            try:
                from bson import ObjectId
                course = db.courses.find_one({"_id": assignment.get("courseId")}) or db.courses.find_one({"_id": ObjectId(assignment.get("courseId"))})
            except Exception:
                course = db.courses.find_one({"_id": assignment.get("courseId")})

        course_title = course.get("title") if course else "Kurs"
        client_url = os.environ.get("CLIENT_URL", "http://localhost:3000")
        subject = f"Notlandirildi: {assignment.get('title') if assignment else 'Odev'}"
        body = (
            "Merhaba,\n\n"
            f"{course_title} icindeki '{assignment.get('title') if assignment else 'Odev'}' icin notunuz: {grade}.\n"
            f"Geri bildirim: {feedback or 'Belirtilmedi'}\n"
            f"Detaylar: {client_url}/assignments\n\n"
            "Basarilar."
        )
        send_email(sub.get("studentEmail"), subject, body)

        # Ebeveyn bilgilendirmesi
        try:
            student_user = db.users.find_one({"email": sub.get("studentEmail")})
            parent_email = student_user.get("parentEmail") if student_user else None
            if parent_email:
                parent_body = (
                    "Merhaba ebeveyn,\n\n"
                    f"{course_title} dersindeki '{assignment.get('title') if assignment else 'Odev'}' ödevi notlandı.\n"
                    f"Öğrencinizin notu: {grade}\n"
                    f"Geri bildirim: {feedback or 'Belirtilmedi'}\n"
                    f"Detaylar: {client_url}/assignments\n\n"
                    "Bilginize sunarız."
                )
                send_email(parent_email, subject, parent_body)
        except Exception:
            pass
    except Exception as e:
        print("Notlandirma e-postasi gonderilemedi:", e)

    return jsonify(sub)

@app.route("/api/instructor/lessons/<lesson_id>", methods=["DELETE"])
def delete_lesson(lesson_id):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not verify_token(token):
        return jsonify({"error": "Geçersiz token"}), 401
    
    user_email = user_tokens.get(token)
    if not check_instructor(user_email):
        return jsonify({"error": "Eğitmen yetkisi gerekli"}), 403
    
    from bson import ObjectId
    result = db.lessons.delete_one({"_id": lesson_id})
    if result.deleted_count == 0:
        try:
            result = db.lessons.delete_one({"_id": ObjectId(lesson_id)})
        except:
            pass
    
    if result.deleted_count > 0:
        return jsonify({"message": "Ders silindi"})
    return jsonify({"error": "Ders bulunamadı"}), 404
@app.route("/api/contact", methods=["POST"])
def submit_contact():
    # Public contact endpoint - stores messages in db.contacts
    data = request.json or {}
    
    # Tüm alanları al
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    schoolInfo = data.get("schoolInfo", "").strip()
    birthDate = data.get("birthDate", "")
    subject = data.get("subject", "").strip()
    message = data.get("message", "").strip()
    contactMethod = data.get("contactMethod", "email")
    subscribe = data.get("subscribe", False)

    # Zorunlu alanları kontrol et
    if not name or not email or not message:
        return jsonify({"error": "Ad, e-posta ve mesaj alanları zorunludur."}), 400

    contact = {
        "_id": str(uuid.uuid4()),
        "name": name,
        "email": email,
        "phone": phone,
        "schoolInfo": schoolInfo,
        "birthDate": birthDate,
        "subject": subject,
        "message": message,
        "contactMethod": contactMethod,
        "subscribe": subscribe,
        "createdAt": datetime.now().isoformat()
    }

    try:
        db.contacts.insert_one(contact)
    except Exception as e:
        print("Contact kaydedilemedi:", e)
        return jsonify({"error": "Mesaj kaydedilemedi."}), 500

    contact["_id"] = str(contact["_id"])
    return jsonify({"success": True, "message": "Mesaj alındı.", "contact": contact}), 201

# Şifre sıfırlama endpoint'i (token üretir ve kullanıcıya kaydeder)

@app.route("/api/forgot-password", methods=["POST"])
def forgot_password():
    data = request.json or {}
    email = data.get("email", "").strip()
    if not email:
        return jsonify({"error": "E-posta zorunlu."}), 400
    user = db.users.find_one({"email": email})
    if user:
        reset_token = str(uuid.uuid4())
        db.users.update_one({"email": email}, {"$set": {"resetToken": reset_token, "resetTokenCreatedAt": datetime.now().isoformat()}})
        # E-posta ile gönderim
        try:
            # Gmail SMTP ayarları
            smtp_server = "smtp.gmail.com"
            smtp_port = 587
            sender_email = "aysezivali73@gmail.com"
            sender_password = os.environ.get("GMAIL_APP_PASSWORD")
            if not sender_password:
                print("GMAIL_APP_PASSWORD ortam değişkeni tanımlı değil!")
            # Reset linki (frontend URL'ini güncelleyin)
            reset_link = f"http://localhost:3000/reset-password?token={reset_token}"
            subject = "Şifre Sıfırlama Talebi"
            body = f"""
Merhaba {user.get('name','')},

Şifrenizi sıfırlamak için aşağıdaki bağlantıya tıklayın:
{reset_link}

Eğer bu talebi siz yapmadıysanız, bu e-postayı dikkate almayınız.
"""
            msg = MIMEText(body, "plain", "utf-8")
            msg["Subject"] = subject
            msg["From"] = sender_email
            msg["To"] = email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, [email], msg.as_string())
        except Exception as e:
            print("Şifre sıfırlama e-postası gönderilemedi:", e)
    # Güvenlik için her zaman aynı mesajı döndür
    return jsonify({"message": "Eğer bu e-posta ile kayıtlı bir kullanıcı varsa, şifre sıfırlama bağlantısı gönderildi."})

# Şifre sıfırlama (token ile yeni şifre belirleme)
@app.route("/api/reset-password", methods=["POST"])
def reset_password():
    data = request.json or {}
    token = data.get("token", "").strip()
    new_password = data.get("password", "").strip()
    if not token or not new_password:
        return jsonify({"error": "Token ve yeni şifre zorunlu."}), 400
    if len(new_password) < 8:
        return jsonify({"error": "Şifre en az 8 karakter olmalı."}), 400
    user = db.users.find_one({"resetToken": token})
    if not user:
        return jsonify({"error": "Geçersiz veya süresi dolmuş token."}), 400
    # Token süresi kontrolü (opsiyonel, ör: 1 saat)
    try:
        created_at = user.get("resetTokenCreatedAt")
        if created_at:
            created_dt = datetime.fromisoformat(created_at)
            if (datetime.now() - created_dt).total_seconds() > 3600:
                return jsonify({"error": "Token süresi dolmuş."}), 400
    except Exception:
        pass
    # Şifreyi güncelle ve token'ı sil
    db.users.update_one({"_id": user["_id"]}, {"$set": {"passwordHash": generate_password_hash(new_password)}, "$unset": {"resetToken": "", "resetTokenCreatedAt": ""}})
    return jsonify({"message": "Şifre başarıyla güncellendi."})

if __name__ == "__main__":
    app.run(port=5000, debug=True)
