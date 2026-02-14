"""
Envanter API route'ları
"""
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from datetime import datetime

def create_inventory_routes(db, verify_token_func, user_tokens, check_admin_func, check_workshop_manager_func, upload_folder):
    """Envanter route'larını oluştur"""
    
    from services.inventory_service import InventoryService
    
    inventory_bp = Blueprint('inventory', __name__)
    inventory_service = InventoryService(db)
    
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    
    def get_user_email_from_token(token):
        """Token'dan kullanıcı email'ini al"""
        return user_tokens.get(token)
    
    def verify_workshop_access(user_email):
        """Kullanıcının atölye yöneticisi veya admin olduğunu kontrol et"""
        return check_admin_func(user_email) or check_workshop_manager_func(user_email)
    
    # ============ Envanter Öğeleri ============
    
    @inventory_bp.route('/items', methods=['GET', 'OPTIONS'])
    def get_items():
        """Tüm envanter öğelerini getir"""
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        filters = {
            'workshop': request.args.get('workshop'),
            'category': request.args.get('category'),
            'status': request.args.get('status'),
            'search': request.args.get('search')
        }
        
        items = inventory_service.get_all_items(filters)
        return jsonify({'items': items}), 200
    
    @inventory_bp.route('/items/<item_id>', methods=['GET', 'OPTIONS'])
    def get_item(item_id):
        """Belirli bir envanter öğesini getir"""
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        item = inventory_service.get_item_by_id(item_id)
        if not item:
            return jsonify({'error': 'Öğe bulunamadı'}), 404
        
        return jsonify(item), 200
    
    @inventory_bp.route('/items', methods=['POST'])
    def create_item():
        """Yeni envanter öğesi oluştur"""
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        data = request.json
        item, error = inventory_service.create_item(data, user_email)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify(item), 201
    
    @inventory_bp.route('/items/<item_id>', methods=['PUT'])
    def update_item(item_id):
        """Envanter öğesini güncelle"""
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        data = request.json
        item, error = inventory_service.update_item(item_id, data, user_email)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify(item), 200
    
    @inventory_bp.route('/items/<item_id>', methods=['DELETE'])
    def delete_item(item_id):
        """Envanter öğesini sil"""
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not check_admin_func(user_email):
            return jsonify({'error': 'Sadece adminler silebilir'}), 403
        
        success, error = inventory_service.delete_item(item_id)
        
        if not success:
            return jsonify({'error': error}), 400
        
        return jsonify({'message': 'Öğe silindi'}), 200
    
    # ============ Ödünç İşlemleri ============
    
    @inventory_bp.route('/borrows', methods=['GET', 'OPTIONS'])
    def get_borrows():
        """Tüm ödünç kayıtlarını getir"""
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        filters = {
            'status': request.args.get('status'),
            'itemId': request.args.get('itemId'),
            'borrowerEmail': request.args.get('borrowerEmail')
        }
        
        borrows = inventory_service.get_all_borrows(filters)
        return jsonify({'borrows': borrows}), 200
    
    @inventory_bp.route('/borrows', methods=['POST'])
    def create_borrow():
        """Yeni ödünç kaydı oluştur"""
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        data = request.json
        borrow, error = inventory_service.create_borrow(data, user_email)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify(borrow), 201
    
    @inventory_bp.route('/borrows/<borrow_id>/return', methods=['PUT'])
    def return_borrow(borrow_id):
        """Ödünç alınan öğeyi iade et"""
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        data = request.json
        borrow, error = inventory_service.return_item(borrow_id, data, user_email)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify(borrow), 200
    
    # ============ Aylık Kontroller ============
    
    @inventory_bp.route('/monthly-checks', methods=['GET', 'OPTIONS'])
    def get_monthly_checks():
        """Aylık kontrol kayıtlarını getir"""
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        workshop = request.args.get('workshop')
        limit = int(request.args.get('limit', 10))
        
        checks = inventory_service.get_monthly_checks(workshop, limit)
        return jsonify({'checks': checks}), 200
    
    @inventory_bp.route('/monthly-checks', methods=['POST'])
    def create_monthly_check():
        """Aylık kontrol kaydı oluştur"""
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        data = request.json
        check, error = inventory_service.create_monthly_check(data, user_email)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify(check), 201
    
    # ============ İstatistikler ============
    
    @inventory_bp.route('/statistics', methods=['GET', 'OPTIONS'])
    def get_statistics():
        """Envanter istatistiklerini getir"""
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        workshop = request.args.get('workshop')
        stats = inventory_service.get_statistics(workshop)
        
        return jsonify(stats), 200
    
    # ============ Fotoğraf Yükleme ============
    
    @inventory_bp.route('/upload-photo', methods=['POST', 'OPTIONS'])
    def upload_photo():
        """Fotoğraf yükle"""
        if request.method == 'OPTIONS':
            return '', 200
        
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not verify_token_func(token):
            return jsonify({'error': 'Geçersiz token'}), 401
        
        user_email = get_user_email_from_token(token)
        if not verify_workshop_access(user_email):
            return jsonify({'error': 'Yetkisiz erişim'}), 403
        
        if 'photo' not in request.files:
            return jsonify({'error': 'Fotoğraf bulunamadı'}), 400
        
        file = request.files['photo']
        
        if file.filename == '':
            return jsonify({'error': 'Dosya seçilmedi'}), 400
        
        if file and allowed_file(file.filename):
            # Güvenli dosya adı oluştur
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            original_filename = secure_filename(file.filename)
            filename = f"inventory_{timestamp}_{original_filename}"
            
            # Envanter fotoğrafları için klasör oluştur
            inventory_upload_folder = os.path.join(upload_folder, 'inventory')
            os.makedirs(inventory_upload_folder, exist_ok=True)
            
            filepath = os.path.join(inventory_upload_folder, filename)
            file.save(filepath)
            
            # URL döndür (frontend farklı origin'de çalışırken mutlak URL gerekli)
            photo_url = request.url_root.rstrip('/') + f"/uploads/inventory/{filename}"
            
            return jsonify({
                'message': 'Fotoğraf yüklendi',
                'url': photo_url,
                'filename': filename
            }), 200
        
        return jsonify({'error': 'Geçersiz dosya tipi'}), 400
    
    return inventory_bp
