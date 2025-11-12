from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Repair, Payment, Complaint, Visitor, Announcement, RepairStatus, PaymentStatus, ComplaintStatus, UserRole
import pandas as pd
from datetime import datetime, timedelta
import json

analytics_bp = Blueprint('analytics', __name__)

def get_time_range(range_type):
    """获取时间范围"""
    now = datetime.utcnow()
    
    if range_type == 'today':
        return now.date(), now.date()
    elif range_type == 'week':
        return (now - timedelta(days=7)).date(), now.date()
    elif range_type == 'month':
        return (now - timedelta(days=30)).date(), now.date()
    elif range_type == 'year':
        return (now - timedelta(days=365)).date(), now.date()
    else:
        return None, None

@analytics_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    """获取仪表板数据"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 基础统计
        dashboard_data = {}
        
        if user.role == UserRole.OWNER:
            # 业主视角的统计
            dashboard_data['total_repairs'] = Repair.query.filter_by(user_id=user_id).count()
            dashboard_data['pending_repairs'] = Repair.query.filter_by(user_id=user_id, status=RepairStatus.PENDING).count()
            dashboard_data['total_payments'] = Payment.query.filter_by(user_id=user_id).count()
            dashboard_data['unpaid_payments'] = Payment.query.filter_by(user_id=user_id, status=PaymentStatus.UNPAID).count()
            dashboard_data['total_complaints'] = Complaint.query.filter_by(user_id=user_id).count()
            dashboard_data['unresolved_complaints'] = Complaint.query.filter_by(user_id=user_id, status=ComplaintStatus.SUBMITTED).count()
        else:
            # 物业人员/管理员视角的统计
            dashboard_data['total_repairs'] = Repair.query.count()
            dashboard_data['pending_repairs'] = Repair.query.filter_by(status=RepairStatus.PENDING).count()
            dashboard_data['total_payments'] = Payment.query.count()
            dashboard_data['unpaid_payments'] = Payment.query.filter_by(status=PaymentStatus.UNPAID).count()
            dashboard_data['total_complaints'] = Complaint.query.count()
            dashboard_data['unresolved_complaints'] = Complaint.query.filter_by(status=ComplaintStatus.SUBMITTED).count()
            dashboard_data['total_visitors'] = Visitor.query.count()
            dashboard_data['active_visitors'] = Visitor.query.filter_by(status='active').count()
            dashboard_data['total_announcements'] = Announcement.query.filter_by(is_published=True).count()
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@analytics_bp.route('/repair', methods=['GET'])
@jwt_required()
def get_repair_analytics():
    """获取报修分析数据"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取报修状态统计
        if user.role == UserRole.OWNER:
            repair_stats = db.session.query(
                Repair.status,
                db.func.count(Repair.id).label('count')
            ).filter_by(user_id=user_id).group_by(Repair.status).all()
        else:
            repair_stats = db.session.query(
                Repair.status,
                db.func.count(Repair.id).label('count')
            ).group_by(Repair.status).all()
        
        # 转换为图表需要的格式
        repair_data = []
        for status, count in repair_stats:
            status_name = {
                'pending': '待处理',
                'in_progress': '处理中', 
                'completed': '已完成',
                'cancelled': '已取消'
            }.get(status.value, status.value)
            
            repair_data.append({
                'name': status_name,
                'value': count
            })
        
        return jsonify(repair_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@analytics_bp.route('/fee', methods=['GET'])
@jwt_required()
def get_fee_analytics():
    """获取费用分析数据"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取费用类型统计
        from models import Fee
        if user.role == UserRole.OWNER:
            fee_stats = db.session.query(
                Fee.fee_type,
                db.func.count(Fee.id).label('count'),
                db.func.sum(Fee.amount).label('total_amount')
            ).join(Property).filter(Property.owner.has(user_id=user_id)).group_by(Fee.fee_type).all()
        else:
            fee_stats = db.session.query(
                Fee.fee_type,
                db.func.count(Fee.id).label('count'),
                db.func.sum(Fee.amount).label('total_amount')
            ).group_by(Fee.fee_type).all()
        
        # 转换为图表需要的格式
        fee_data = []
        for fee_type, count, total_amount in fee_stats:
            fee_data.append({
                'name': fee_type,
                'value': count,
                'amount': float(total_amount) if total_amount else 0
            })
        
        return jsonify(fee_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500