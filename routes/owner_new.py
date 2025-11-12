from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Owner, User, UserRole, Property
from functools import wraps
from datetime import datetime, date

owner_bp = Blueprint('owner', __name__)

def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        if user.role not in (UserRole.ADMIN, UserRole.PROPERTY_STAFF):
            return jsonify({'error': '需要管理员权限'}), 403
        return fn(*args, **kwargs)
    return wrapper

@owner_bp.route('', methods=['GET'])
@jwt_required()
def list_owners():
    """返回所有业主列表（管理员）或当前用户自己的资料"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if user.role in (UserRole.ADMIN, UserRole.PROPERTY_STAFF):
        owners = Owner.query.all()
    else:
        owners = Owner.query.filter_by(user_id=current_user_id).all()
    return jsonify([o.to_dict() for o in owners])

@owner_bp.route('', methods=['POST'])
@admin_required
def create_owner():
    data = request.get_json()
    print(f"[DEBUG] 收到创建业主请求，数据: {data}")
    
    # 新的逻辑：支持自动创建用户
    if 'auto_create_user' in data and data['auto_create_user']:
        # 自动创建用户模式
        required = ['real_name', 'id_card', 'phone', 'email', 'unit', 'area']
        for field in required:
            if field not in data:
                print(f"[DEBUG] 缺少字段: {field}")
                return jsonify({'error': f'缺少字段 {field}'}), 400
        
        try:
            # 1. 创建用户
            username = data.get('username') or f"owner_{data['phone'][-4:]}"
            password = data.get('password') or data['phone'][-6:]  # 默认密码为手机号后6位
            
            # 检查用户名是否已存在
            if User.query.filter_by(username=username).first():
                username = f"owner_{data['phone']}"
            
            user = User(
                username=username,
                email=data['email'],
                phone=data['phone'],
                role=UserRole.OWNER
            )
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            print(f"[DEBUG] 用户创建成功，ID: {user.id}")
            
            user_id = user.id
            
        except Exception as e:
            db.session.rollback()
            print(f"[ERROR] 创建用户失败: {str(e)}")
            return jsonify({'error': f'创建用户失败: {str(e)}'}), 500
    else:
        # 原有逻辑：使用已有用户
        required = ['real_name', 'id_card', 'user_id', 'phone', 'email', 'unit', 'area']
        for field in required:
            if field not in data:
                print(f"[DEBUG] 缺少字段: {field}")
                return jsonify({'error': f'缺少字段 {field}'}), 400
        user_id = data['user_id']
    
    if Owner.query.filter_by(id_card=data['id_card']).first():
        print(f"[DEBUG] 身份证号已存在: {data['id_card']}")
        return jsonify({'error': '该身份证号已存在'}), 400
    
    try:
        # 2. 创建业主记录
        print(f"[DEBUG] 创建Owner记录，user_id: {user_id}")
        owner = Owner(
            user_id=user_id,
            real_name=data['real_name'],
            id_card=data['id_card'],
            emergency_contact=data.get('emergency_contact'),
            emergency_phone=data.get('emergency_phone'),
            status='pending'
        )
        db.session.add(owner)
        db.session.flush()  # 获取owner.id
        print(f"[DEBUG] Owner创建成功，ID: {owner.id}")
        
        # 3. 更新用户信息（电话、邮箱）
        if not data.get('auto_create_user'):
            user = User.query.get(user_id)
            if user:
                print(f"[DEBUG] 找到用户，更新电话: {data['phone']}, 邮箱: {data['email']}")
                user.phone = data['phone']
                user.email = data['email']
            else:
                print(f"[DEBUG] 未找到用户ID: {user_id}")
        
        # 4. 创建房产信息
        # 解析单元房号格式：A栋-1单元-101
        unit_parts = data['unit'].split('-')
        if len(unit_parts) >= 3:
            building = unit_parts[0]
            unit = unit_parts[1]
            room_number = unit_parts[2]
        else:
            building = 'A栋'
            unit = '1单元'
            room_number = data['unit']
            
        property_number = f"{building}-{unit}-{room_number}"
        print(f"[DEBUG] 创建房产信息: {property_number}, 面积: {data['area']}")
        
        property_obj = Property(
            owner_id=owner.id,
            property_number=property_number,
            building=building,
            unit=unit,
            floor='1层',  # 默认楼层
            room_number=room_number,
            area=float(data['area']),
            property_type='住宅',  # 默认类型
            purchase_date=datetime.strptime(data.get('move_in_date'), '%Y-%m-%d').date() if data.get('move_in_date') else None,
            is_occupied=True
        )
        db.session.add(property_obj)
        print(f"[DEBUG] 房产信息创建成功")
        
        db.session.commit()
        print(f"[DEBUG] 事务提交成功")
        
        result = owner.to_dict()
        if data.get('auto_create_user'):
            result['username'] = username
            result['password'] = password
        print(f"[DEBUG] 返回数据: {result}")
        return jsonify(result), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] 创建业主失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'创建业主失败: {str(e)}'}), 500

@owner_bp.route('/<int:owner_id>', methods=['PUT'])
@jwt_required()
def update_owner(owner_id):
    """业主自己或管理员可更新"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    owner = Owner.query.get_or_404(owner_id)
    # 非管理员只能改自己的资料，且审核通过后只能改部分字段
    if user.role not in (UserRole.ADMIN, UserRole.PROPERTY_STAFF):
        if owner.user_id != current_user_id:
            return jsonify({'error': '只能编辑自己的资料'}), 403
        if owner.status == 'approved':
            return jsonify({'error': '审核通过后不可自行修改，请联系物业'}), 403
    
    try:
        data = request.get_json()
        
        # 1. 更新Owner基本信息
        owner.real_name = data.get('real_name', owner.real_name)
        owner.id_card = data.get('id_card', owner.id_card)
        owner.emergency_contact = data.get('emergency_contact', owner.emergency_contact)
        owner.emergency_phone = data.get('emergency_phone', owner.emergency_phone)
        
        # 2. 更新用户信息（电话、邮箱）
        if owner.user:
            if 'phone' in data:
                owner.user.phone = data['phone']
            if 'email' in data:
                owner.user.email = data['email']
        
        # 3. 更新房产信息
        if 'unit' in data or 'area' in data or 'move_in_date' in data:
            first_property = owner.properties.first()
            if first_property:
                if 'unit' in data:
                    # 解析单元房号格式：A栋-1单元-101
                    unit_parts = data['unit'].split('-')
                    if len(unit_parts) >= 3:
                        first_property.building = unit_parts[0]
                        first_property.unit = unit_parts[1]
                        first_property.room_number = unit_parts[2]
                        first_property.property_number = data['unit']
                if 'area' in data:
                    first_property.area = float(data['area'])
                if 'move_in_date' in data:
                    first_property.purchase_date = data['move_in_date'] or None
        
        # 业主自己提交后重置状态
        if user.role == UserRole.OWNER:
            owner.status = 'pending'
            
        db.session.commit()
        return jsonify(owner.to_dict())
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新业主失败: {str(e)}'}), 500

