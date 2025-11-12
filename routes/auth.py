from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Owner, UserRole
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['username', 'email', 'phone', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # 检查用户是否已存在
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        if User.query.filter_by(phone=data['phone']).first():
            return jsonify({'error': 'Phone number already exists'}), 400
        
        # 创建用户
        user = User(
            username=data['username'],
            email=data['email'],
            phone=data['phone'],
            role=UserRole(data.get('role', 'owner'))
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.flush()  # 获取用户ID
        
        # 如果是业主，创建业主信息
        if user.role == UserRole.OWNER:
            owner_data = data.get('owner_info', {})
            if owner_data.get('real_name') and owner_data.get('id_card'):
                owner = Owner(
                    user_id=user.id,
                    real_name=owner_data['real_name'],
                    id_card=owner_data['id_card'],
                    emergency_contact=owner_data.get('emergency_contact'),
                    emergency_phone=owner_data.get('emergency_phone')
                )
                db.session.add(owner)
        
        db.session.commit()
        
        # 创建访问令牌
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    """获取用户列表（管理员功能）- 返回可用于关联的用户"""
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)
        
        if not current_user:
            return jsonify({'error': '用户未找到'}), 404
        
        # 获取所有用户，但只返回基本信息
        users = User.query.all()
        
        # 返回可用于下拉框的用户数据
        user_list = []
        for user in users:
            # 检查用户是否已经有业主信息
            has_owner = hasattr(user, 'owner_info') and user.owner_info is not None
            user_list.append({
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'phone': user.phone,
                'has_owner': has_owner  # 标记是否已有业主信息
            })
        
        print(f"[DEBUG] 返回用户列表: {len(user_list)} 个用户")
        return jsonify(user_list), 200
        
    except Exception as e:
        print(f"[ERROR] 获取用户列表失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        # 查找用户
        user = User.query.filter_by(username=username).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        if not user.is_active:
            return jsonify({'error': 'Account is deactivated'}), 401
        
        # 创建访问令牌
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """获取用户信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user_data = user.to_dict()
        
        # 如果是业主，获取业主详细信息
        if user.role == UserRole.OWNER and user.owner_info:
            user_data['owner_info'] = user.owner_info.to_dict()
        
        return jsonify(user_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """更新用户信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # 更新基本信息
        if 'email' in data:
            # 检查邮箱是否已被使用
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'error': 'Email already exists'}), 400
            user.email = data['email']
        
        if 'phone' in data:
            # 检查手机号是否已被使用
            existing_user = User.query.filter_by(phone=data['phone']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'error': 'Phone number already exists'}), 400
            user.phone = data['phone']
        
        # 更新业主信息
        if user.role == UserRole.OWNER and user.owner_info:
            owner_info = data.get('owner_info', {})
            if 'real_name' in owner_info:
                user.owner_info.real_name = owner_info['real_name']
            if 'emergency_contact' in owner_info:
                user.owner_info.emergency_contact = owner_info['emergency_contact']
            if 'emergency_phone' in owner_info:
                user.owner_info.emergency_phone = owner_info['emergency_phone']
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """修改密码"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        
        if not old_password or not new_password:
            return jsonify({'error': 'Old password and new password are required'}), 400
        
        if not user.check_password(old_password):
            return jsonify({'error': 'Old password is incorrect'}), 400
        
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500