from pymongo import MongoClient
from werkzeug.security import generate_password_hash
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.environ.get("DB_NAME", "ihh")

client = MongoClient(MONGODB_URI)
db = client[DB_NAME]

def setup_initial_data():
    # Admin kullanıcısı oluştur
    admin_exists = db.users.find_one({"email": "admin@example.com"})
    if not admin_exists:
        admin_user = {
            "name": "Admin User",
            "email": "admin@example.com",
            "passwordHash": generate_password_hash("admin123"),
            "role": "admin",
            "enrolledCourses": [],
            "createdAt": datetime.now().isoformat()
        }
        db.users.insert_one(admin_user)
        print("Admin kullanıcısı oluşturuldu: admin@example.com / admin123")
    
    # Örnek eğitmen oluştur
    instructor_exists = db.users.find_one({"email": "instructor5@example.com"})
    if not instructor_exists:
        instructor_user = {
            "name": "mehmet Yılmaz",
            "email": "instructor5@example.com",
            "passwordHash": generate_password_hash("instructor1234"),
            "role": "instructor",
            "enrolledCourses": ["course-1"],
            "createdAt": datetime.now().isoformat()
        }
        db.users.insert_one(instructor_user)
        print("Eğitmen kullanıcısı oluşturuldu: instructor5@example.com / instructor1234")

    # Örnek öğrenci oluştur
    student_exists = db.users.find_one({"email": "student@example.com"})
    if not student_exists:
        student_user = {
            "name": "Öğrenci User",
            "email": "student@example.com",
            "passwordHash": generate_password_hash("student123"),
            "role": "student",
            "enrolledCourses": ["course-1"],  # Python kursuna kayıtlı
            "createdAt": datetime.now().isoformat()
        }
        db.users.insert_one(student_user)
        print("Öğrenci kullanıcısı oluşturuldu: student@example.com / student123")
    
    # Örnek kurslar oluştur
    if db.courses.count_documents({}) == 0:
        sample_courses = [
            {
                "_id": "course-1",
                "title": "Python Programlama Temelleri",
                "description": "Python programlama dilinin temellerini öğrenin",
                "instructor": "Ahmet Yılmaz",
                "instructorEmail": "instructor@example.com",
                "duration": "6 hafta",
                "level": "Beginner",
                "price": 299.99,
                "image": "https://via.placeholder.com/300x200",
                "createdAt": "2024-01-15",
                "topics": ["Değişkenler", "Fonksiyonlar", "Döngüler", "Listeler"]
            },
            {
                "_id": "course-2",
                "title": "React.js Geliştiricisi",
                "description": "Modern React.js ile web uygulamaları geliştirin",
                "instructor": "Zeynep Kaya",
                "instructorEmail": "admin@example.com",
                "duration": "8 hafta",
                "level": "Intermediate",
                "price": 399.99,
                "image": "https://via.placeholder.com/300x200",
                "createdAt": "2024-01-20",
                "topics": ["Componentler", "State Yönetimi", "Hooks", "Routing"]
            },
            {
                "_id": "course-3",
                "title": "MongoDB Veritabanı",
                "description": "NoSQL veritabanı MongoDB ile veri yönetimi",
                "instructor": "Mehmet Özkan",
                "instructorEmail": "instructor@example.com",
                "duration": "4 hafta",
                "level": "Intermediate",
                "price": 199.99,
                "image": "https://via.placeholder.com/300x200",
                "createdAt": "2024-01-25",
                "topics": ["Koleksiyonlar", "Sorgular", "İndeksleme", "Aggregation"]
            }
        ]
        
        db.courses.insert_many(sample_courses)
        print(f"{len(sample_courses)} örnek kurs oluşturuldu")
    
    # Örnek dersler oluştur
    if db.lessons.count_documents({}) == 0:
        sample_lessons = [
            {
                "_id": "lesson-1",
                "courseId": "course-1",
                "title": "Python'a Giriş",
                "description": "Python nedir, neden kullanılır ve nasıl kurulur?",
                "videoUrl": "https://www.youtube.com/watch?v=example1",
                "duration": "30 dakika",
                "order": 1,
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "lesson-2",
                "courseId": "course-1",
                "title": "Değişkenler ve Veri Tipleri",
                "description": "Python'da değişken tanımlama ve temel veri tipleri",
                "videoUrl": "https://www.youtube.com/watch?v=example2",
                "duration": "45 dakika",
                "order": 2,
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "lesson-3",
                "courseId": "course-1",
                "title": "Kontrol Yapıları",
                "description": "If-else blokları ve döngüler",
                "videoUrl": "https://www.youtube.com/watch?v=example3",
                "duration": "60 dakika",
                "order": 3,
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "lesson-4",
                "courseId": "course-2",
                "title": "React'e Giriş",
                "description": "React nedir ve neden kullanılır?",
                "videoUrl": "https://www.youtube.com/watch?v=example4",
                "duration": "40 dakika",
                "order": 1,
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "lesson-5",
                "courseId": "course-2",
                "title": "Component Yapısı",
                "description": "React componentleri nasıl oluşturulur?",
                "videoUrl": "https://www.youtube.com/watch?v=example5",
                "duration": "50 dakika",
                "order": 2,
                "createdAt": datetime.now().isoformat()
            }
        ]
        
        db.lessons.insert_many(sample_lessons)
        print(f"{len(sample_lessons)} örnek ders oluşturuldu")
    
    # Örnek blog gönderileri oluştur
    if db.blog_posts.count_documents({}) == 0:
        sample_posts = [
            {
                "_id": "post-1",
                "courseId": "course-1",
                "title": "Python kursu hakkında genel sorular",
                "content": "Python öğrenmeye yeni başladım. En önemli kavramları öğrenmek için hangi sırayla ilerlemem gerekiyor?",
                "category": "question",
                "authorEmail": "student@example.com",
                "authorName": "Öğrenci User",
                "authorRole": "student",
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "post-2",
                "courseId": "course-1",
                "title": "Kurs müfredatı güncellendi",
                "content": "Sevgili öğrenciler, Python kursu müfredatına yeni örnekler ve projeler eklendi. Lütfen ders materyallerini kontrol edin.",
                "category": "announcement",
                "authorEmail": "instructor@example.com",
                "authorName": "Ahmet Yılmaz",
                "authorRole": "instructor",
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "post-3",
                "courseId": "course-2",
                "title": "React Hooks ile ilgili tartışma",
                "content": "useState ve useEffect hooks'larının kullanım alanları hakkında deneyimlerinizi paylaşabilir miyiz?",
                "category": "discussion",
                "authorEmail": "student@example.com",
                "authorName": "Öğrenci User",
                "authorRole": "student",
                "createdAt": datetime.now().isoformat()
            }
        ]
        
        db.blog_posts.insert_many(sample_posts)
        print(f"{len(sample_posts)} örnek blog gönderisi oluşturuldu")
        
        # Örnek yorumlar oluştur
        sample_comments = [
            {
                "_id": "comment-1",
                "postId": "post-1",
                "content": "Öncelikle Python syntax'ını öğrenin, sonra data types ve control structures'a geçin. Pratik yaparak ilerleyin!",
                "authorEmail": "instructor@example.com",
                "authorName": "Ahmet Yılmaz",
                "authorRole": "instructor",
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "comment-2",
                "postId": "post-3",
                "content": "useState state yönetimi için, useEffect ise side effects (API calls, subscriptions) için kullanılır. İkisi de çok önemli!",
                "authorEmail": "instructor@example.com",
                "authorName": "Ahmet Yılmaz",
                "authorRole": "instructor",
                "createdAt": datetime.now().isoformat()
            }
        ]
        
        db.blog_comments.insert_many(sample_comments)
        print(f"{len(sample_comments)} örnek yorum oluşturuldu")
    
    # Örnek ödevler/assignments oluştur
    if db.assignments.count_documents({}) == 0:
        sample_assignments = [
            {
                "_id": "assign-1",
                "courseId": "course-1",
                "title": "Python Temel Ödev",
                "description": "Basit bir Python scripti yazın: kullanıcıdan isim alın ve merhaba deyin.",
                "dueDate": (datetime.now()).isoformat(),
                "assignedTo": ["student@example.com"],
                "createdBy": "instructor@example.com",
                "createdAt": datetime.now().isoformat()
            },
            {
                "_id": "assign-2",
                "courseId": "course-2",
                "title": "React Proje Ödevi",
                "description": "Küçük bir to-do uygulaması oluşturun.",
                "dueDate": (datetime.now()).isoformat(),
                "assignedTo": [],
                "createdBy": "admin@example.com",
                "createdAt": datetime.now().isoformat()
            }
        ]
        db.assignments.insert_many(sample_assignments)
        print(f"{len(sample_assignments)} örnek ödev oluşturuldu")
    
    # Örnek teslim/submit oluştur
    if db.submissions.count_documents({}) == 0:
        sample_submissions = [
            {
                "_id": "subm-1",
                "assignmentId": "assign-1",
                "studentEmail": "student@example.com",
                "content": "Merhaba, bu benim ödevimin kısa açıklamasıdır.",
                "submittedAt": datetime.now().isoformat(),
                "grade": None,
                "feedback": None
            }
        ]
        db.submissions.insert_many(sample_submissions)
        print(f"{len(sample_submissions)} örnek teslim oluşturuldu")
    
    print("Başlangıç verileri hazırlandı!")

if __name__ == "__main__":
    setup_initial_data()