@owner_bp.route('/<int:owner_id>', methods=['DELETE'])
@admin_required
def delete_owner(owner_id):
    owner = Owner.query.get_or_404(owner_id)
    db.session.delete(owner)
    db.session.commit()
    return jsonify({'message': '已删除'})

@owner_bp.route('/<int:owner_id>/verify', methods=['POST'])
@admin_required
def verify_owner(owner_id):
    """审核业主资料"""
    owner = Owner.query.get_or_404(owner_id)
    data = request.get_json()
    action = data.get('action')  # approve / reject
    note = data.get('note', '')
    if action not in ('approve', 'reject'):
        return jsonify({'error': 'action 必须为 approve 或 reject'}), 400
    owner.status = 'approved' if action == 'approve' else 'rejected'
    owner.review_note = note
    owner.reviewed_by_id = get_jwt_identity()
    owner.reviewed_at = datetime.utcnow()
    db.session.commit()
    return jsonify(owner.to_dict())

@owner_bp.route('/pending', methods=['GET'])
@admin_required
def pending_owners():
    """待审核业主列表"""
    owners = Owner.query.filter_by(status='pending').all()
    data = []
    for o in owners:
        d = o.to_dict()
        d['user_name'] = o.user.username if o.user else ''
        data.append(d)
    return jsonify(data)