from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Fee, Payment, PaymentStatus, User, UserRole, Property
from datetime import datetime
import uuid

fee_bp = Blueprint('fee', __name__)

@fee_bp.route('/fees', methods=['GET'])
@jwt_required()
def get_fees():
    """获取费用账单列表"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取查询参数
        status = request.args.get('status')  # paid, unpaid, overdue
        fee_type = request.args.get('type')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询
        query = db.session.query(Fee, Payment).outerjoin(Payment, Fee.id == Payment.fee_id)
        
        # 如果是业主，只查看自己的账单
        if user.role == UserRole.OWNER:
            query = query.join(Property).filter(Property.owner.has(user_id=user_id))
        
        if fee_type:
            query = query.filter(Fee.fee_type == fee_type)
        
        # 按状态筛选
        if status == 'paid':
            query = query.filter(Payment.status == PaymentStatus.PAID)
        elif status == 'unpaid':
            query = query.filter(Payment.status == PaymentStatus.UNPAID)
        elif status == 'overdue':
            query = query.filter(Payment.status == PaymentStatus.OVERDUE)
        
        # 分页
        result = query.order_by(Fee.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        fees_data = []
        for fee, payment in result.items:
            fee_data = fee.to_dict()
            if payment:
                fee_data['payment'] = payment.to_dict()
            fees_data.append(fee_data)
        
        return jsonify({
            'fees': fees_data,
            'total': result.total,
            'pages': result.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@fee_bp.route('/payments', methods=['GET'])
@jwt_required()
def get_payments():
    """获取缴费记录"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取查询参数
        status = request.args.get('status')
        payment_method = request.args.get('method')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询
        query = Payment.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=PaymentStatus(status))
        
        if payment_method:
            query = query.filter_by(payment_method=payment_method)
        
        # 分页
        payments = query.order_by(Payment.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        payments_data = []
        for payment in payments.items:
            payment_data = payment.to_dict()
            if payment.fee:
                payment_data['fee'] = payment.fee.to_dict()
            payments_data.append(payment_data)
        
        return jsonify({
            'payments': payments_data,
            'total': payments.total,
            'pages': payments.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@fee_bp.route('/payments', methods=['POST'])
@jwt_required()
def create_payment():
    """创建缴费记录"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER:
            return jsonify({'error': 'Only owners can make payments'}), 403
        
        data = request.get_json()
        
        # 验证必填字段
        fee_id = data.get('fee_id')
        payment_method = data.get('payment_method')
        
        if not fee_id or not payment_method:
            return jsonify({'error': 'Fee ID and payment method are required'}), 400
        
        # 验证费用账单
        fee = Fee.query.get(fee_id)
        if not fee:
            return jsonify({'error': 'Fee not found'}), 404
        
        # 验证账单是否属于该业主
        if fee.property.owner.user_id != user_id:
            return jsonify({'error': 'Fee does not belong to this user'}), 403
        
        # 检查是否已有支付记录
        existing_payment = Payment.query.filter_by(fee_id=fee_id, user_id=user_id).first()
        if existing_payment and existing_payment.status == PaymentStatus.PAID:
            return jsonify({'error': 'This fee has already been paid'}), 400
        
        # 创建支付记录
        payment = Payment(
            user_id=user_id,
            fee_id=fee_id,
            payment_number=f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:8]}",
            amount=fee.amount,
            payment_method=payment_method,
            status=PaymentStatus.UNPAID
        )
        
        db.session.add(payment)
        db.session.commit()
        
        return jsonify({
            'message': 'Payment created successfully',
            'payment': payment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@fee_bp.route('/payments/<int:payment_id>', methods=['PUT'])
@jwt_required()
def update_payment_status(payment_id):
    """更新支付状态"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        payment = Payment.query.get(payment_id)
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        # 权限检查
        if user.role == UserRole.OWNER and payment.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        new_status = data.get('status')
        transaction_id = data.get('transaction_id')
        
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
        
        # 更新支付状态
        payment.status = PaymentStatus(new_status)
        
        if new_status == 'paid':
            payment.paid_at = datetime.utcnow()
            if transaction_id:
                payment.transaction_id = transaction_id
        
        db.session.commit()
        
        return jsonify({
            'message': 'Payment status updated successfully',
            'payment': payment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@fee_bp.route('/fees/auto-generate', methods=['POST'])
@jwt_required()
def auto_generate_fees():
    """自动生成费用账单"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.PROPERTY_STAFF, UserRole.ADMIN]:
            return jsonify({'error': 'Only property staff can generate fees'}), 403
        
        data = request.get_json()
        fee_type = data.get('fee_type')
        billing_period = data.get('billing_period')
        amount = data.get('amount')
        due_date = data.get('due_date')
        
        if not all([fee_type, billing_period, amount, due_date]):
            return jsonify({'error': 'All fields are required'}), 400
        
        # 获取所有房产
        properties = Property.query.all()
        generated_fees = []
        
        for property_obj in properties:
            # 检查是否已生成账单
            existing_fee = Fee.query.filter_by(
                property_id=property_obj.id,
                fee_type=fee_type,
                billing_period=billing_period
            ).first()
            
            if existing_fee:
                continue
            
            # 创建账单
            fee = Fee(
                property_id=property_obj.id,
                fee_type=fee_type,
                amount=amount,
                billing_period=billing_period,
                due_date=datetime.strptime(due_date, '%Y-%m-%d').date(),
                description=f"{fee_type} - {billing_period}"
            )
            
            db.session.add(fee)
            generated_fees.append(fee)
        
        db.session.commit()
        
        return jsonify({
            'message': f'Successfully generated {len(generated_fees)} fees',
            'generated_fees': [fee.to_dict() for fee in generated_fees]
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@fee_bp.route('/fees/statistics', methods=['GET'])
@jwt_required()
def get_fee_statistics():
    """获取费用统计信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 基础统计
        total_fees = Fee.query.count()
        total_payments = Payment.query.filter_by(status=PaymentStatus.PAID).count()
        
        # 计算缴费率
        payment_rate = (total_payments / total_fees * 100) if total_fees > 0 else 0
        
        # 按费用类型统计
        fee_types = db.session.query(
            Fee.fee_type,
            db.func.count(Fee.id).label('count'),
            db.func.sum(Fee.amount).label('total_amount')
        ).group_by(Fee.fee_type).all()
        
        # 按状态统计支付记录
        payment_stats = db.session.query(
            Payment.status,
            db.func.count(Payment.id).label('count'),
            db.func.sum(Payment.amount).label('total_amount')
        ).group_by(Payment.status).all()
        
        # 如果是业主，只统计自己的数据
        if user.role == UserRole.OWNER:
            total_fees = db.session.query(Fee).join(Property).filter(
                Property.owner.has(user_id=user_id)
            ).count()
            
            total_payments = Payment.query.filter_by(user_id=user_id, status=PaymentStatus.PAID).count()
            payment_rate = (total_payments / total_fees * 100) if total_fees > 0 else 0
        
        return jsonify({
            'total_fees': total_fees,
            'total_payments': total_payments,
            'payment_rate': round(payment_rate, 2),
            'fee_types': [{'type': ft[0], 'count': ft[1], 'total_amount': float(ft[2])} for ft in fee_types],
            'payment_stats': [{'status': ps[0].value, 'count': ps[1], 'total_amount': float(ps[2])} for ps in payment_stats]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500