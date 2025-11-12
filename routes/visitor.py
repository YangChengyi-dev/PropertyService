from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Visitor, User, UserRole
from datetime import datetime
import qrcode
import uuid
import json
from io import BytesIO
import base64

visitor_bp = Blueprint('visitor', __name__)

def generate_access_code():
    """生成访问码"""
    return str(uuid.uuid4())[:8].upper()

def generate_qr_code(data):
    """生成二维码"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 转换为base64字符串
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return f"data:image/png;base64,{img_str}"

def calculate_location_permission(visitor_location, property_location):
    """
    基于位置的权限控制算法
    计算访客可以访问的区域
    """
    # 这里使用简化的距离计算，实际项目中可以使用更精确的地理计算库
    
    # 默认权限设置
    permission = {
        "building_access": True,
        "floor_access": [],
        "room_access": [],
        "time_restriction": {
            "start_time": "00:00",
            "end_time": "23:59"
        },
        "areas": ["lobby", "elevator", "corridor"]
    }
    
    # 根据访客位置和房产位置调整权限
    if visitor_location and property_location:
        # 如果访客在同一栋楼，允许访问对应楼层
        if visitor_location.get("building") == property_location.get("building"):
            permission["floor_access"] = [property_location.get("floor")]
            permission["areas"].extend(["floor_corridor", "unit_entrance"])
        
        # 如果有具体房间信息，允许访问房间
        if property_location.get("room_number"):
            permission["room_access"] = [property_location.get("room_number")]
            permission["areas"].append("room")
    
    return permission

@visitor_bp.route('/visitors', methods=['GET'])
@jwt_required()
def get_visitors():
    """获取访客列表"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取查询参数
        status = request.args.get('status')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询
        query = Visitor.query
        
        # 如果是业主，只查看自己登记的访客
        if user.role == UserRole.OWNER:
            query = query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        # 分页
        visitors = query.order_by(Visitor.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'visitors': [visitor.to_dict() for visitor in visitors.items],
            'total': visitors.total,
            'pages': visitors.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/visitors', methods=['POST'])
@jwt_required()
def create_visitor():
    """登记访客信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER:
            return jsonify({'error': 'Only owners can register visitors'}), 403
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['visitor_name', 'visitor_phone', 'visit_purpose', 'visit_time']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # 生成访问码和二维码
        access_code = generate_access_code()
        
        # 构建访客数据
        visitor_data = {
            "visitor_name": data['visitor_name'],
            "visitor_phone": data['visitor_phone'],
            "visit_purpose": data['visit_purpose'],
            "visit_time": data['visit_time']
        }
        
        qr_data = json.dumps(visitor_data, ensure_ascii=False)
        qr_code = generate_qr_code(qr_data)
        
        # 计算位置权限
        visitor_location = data.get('visitor_location', {})
        property_location = data.get('property_location', {})
        location_permission = calculate_location_permission(visitor_location, property_location)
        
        # 创建访客记录
        visitor = Visitor(
            user_id=user_id,
            visitor_name=data['visitor_name'],
            visitor_phone=data['visitor_phone'],
            id_card=data.get('id_card'),
            visit_purpose=data['visit_purpose'],
            visit_time=datetime.strptime(data['visit_time'], '%Y-%m-%d %H:%M:%S'),
            expected_leave_time=datetime.strptime(data['expected_leave_time'], '%Y-%m-%d %H:%M:%S') if data.get('expected_leave_time') else None,
            qr_code=qr_code,
            access_code=access_code,
            location_permission=json.dumps(location_permission, ensure_ascii=False)
        )
        
        db.session.add(visitor)
        db.session.commit()
        
        return jsonify({
            'message': 'Visitor registered successfully',
            'visitor': visitor.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/visitors/<int:visitor_id>', methods=['GET'])
@jwt_required()
def get_visitor_detail(visitor_id):
    """获取访客详情"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        visitor = Visitor.query.get(visitor_id)
        if not visitor:
            return jsonify({'error': 'Visitor not found'}), 404
        
        # 权限检查
        if user.role == UserRole.OWNER and visitor.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        visitor_data = visitor.to_dict()
        
        # 解析位置权限
        if visitor.location_permission:
            visitor_data['location_permission'] = json.loads(visitor.location_permission)
        
        return jsonify(visitor_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/visitors/<int:visitor_id>/verify', methods=['POST'])
@jwt_required()
def verify_visitor(visitor_id):
    """验证访客通行证"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        visitor = Visitor.query.get(visitor_id)
        if not visitor:
            return jsonify({'error': 'Visitor not found'}), 404
        
        data = request.get_json()
        access_code = data.get('access_code')
        current_location = data.get('current_location', {})
        
        if not access_code:
            return jsonify({'error': 'Access code is required'}), 400
        
        # 验证访问码
        if visitor.access_code != access_code:
            return jsonify({'error': 'Invalid access code'}), 400
        
        # 检查访客状态
        if visitor.status != 'active':
            return jsonify({'error': 'Visitor pass is not active'}), 400
        
        # 检查访问时间
        current_time = datetime.utcnow()
        if current_time < visitor.visit_time:
            return jsonify({'error': 'Visitor pass is not yet valid'}), 400
        
        if visitor.expected_leave_time and current_time > visitor.expected_leave_time:
            return jsonify({'error': 'Visitor pass has expired'}), 400
        
        # 验证位置权限
        if visitor.location_permission:
            location_permission = json.loads(visitor.location_permission)
            
            # 检查建筑访问权限
            if not location_permission.get('building_access', False):
                return jsonify({'error': 'No building access permission'}), 403
            
            # 检查楼层访问权限
            if current_location.get('floor'):
                allowed_floors = location_permission.get('floor_access', [])
                if allowed_floors and current_location['floor'] not in allowed_floors:
                    return jsonify({'error': 'No access permission for this floor'}), 403
            
            # 检查房间访问权限
            if current_location.get('room'):
                allowed_rooms = location_permission.get('room_access', [])
                if allowed_rooms and current_location['room'] not in allowed_rooms:
                    return jsonify({'error': 'No access permission for this room'}), 403
        
        return jsonify({
            'message': 'Visitor verified successfully',
            'visitor': visitor.to_dict(),
            'access_granted': True
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/visitors/<int:visitor_id>', methods=['PUT'])
@jwt_required()
def update_visitor(visitor_id):
    """更新访客信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER:
            return jsonify({'error': 'Only owners can update visitors'}), 403
        
        visitor = Visitor.query.get(visitor_id)
        if not visitor or visitor.user_id != user_id:
            return jsonify({'error': 'Visitor not found or unauthorized'}), 404
        
        data = request.get_json()
        
        # 更新字段
        if 'visitor_name' in data:
            visitor.visitor_name = data['visitor_name']
        if 'visitor_phone' in data:
            visitor.visitor_phone = data['visitor_phone']
        if 'id_card' in data:
            visitor.id_card = data['id_card']
        if 'visit_purpose' in data:
            visitor.visit_purpose = data['visit_purpose']
        if 'visit_time' in data:
            visitor.visit_time = datetime.strptime(data['visit_time'], '%Y-%m-%d %H:%M:%S')
        if 'expected_leave_time' in data:
            visitor.expected_leave_time = datetime.strptime(data['expected_leave_time'], '%Y-%m-%d %H:%M:%S')
        if 'status' in data:
            visitor.status = data['status']
        
        # 如果更新了位置信息，重新计算权限
        if 'visitor_location' in data or 'property_location' in data:
            visitor_location = data.get('visitor_location', {})
            property_location = data.get('property_location', {})
            location_permission = calculate_location_permission(visitor_location, property_location)
            visitor.location_permission = json.dumps(location_permission, ensure_ascii=False)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Visitor updated successfully',
            'visitor': visitor.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/visitors/statistics', methods=['GET'])
@jwt_required()
def get_visitor_statistics():
    """获取访客统计信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 基础统计
        if user.role == UserRole.OWNER:
            total_visitors = Visitor.query.filter_by(user_id=user_id).count()
            pending_visitors = Visitor.query.filter_by(user_id=user_id, status='pending').count()
            approved_visitors = Visitor.query.filter_by(user_id=user_id, status='approved').count()
            rejected_visitors = Visitor.query.filter_by(user_id=user_id, status='rejected').count()
            active_visitors = Visitor.query.filter_by(user_id=user_id, status='active').count()
            expired_visitors = Visitor.query.filter_by(user_id=user_id, status='expired').count()
        else:
            total_visitors = Visitor.query.count()
            pending_visitors = Visitor.query.filter_by(status='pending').count()
            approved_visitors = Visitor.query.filter_by(status='approved').count()
            rejected_visitors = Visitor.query.filter_by(status='rejected').count()
            active_visitors = Visitor.query.filter_by(status='active').count()
            expired_visitors = Visitor.query.filter_by(status='expired').count()
        
        # 按访问目的统计
        visit_purposes = db.session.query(
            Visitor.visit_purpose,
            db.func.count(Visitor.id).label('count')
        ).group_by(Visitor.visit_purpose).all()
        
        # 按状态统计
        status_stats = db.session.query(
            Visitor.status,
            db.func.count(Visitor.id).label('count')
        ).group_by(Visitor.status).all()
        
        return jsonify({
            'total_visitors': total_visitors,
            'pending_visitors': pending_visitors,
            'approved_visitors': approved_visitors,
            'rejected_visitors': rejected_visitors,
            'active_visitors': active_visitors,
            'expired_visitors': expired_visitors,
            'visit_purposes': [{'purpose': vp[0], 'count': vp[1]} for vp in visit_purposes],
            'status_stats': [{'status': ss[0], 'count': ss[1]} for ss in status_stats]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/visitors/<int:visitor_id>/approve', methods=['POST'])
@jwt_required()
def approve_visitor(visitor_id):
    """管理员审批访客申请"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.ADMIN, UserRole.PROPERTY_STAFF]:
            return jsonify({'error': 'Only admin or property staff can approve visitors'}), 403
        
        visitor = Visitor.query.get(visitor_id)
        if not visitor:
            return jsonify({'error': 'Visitor not found'}), 404
        
        data = request.get_json()
        action = data.get('action')  # 'approve' or 'reject'
        review_note = data.get('review_note', '')
        
        if action not in ['approve', 'reject']:
            return jsonify({'error': 'Invalid action'}), 400
        
        # 更新访客状态
        if action == 'approve':
            visitor.status = 'approved'
            # 生成新的二维码，包含审批信息
            visitor_data = {
                'visitor_name': visitor.visitor_name,
                'visitor_phone': visitor.visitor_phone,
                'visit_purpose': visitor.visit_purpose,
                'visit_time': visitor.visit_time.isoformat(),
                'access_code': visitor.access_code,
                'status': 'approved',
                'approved_by': user.username,
                'approved_at': datetime.utcnow().isoformat()
            }
            qr_data = json.dumps(visitor_data, ensure_ascii=False)
            visitor.qr_code = generate_qr_code(qr_data)
        else:
            visitor.status = 'rejected'
        
        visitor.review_note = review_note
        visitor.reviewed_by_id = user_id
        visitor.reviewed_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': f'Visitor {action}d successfully',
            'visitor': visitor.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/visitors/pending', methods=['GET'])
@jwt_required()
def get_pending_visitors():
    """获取待审批的访客申请"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.ADMIN, UserRole.PROPERTY_STAFF]:
            return jsonify({'error': 'Only admin or property staff can view pending visitors'}), 403
        
        # 获取所有待审批的访客申请
        pending_visitors = Visitor.query.filter_by(status='pending').order_by(Visitor.created_at.desc()).all()
        
        visitors_data = []
        for visitor in pending_visitors:
            visitor_dict = visitor.to_dict()
            # 添加业主信息
            if visitor.user:
                visitor_dict['owner_info'] = {
                    'username': visitor.user.username,
                    'phone': visitor.user.phone,
                    'email': visitor.user.email
                }
            visitors_data.append(visitor_dict)
        
        return jsonify({
            'visitors': visitors_data,
            'total': len(visitors_data)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500