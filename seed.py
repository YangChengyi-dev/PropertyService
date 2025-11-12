#!/usr/bin/env python
# 初始化预设账号与业主数据
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import User, UserRole, Owner, Property
from werkzeug.security import generate_password_hash
from datetime import datetime, date

def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # 1. 管理员账号
        admin = User(
            username='admin',
            email='admin@community.com',
            phone='13800000000',
            role=UserRole.ADMIN,
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)

        # 2. 物业人员账号
        staff = User(
            username='staff',
            email='staff@community.com',
            phone='13800000001',
            role=UserRole.PROPERTY_STAFF,
            is_active=True
        )
        staff.set_password('staff123')
        db.session.add(staff)

        # 3. 业主账号（已审核通过）
        owner1 = User(
            username='zhangsan',
            email='zhangsan@example.com',
            phone='13800000002',
            role=UserRole.OWNER,
            is_active=True
        )
        owner1.set_password('123456')
        db.session.add(owner1)

        # 4. 业主账号（待审核）
        owner2 = User(
            username='lisi',
            email='lisi@example.com',
            phone='13800000003',
            role=UserRole.OWNER,
            is_active=True
        )
        owner2.set_password('123456')
        db.session.add(owner2)

        db.session.flush()  # 获取 ID

        # 为业主创建 Owner 资料
        o1 = Owner(
            user_id=owner1.id,
            real_name='张三',
            id_card='110101199001011234',
            emergency_contact='张母',
            emergency_phone='13900000002',
            status='approved',
            reviewed_by_id=admin.id,
            reviewed_at=datetime.utcnow(),
            review_note='资料齐全，审核通过'
        )
        db.session.add(o1)

        o2 = Owner(
            user_id=owner2.id,
            real_name='李四',
            id_card='110101199002022345',
            emergency_contact='李父',
            emergency_phone='13900000003',
            status='pending'
        )
        db.session.add(o2)

        # 为业主分配房产（先 commit 拿到 Owner.id）
        db.session.flush()
        p1 = Property(
            owner_id=o1.id,
            property_number='A-1-101',
            building='A栋',
            unit='1单元',
            floor='1层',
            room_number='101',
            area=89.5,
            property_type='住宅',
            purchase_date=date(2020, 6, 1),
            is_occupied=True
        )
        db.session.add(p1)

        p2 = Property(
            owner_id=o2.id,
            property_number='B-2-202',
            building='B栋',
            unit='2单元',
            floor='2层',
            room_number='202',
            area=110.2,
            property_type='住宅',
            purchase_date=date(2021, 3, 15),
            is_occupied=True
        )
        db.session.add(p2)

        db.session.commit()
        print('✅ 预设账号与数据已生成')
        print('管理员  admin/admin123')
        print('物业    staff/staff123')
        print('业主1   zhangsan/123456  （已审核）')
        print('业主2   lisi/123456      （待审核）')

if __name__ == '__main__':
    seed()