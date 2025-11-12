from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Complaint, ComplaintStatus, User, UserRole
from datetime import datetime
import uuid

complaint_bp = Blueprint('complaint', __name__)

@complaint_bp.route('/complaints', methods=['GET'])
@jwt_required()
def get_complaints():
    """获取投诉建议列表"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取查询参数
        status = request.args.get('status')
        complaint_type = request.args.get('type')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询
        query = Complaint.query
        
        # 如果是业主，只查看自己的投诉
        if user.role == UserRole.OWNER:
            query = query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=ComplaintStatus(status))
        
        if complaint_type:
            query = query.filter_by(complaint_type=complaint_type)
        
        # 分页
        complaints = query.order_by(Complaint.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'complaints': [complaint.to_dict() for complaint in complaints.items],
            'total': complaints.total,
            'pages': complaints.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@complaint_bp.route('/complaints', methods=['POST'])
@jwt_required()
def create_complaint():
    """创建投诉建议"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER:
            return jsonify({'error': 'Only owners can create complaints'}), 403
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['title', 'content', 'complaint_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # 创建投诉
        complaint = Complaint(
            user_id=user_id,
            complaint_number=f"CP{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:8]}",
            title=data['title'],
            content=data['content'],
            complaint_type=data['complaint_type']
        )
        
        db.session.add(complaint)
        db.session.commit()
        
        return jsonify({
            'message': 'Complaint created successfully',
            'complaint': complaint.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@complaint_bp.route('/complaints/<int:complaint_id>', methods=['GET'])
@jwt_required()
def get_complaint_detail(complaint_id):
    """获取投诉详情"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        # 权限检查
        if user.role == UserRole.OWNER and complaint.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify(complaint.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@complaint_bp.route('/complaints/<int:complaint_id>', methods=['PUT'])
@jwt_required()
def update_complaint(complaint_id):
    """更新投诉建议"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        data = request.get_json()
        
        # 物业人员可以更新处理状态和回复
        if user.role in [UserRole.PROPERTY_STAFF, UserRole.ADMIN]:
            if 'status' in data:
                complaint.status = ComplaintStatus(data['status'])
            
            if 'response' in data:
                complaint.response = data['response']
                complaint.responded_at = datetime.utcnow()
        
        # 业主只能更新满意度评价
        elif user.role == UserRole.OWNER:
            if complaint.user_id != user_id:
                return jsonify({'error': 'Access denied'}), 403
            
            if 'satisfaction_rating' in data:
                rating = data['satisfaction_rating']
                if not (1 <= rating <= 5):
                    return jsonify({'error': 'Satisfaction rating must be between 1 and 5'}), 400
                complaint.satisfaction_rating = rating
        
        db.session.commit()
        
        return jsonify({
            'message': 'Complaint updated successfully',
            'complaint': complaint.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@complaint_bp.route('/complaints/statistics', methods=['GET'])
@jwt_required()
def get_complaint_statistics():
    """获取投诉统计信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 基础统计
        total_complaints = Complaint.query.count()
        pending_complaints = Complaint.query.filter_by(status=ComplaintStatus.SUBMITTED).count()
        processing_complaints = Complaint.query.filter_by(status=ComplaintStatus.PROCESSING).count()
        resolved_complaints = Complaint.query.filter_by(status=ComplaintStatus.RESOLVED).count()
        
        # 按类型统计
        complaint_types = db.session.query(
            Complaint.complaint_type,
            db.func.count(Complaint.id).label('count')
        ).group_by(Complaint.complaint_type).all()
        
        # 计算平均满意度
        avg_satisfaction = db.session.query(
            db.func.avg(Complaint.satisfaction_rating)
        ).filter(Complaint.satisfaction_rating.isnot(None)).scalar() or 0
        
        # 如果是业主，只统计自己的数据
        if user.role == UserRole.OWNER:
            total_complaints = Complaint.query.filter_by(user_id=user_id).count()
            pending_complaints = Complaint.query.filter_by(user_id=user_id, status=ComplaintStatus.SUBMITTED).count()
            processing_complaints = Complaint.query.filter_by(user_id=user_id, status=ComplaintStatus.PROCESSING).count()
            resolved_complaints = Complaint.query.filter_by(user_id=user_id, status=ComplaintStatus.RESOLVED).count()
            avg_satisfaction = db.session.query(
                db.func.avg(Complaint.satisfaction_rating)
            ).filter(Complaint.user_id == user_id, Complaint.satisfaction_rating.isnot(None)).scalar() or 0
        
        return jsonify({
            'total_complaints': total_complaints,
            'pending_complaints': pending_complaints,
            'processing_complaints': processing_complaints,
            'resolved_complaints': resolved_complaints,
            'complaint_types': [{'type': ct[0], 'count': ct[1]} for ct in complaint_types],
            'average_satisfaction': round(float(avg_satisfaction), 2)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500