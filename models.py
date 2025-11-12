from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from enum import Enum

db = SQLAlchemy()

class UserRole(Enum):
    OWNER = "owner"          # 业主
    PROPERTY_STAFF = "staff" # 物业人员
    ADMIN = "admin"          # 管理员

class RepairStatus(Enum):
    PENDING = "pending"      # 待处理
    ASSIGNED = "assigned"    # 已分配
    PROCESSING = "processing" # 处理中
    COMPLETED = "completed"  # 已完成
    CANCELLED = "cancelled"  # 已取消

class PaymentStatus(Enum):
    UNPAID = "unpaid"        # 未支付
    PAID = "paid"            # 已支付
    OVERDUE = "overdue"      # 逾期

class ComplaintStatus(Enum):
    SUBMITTED = "submitted"  # 已提交
    PROCESSING = "processing" # 处理中
    RESOLVED = "resolved"    # 已解决
    CLOSED = "closed"        # 已关闭

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.OWNER)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    owner_info = db.relationship('Owner', backref='user', uselist=False, cascade='all, delete-orphan', foreign_keys='Owner.user_id')
    repairs = db.relationship('Repair', backref='user', lazy='dynamic')
    complaints = db.relationship('Complaint', backref='user', lazy='dynamic')
    payments = db.relationship('Payment', backref='user', lazy='dynamic')
    visitors = db.relationship('Visitor', backref='user', lazy='dynamic', foreign_keys='Visitor.user_id')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'role': self.role.value,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Owner(db.Model):
    __tablename__ = 'owners'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    real_name = db.Column(db.String(64), nullable=False)
    id_card = db.Column(db.String(18), unique=True, nullable=False)
    emergency_contact = db.Column(db.String(64))
    emergency_phone = db.Column(db.String(20))
    # 审核相关
    status = db.Column(db.String(20), default='pending')  # pending / approved / rejected
    reviewed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    reviewed_at = db.Column(db.DateTime)
    review_note = db.Column(db.Text)
    
    # 关联关系
    properties = db.relationship('Property', backref='owner', lazy='dynamic')
    vehicles = db.relationship('Vehicle', backref='owner', lazy='dynamic')
    
    def to_dict(self):
        print(f"[DEBUG] Owner.to_dict() called for owner {self.id}")
        # 获取关联的用户信息
        user_info = {}
        if self.user:
            user_info = {
                'phone': self.user.phone,
                'email': self.user.email,
                'username': self.user.username
            }
            print(f"[DEBUG] 找到用户信息: {user_info}")
        else:
            print(f"[DEBUG] 未找到关联用户")
        
        # 获取关联的房产信息（取第一个）
        property_info = {}
        first_property = self.properties.first()
        if first_property:
            property_info = {
                'unit': f"{first_property.building}-{first_property.unit}-{first_property.room_number}",
                'area': first_property.area,
                'property_type': first_property.property_type,
                'move_in_date': first_property.purchase_date.isoformat() if first_property.purchase_date else None
            }
            print(f"[DEBUG] 找到房产信息: {property_info}")
        else:
            print(f"[DEBUG] 未找到关联房产")
        
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'real_name': self.real_name,
            'id_card': self.id_card,
            'emergency_contact': self.emergency_contact,
            'emergency_phone': self.emergency_phone,
            'status': self.status,
            'reviewed_by_id': self.reviewed_by_id,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'review_note': self.review_note,
            # 包含关联信息
            **user_info,
            **property_info
        }
        print(f"[DEBUG] 最终返回数据: {result}")
        return result

class Property(db.Model):
    __tablename__ = 'properties'
    
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('owners.id'), nullable=False)
    property_number = db.Column(db.String(32), unique=True, nullable=False)
    building = db.Column(db.String(32), nullable=False)
    unit = db.Column(db.String(16), nullable=False)
    floor = db.Column(db.String(16), nullable=False)
    room_number = db.Column(db.String(16), nullable=False)
    area = db.Column(db.Float, nullable=False)  # 建筑面积
    property_type = db.Column(db.String(32), nullable=False)  # 住宅/商用
    purchase_date = db.Column(db.Date)
    is_occupied = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'property_number': self.property_number,
            'building': self.building,
            'unit': self.unit,
            'floor': self.floor,
            'room_number': self.room_number,
            'area': self.area,
            'property_type': self.property_type,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'is_occupied': self.is_occupied
        }

class Vehicle(db.Model):
    __tablename__ = 'vehicles'
    
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('owners.id'), nullable=False)
    plate_number = db.Column(db.String(16), unique=True, nullable=False)
    brand = db.Column(db.String(32))
    model = db.Column(db.String(32))
    color = db.Column(db.String(16))
    parking_space = db.Column(db.String(32))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'plate_number': self.plate_number,
            'brand': self.brand,
            'model': self.model,
            'color': self.color,
            'parking_space': self.parking_space,
            'is_active': self.is_active
        }

