import os
import json
from datetime import datetime, timedelta
from celery import Celery
from models import db, Repair, RepairWorkflow, RepairStatus, User, UserRole, Visitor

# 初始化Celery
celery = Celery('property_service')
celery.conf.update(
    broker_url=os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
    result_backend=os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True
)

@celery.task
def process_repair_workflow(repair_id, current_step_id=None):
    """
    处理报修工作流
    自动推进工作流步骤
    """
    try:
        repair = Repair.query.get(repair_id)
        if not repair:
            return {'status': 'error', 'message': 'Repair not found'}
        
        # 获取当前工作流步骤
        if current_step_id:
            current_step = RepairWorkflow.query.get(current_step_id)
        else:
            # 获取当前进行中的步骤
            current_step = RepairWorkflow.query.filter_by(
                repair_id=repair_id,
                status='in_progress'
            ).first()
        
        if not current_step:
            # 获取下一个待处理的步骤
            next_step = RepairWorkflow.query.filter_by(
                repair_id=repair_id,
                status='pending'
            ).order_by(RepairWorkflow.step_order).first()
            
            if next_step:
                # 启动下一步骤
                next_step.status = 'in_progress'
                next_step.started_at = datetime.utcnow()
                
                # 分配处理人员（简化逻辑）
                if not next_step.assigned_to:
                    # 获取可用的物业人员
                    staff = User.query.filter_by(role=UserRole.PROPERTY_STAFF).first()
                    if staff:
                        next_step.assigned_to = staff.id
                
                db.session.commit()
                
                # 发送通知（这里可以集成短信或邮件服务）
                send_notification.delay(repair.user_id, f"报修工单 {repair.repair_number} 已分配给处理人员")
                
                return {
                    'status': 'success',
                    'message': f'Workflow step {next_step.step_name} started',
                    'step_id': next_step.id
                }
            else:
                # 所有步骤完成，更新报修状态
                repair.status = RepairStatus.COMPLETED
                repair.completed_at = datetime.utcnow()
                db.session.commit()
                
                # 通知用户
                send_notification.delay(repair.user_id, f"报修工单 {repair.repair_number} 已完成")
                
                return {
                    'status': 'success',
                    'message': 'Repair workflow completed',
                    'repair_id': repair_id
                }
        
        return {'status': 'success', 'message': 'Current step is in progress'}
        
    except Exception as e:
        db.session.rollback()
        return {'status': 'error', 'message': str(e)}

@celery.task
def send_notification(user_id, message):
    """
    发送通知
    这里可以实现短信、邮件或推送通知
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {'status': 'error', 'message': 'User not found'}
        
        # 这里可以集成实际的通知服务
        # 例如：短信服务、邮件服务、微信模板消息等
        print(f"Notification to user {user.username}: {message}")
        
        return {
            'status': 'success',
            'message': f'Notification sent to user {user_id}',
            'content': message
        }
        
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

@celery.task
def auto_complete_repairs():
    """
    自动完成超时的报修工单
    """
    try:
        timeout_threshold = datetime.utcnow() - timedelta(days=7)
        
        # 查找超时未完成的报修
        overdue_repairs = Repair.query.filter(
            Repair.status.in_([RepairStatus.PENDING, RepairStatus.PROCESSING]),
            Repair.created_at < timeout_threshold
        ).all()
        
        completed_count = 0
        for repair in overdue_repairs:
            # 自动完成报修
            repair.status = RepairStatus.COMPLETED
            repair.completed_at = datetime.utcnow()
            
            # 完成所有工作流步骤
            workflow_steps = RepairWorkflow.query.filter_by(repair_id=repair.id).all()
            for step in workflow_steps:
                if step.status in ['pending', 'in_progress']:
                    step.status = 'completed'
                    step.completed_at = datetime.utcnow()
            
            completed_count += 1
        
        db.session.commit()
        
        return {
            'status': 'success',
            'message': f'Auto-completed {completed_count} overdue repairs',
            'completed_count': completed_count
        }
        
    except Exception as e:
        db.session.rollback()
        return {'status': 'error', 'message': str(e)}

@celery.task
def generate_monthly_fees():
    """
    自动生成月度费用账单
    """
    try:
        from models import Property, Fee
        
        # 获取所有房产
        properties = Property.query.all()
        
        current_month = datetime.utcnow().strftime('%Y-%m')
        generated_count = 0
        
        for property_obj in properties:
            # 检查是否已生成当月账单
            existing_fee = Fee.query.filter_by(
                property_id=property_obj.id,
                billing_period=current_month,
                fee_type='物业费'
            ).first()
            
            if not existing_fee:
                # 生成物业费账单
                fee = Fee(
                    property_id=property_obj.id,
                    fee_type='物业费',
                    amount=property_obj.area * 2.5,  # 假设每平方米2.5元
                    billing_period=current_month,
                    due_date=(datetime.utcnow() + timedelta(days=15)).date(),
                    description=f"{current_month} 物业费"
                )
                
                db.session.add(fee)
                generated_count += 1
        
        db.session.commit()
        
        return {
            'status': 'success',
            'message': f'Generated {generated_count} monthly fees',
            'generated_count': generated_count
        }
        
    except Exception as e:
        db.session.rollback()
        return {'status': 'error', 'message': str(e)}

@celery.task
def cleanup_expired_visitors():
    """
    清理过期的访客通行证
    """
    try:
        current_time = datetime.utcnow()
        
        # 查找过期的访客
        expired_visitors = Visitor.query.filter(
            Visitor.status == 'active',
            Visitor.expected_leave_time < current_time
        ).all()
        
        expired_count = 0
        for visitor in expired_visitors:
            visitor.status = 'expired'
            expired_count += 1
        
        db.session.commit()
        
        return {
            'status': 'success',
            'message': f'Cleaned up {expired_count} expired visitors',
            'expired_count': expired_count
        }
        
    except Exception as e:
        db.session.rollback()
        return {'status': 'error', 'message': str(e)}

# 定时任务配置
celery.conf.beat_schedule = {
    'process-repair-workflows': {
        'task': 'workflows.tasks.process_repair_workflow',
        'schedule': timedelta(minutes=30),  # 每30分钟检查一次
    },
    'auto-complete-repairs': {
        'task': 'workflows.tasks.auto_complete_repairs',
        'schedule': timedelta(hours=24),  # 每天检查一次
    },
    'generate-monthly-fees': {
        'task': 'workflows.tasks.generate_monthly_fees',
        'schedule': timedelta(days=30),  # 每月生成一次
    },
    'cleanup-expired-visitors': {
        'task': 'workflows.tasks.cleanup_expired_visitors',
        'schedule': timedelta(hours=6),  # 每6小时清理一次
    }
}
