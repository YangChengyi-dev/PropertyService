from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Repair, RepairImage, RepairWorkflow, User, Property, RepairStatus, UserRole
from datetime import datetime
import uuid

repair_bp = Blueprint('repair', __name__)

@repair_bp.route('/repairs', methods=['GET'])
@jwt_required()
def get_repairs():
    """获取报修列表"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取查询参数
        status = request.args.get('status')
        repair_type = request.args.get('type')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询
        query = Repair.query
        
        # 如果是业主，只查看自己的报修
        if user.role == UserRole.OWNER:
            query = query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=RepairStatus(status))
        
        if repair_type:
            query = query.filter_by(repair_type=repair_type)
        
        # 分页
        repairs = query.order_by(Repair.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'repairs': [repair.to_dict() for repair in repairs.items],
            'total': repairs.total,
            'pages': repairs.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@repair_bp.route('/repairs', methods=['POST'])
@jwt_required()
def create_repair():
    """创建报修申请"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER:
            return jsonify({'error': 'Only owners can create repairs'}), 403
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['title', 'description', 'repair_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # 验证房产ID
        property_id = data.get('property_id')
        if property_id:
            property_obj = Property.query.get(property_id)
            if not property_obj or property_obj.owner.user_id != user_id:
                return jsonify({'error': 'Invalid property'}), 400
        
        # 创建报修单
        repair = Repair(
            user_id=user_id,
            property_id=property_id,
            repair_number=f"RX{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:8]}",
            title=data['title'],
            description=data['description'],
            repair_type=data['repair_type'],
            priority=int(data.get('priority', 1)),
            appointment_time=datetime.strptime(data['appointment_time'], '%Y-%m-%d %H:%M') if data.get('appointment_time') else None
        )
        
        db.session.add(repair)
        db.session.flush()  # 获取报修ID
        
        # 创建工作流步骤
        workflow_steps = [
            {'step_name': '报修提交', 'step_order': 1, 'status': 'completed'},
            {'step_name': '工单分配', 'step_order': 2, 'status': 'pending'},
            {'step_name': '现场处理', 'step_order': 3, 'status': 'pending'},
            {'step_name': '完成确认', 'step_order': 4, 'status': 'pending'}
        ]
        
        for step_data in workflow_steps:
            workflow_step = RepairWorkflow(
                repair_id=repair.id,
                step_name=step_data['step_name'],
                step_order=step_data['step_order'],
                status=step_data['status'],
                started_at=datetime.utcnow() if step_data['status'] == 'completed' else None,
                completed_at=datetime.utcnow() if step_data['status'] == 'completed' else None
            )
            db.session.add(workflow_step)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Repair created successfully',
            'repair': repair.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500