class Repair(db.Model):
    __tablename__ = 'repairs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=True)
    repair_number = db.Column(db.String(32), unique=True, nullable=False)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text, nullable=False)
    repair_type = db.Column(db.String(64), nullable=False)
    status = db.Column(db.Enum(RepairStatus), default=RepairStatus.PENDING)
    priority = db.Column(db.Integer, default=1)  # 1-5，数值越大优先级越高
    appointment_time = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    rating = db.Column(db.Integer)  # 1-5星评价
    review = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    images = db.relationship('RepairImage', backref='repair', lazy='dynamic', cascade='all, delete-orphan')
    workflow_steps = db.relationship('RepairWorkflow', backref='repair', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'repair_number': self.repair_number,
            'title': self.title,
            'description': self.description,
            'repair_type': self.repair_type,
            'status': self.status.value,
            'priority': self.priority,
            'appointment_time': self.appointment_time.isoformat() if self.appointment_time else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'rating': self.rating,
            'review': self.review,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class RepairImage(db.Model):
    __tablename__ = 'repair_images'
    
    id = db.Column(db.Integer, primary_key=True)
    repair_id = db.Column(db.Integer, db.ForeignKey('repairs.id'), nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(255))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'image_path': self.image_path,
            'description': self.description,
            'uploaded_at': self.uploaded_at.isoformat()
        }

class RepairWorkflow(db.Model):
    __tablename__ = 'repair_workflows'
    
    id = db.Column(db.Integer, primary_key=True)
    repair_id = db.Column(db.Integer, db.ForeignKey('repairs.id'), nullable=False)
    step_name = db.Column(db.String(64), nullable=False)
    step_order = db.Column(db.Integer, nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'))
    status = db.Column(db.String(32), default='pending')
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    assigned_user = db.relationship('User', foreign_keys=[assigned_to])
    
    def to_dict(self):
        return {
            'id': self.id,
            'step_name': self.step_name,
            'step_order': self.step_order,
            'assigned_to': self.assigned_to,
            'status': self.status,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }

class Fee(db.Model):
    __tablename__ = 'fees'
    
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    fee_type = db.Column(db.String(32), nullable=False)  # 物业费、停车费、水电费等
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    billing_period = db.Column(db.String(32), nullable=False)  # 计费周期
    due_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    payments = db.relationship('Payment', backref='fee', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'fee_type': self.fee_type,
            'amount': float(self.amount),
            'billing_period': self.billing_period,
            'due_date': self.due_date.isoformat(),
            'description': self.description,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    fee_id = db.Column(db.Integer, db.ForeignKey('fees.id'), nullable=False)
    payment_number = db.Column(db.String(32), unique=True, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(32), nullable=False)
    status = db.Column(db.Enum(PaymentStatus), default=PaymentStatus.UNPAID)
    paid_at = db.Column(db.DateTime)
    transaction_id = db.Column(db.String(64))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'payment_number': self.payment_number,
            'amount': float(self.amount),
            'payment_method': self.payment_method,
            'status': self.status.value,
            'paid_at': self.paid_at.isoformat() if self.paid_at else None,
            'transaction_id': self.transaction_id,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }

class Complaint(db.Model):
    __tablename__ = 'complaints'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    complaint_number = db.Column(db.String(32), unique=True, nullable=False)
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=False)
    complaint_type = db.Column(db.String(64), nullable=False)
    status = db.Column(db.Enum(ComplaintStatus), default=ComplaintStatus.SUBMITTED)
    response = db.Column(db.Text)
    responded_at = db.Column(db.DateTime)
    satisfaction_rating = db.Column(db.Integer)  # 1-5星满意度
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'complaint_number': self.complaint_number,
            'title': self.title,
            'content': self.content,
            'complaint_type': self.complaint_type,
            'status': self.status.value,
            'response': self.response,
            'responded_at': self.responded_at.isoformat() if self.responded_at else None,
            'satisfaction_rating': self.satisfaction_rating,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Announcement(db.Model):
    __tablename__ = 'announcements'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=False)
    announcement_type = db.Column(db.String(32), nullable=False)  # 公告、通知、紧急通知等
    priority = db.Column(db.Integer, default=1)  # 1-5，数值越大优先级越高
    is_published = db.Column(db.Boolean, default=False)
    published_at = db.Column(db.DateTime)
    expires_at = db.Column(db.DateTime)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', foreign_keys=[created_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'announcement_type': self.announcement_type,
            'priority': self.priority,
            'is_published': self.is_published,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Visitor(db.Model):
    __tablename__ = 'visitors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    visitor_name = db.Column(db.String(64), nullable=False)
    visitor_phone = db.Column(db.String(20), nullable=False)
    id_card = db.Column(db.String(18))
    visit_purpose = db.Column(db.String(128), nullable=False)
    visit_time = db.Column(db.DateTime, nullable=False)
    expected_leave_time = db.Column(db.DateTime)
    qr_code = db.Column(db.String(255))
    access_code = db.Column(db.String(32), unique=True, nullable=False)
    location_permission = db.Column(db.Text)  # JSON格式存储位置权限
    status = db.Column(db.String(32), default='pending')  # pending, approved, rejected, active, expired, cancelled
    review_note = db.Column(db.Text)  # 审批备注
    reviewed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # 审批人
    reviewed_at = db.Column(db.DateTime)  # 审批时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'visitor_name': self.visitor_name,
            'visitor_phone': self.visitor_phone,
            'id_card': self.id_card,
            'visit_purpose': self.visit_purpose,
            'visit_time': self.visit_time.isoformat(),
            'expected_leave_time': self.expected_leave_time.isoformat() if self.expected_leave_time else None,
            'qr_code': self.qr_code,
            'access_code': self.access_code,
            'location_permission': self.location_permission,
            'status': self.status,
            'review_note': self.review_note,
            'reviewed_by_id': self.reviewed_by_id,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'created_at': self.created_at.isoformat()
        }
