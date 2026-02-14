"""
Randevu API endpoints
"""
from flask import Blueprint, jsonify, request
from services.appointment_service import AppointmentService
from schemas.appointment_schema import AppointmentSchema
from models.appointment import AppointmentModel

def create_appointment_routes(db, verify_token, check_admin, user_tokens):
    """
    Randevu rotalarını oluştur
    
    Args:
        db: MongoDB veritabanı nesnesi
        verify_token: Token doğrulama fonksiyonu
        check_admin: Admin kontrol fonksiyonu
        user_tokens: Kullanıcı token sözlüğü
    """
    
    appointment_bp = Blueprint('appointments', __name__, url_prefix='/api/appointments')
    service = AppointmentService(db)

    def auth_error():
        """Kullanıcı girişi istenen tutarlı hata yanıtı."""
        return jsonify({"error": "Lütfen giriş yapınız"}), 401
    
    # ============ TECHNOLOJİ ATÖLYESI - RANDEVU OLUŞTUR ============
    @appointment_bp.route('/tech-lab', methods=['POST', 'OPTIONS'])
    def create_tech_lab_appointment():
        if request.method == 'OPTIONS':
            return '', 200
        
        # Token doğrulaması
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        data = request.json or {}
        
        # Doğrulama
        validation = AppointmentSchema.validate_tech_lab_appointment(data)
        if not validation["valid"]:
            return jsonify({"error": "Doğrulama hatası", "details": validation["errors"]}), 400
        
        # Randevu oluştur
        data["created_by"] = user_email
        result = service.create_tech_lab_appointment(data)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": "Randevu başarıyla oluşturuldu", "appointment": result["appointment"]}), 201
    
    # ============ TECHNOLOJİ ATÖLYESI - RANDEVULARI LİSTE ============
    @appointment_bp.route('/tech-lab', methods=['GET'])
    def get_tech_lab_appointments():
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        is_admin = check_admin(user_email)
        
        # Admin tüm randevuları görebilir, diğerleri sadece kendi randevularını
        status = request.args.get("status")
        if is_admin:
            result = service.get_tech_lab_appointments(status=status)
        else:
            result = service.get_tech_lab_appointments(status=status, user_email=user_email)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"appointments": result["appointments"]}), 200
    
    # ============ TECHNOLOJİ ATÖLYESI - RANDEVU DETAY ============
    @appointment_bp.route('/tech-lab/<appointment_id>', methods=['GET'])
    def get_tech_lab_appointment(appointment_id):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        result = service.get_tech_lab_appointment_by_id(appointment_id)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 404
        
        return jsonify(result["appointment"]), 200
    
    # ============ TECHNOLOJİ ATÖLYESI - RANDEVU GÜNCELLE ============
    @appointment_bp.route('/tech-lab/<appointment_id>', methods=['PUT', 'OPTIONS'])
    def update_tech_lab_appointment(appointment_id):
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        data = request.json or {}
        
        result = service.update_tech_lab_appointment(appointment_id, data, user_email)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": result["message"]}), 200
    
    # ============ TECHNOLOJİ ATÖLYESI - RANDEVU İPTAL ============
    @appointment_bp.route('/tech-lab/<appointment_id>/cancel', methods=['PUT', 'OPTIONS'])
    def cancel_tech_lab_appointment(appointment_id):
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        result = service.cancel_tech_lab_appointment(appointment_id, user_email)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": result["message"]}), 200
    
    # ============ AKSARAY BINASI - RANDEVU OLUŞTUR ============
    @appointment_bp.route('/aksaray', methods=['POST', 'OPTIONS'])
    def create_aksaray_appointment():
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        data = request.json or {}
        
        # Doğrulama
        validation = AppointmentSchema.validate_aksaray_appointment(data)
        if not validation["valid"]:
            return jsonify({"error": "Doğrulama hatası", "details": validation["errors"]}), 400
        
        # Randevu oluştur
        data["created_by"] = user_email
        result = service.create_aksaray_appointment(data)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": "Randevu başarıyla oluşturuldu", "appointment": result["appointment"]}), 201
    
    # ============ AKSARAY BINASI - RANDEVULARI LİSTE ============
    @appointment_bp.route('/aksaray', methods=['GET'])
    def get_aksaray_appointments():
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        is_admin = check_admin(user_email)
        
        status = request.args.get("status")
        room_id = request.args.get("room_id")
        
        if is_admin:
            result = service.get_aksaray_appointments(status=status, room_id=room_id)
        else:
            result = service.get_aksaray_appointments(status=status, room_id=room_id, user_email=user_email)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"appointments": result["appointments"]}), 200
    
    # ============ AKSARAY BINASI - RANDEVU DETAY ============
    @appointment_bp.route('/aksaray/<appointment_id>', methods=['GET'])
    def get_aksaray_appointment(appointment_id):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        result = service.get_aksaray_appointment_by_id(appointment_id)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 404
        
        return jsonify(result["appointment"]), 200
    
    # ============ AKSARAY BINASI - RANDEVU GÜNCELLE ============
    @appointment_bp.route('/aksaray/<appointment_id>', methods=['PUT', 'OPTIONS'])
    def update_aksaray_appointment(appointment_id):
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        data = request.json or {}
        
        result = service.update_aksaray_appointment(appointment_id, data, user_email)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": result["message"]}), 200
    
    # ============ AKSARAY BINASI - RANDEVU İPTAL ============
    @appointment_bp.route('/aksaray/<appointment_id>/cancel', methods=['PUT', 'OPTIONS'])
    def cancel_aksaray_appointment(appointment_id):
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        result = service.cancel_aksaray_appointment(appointment_id, user_email)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": result["message"]}), 200
    
    # ============ ADMIN - RANDEVUYU ONAYLA ============
    @appointment_bp.route('/<appointment_id>/approve', methods=['PUT', 'OPTIONS'])
    def approve_appointment(appointment_id):
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        if not check_admin(user_email):
            return jsonify({"error": "Admin yetkisi gerekli"}), 403
        
        result = service.approve_appointment(appointment_id, user_email)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": result["message"]}), 200
    
    # ============ ADMIN - RANDEVUYU REDDET ============
    @appointment_bp.route('/<appointment_id>/reject', methods=['PUT', 'OPTIONS'])
    def reject_appointment(appointment_id):
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        if not check_admin(user_email):
            return jsonify({"error": "Admin yetkisi gerekli"}), 403
        
        data = request.json or {}
        reason = data.get("reason", "")
        
        result = service.reject_appointment(appointment_id, user_email, reason)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"message": result["message"]}), 200
    
    # ============ ADMIN - TÜM RANDEVULAR ============
    @appointment_bp.route('/admin/all', methods=['GET'])
    def get_all_appointments():
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        user_email = user_tokens.get(token)
        if not check_admin(user_email):
            return jsonify({"error": "Admin yetkisi gerekli"}), 403
        
        appointment_type = request.args.get("type")
        status = request.args.get("status")
        
        result = service.get_all_appointments(appointment_type=appointment_type, status=status)
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"appointments": result["appointments"]}), 200
    
    # ============ TAKVIM VERİSİ ============
    @appointment_bp.route('/calendar', methods=['GET'])
    def get_calendar_data():
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not verify_token(token):
            return auth_error()
        
        appointment_type = request.args.get("type")
        
        result = service.get_calendar_data(appointment_type=appointment_type, status="approved")
        
        if not result["success"]:
            return jsonify({"error": result["error"]}), 400
        
        return jsonify({"events": result["events"]}), 200
    
    # ============ SABITLER - ODALAR, BİRİMLER vb. ============
    @appointment_bp.route('/data/rooms', methods=['GET'])
    def get_rooms():
        """Aksaray Binası odalarını getir"""
        return jsonify({"rooms": AppointmentModel.AKSARAY_ROOMS}), 200
    
    @appointment_bp.route('/data/units', methods=['GET'])
    def get_units():
        """Birim seçeneklerini getir"""
        return jsonify({"units": AppointmentModel.UNITS}), 200
    
    @appointment_bp.route('/data/event-types', methods=['GET'])
    def get_event_types():
        """Etkinlik türlerini getir"""
        return jsonify({"event_types": AppointmentModel.EVENT_TYPES}), 200
    
    return appointment_bp
