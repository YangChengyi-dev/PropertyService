import json
import random
import os
import sys
from datetime import datetime, timedelta, date

from flask import current_app
from flask_jwt_extended import create_access_token

# Ensure project root on path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import app
from models import (
    db,
    User,
    Owner,
    Property,
    Fee,
    Announcement,
    Visitor,
    UserRole,
)


def ensure_users():
    admin = User.query.filter_by(username="admin1").first()
    if not admin:
        admin = User(
            username="admin1",
            email="admin1@example.com",
            phone="13000000001",
            role=UserRole.ADMIN,
        )
        admin.set_password("Pass1234!")
        db.session.add(admin)

    staff = User.query.filter_by(username="staff1").first()
    if not staff:
        staff = User(
            username="staff1",
            email="staff1@example.com",
            phone="13000000002",
            role=UserRole.PROPERTY_STAFF,
        )
        staff.set_password("Pass1234!")
        db.session.add(staff)

    owner_user = User.query.filter_by(username="owner1").first()
    if not owner_user:
        owner_user = User(
            username="owner1",
            email="owner1@example.com",
            phone="13000000003",
            role=UserRole.OWNER,
        )
        owner_user.set_password("Pass1234!")
        db.session.add(owner_user)
        db.session.flush()

    # Ensure Owner profile
    owner_profile = Owner.query.filter_by(user_id=owner_user.id).first()
    if not owner_profile:
        owner_profile = Owner(
            user_id=owner_user.id,
            real_name="张三",
            id_card="110101199001010011",
            emergency_contact="李四",
            emergency_phone="13100000000",
            status="approved",
            reviewed_by_id=admin.id if admin and admin.id else None,
            reviewed_at=datetime.utcnow(),
        )
        db.session.add(owner_profile)
        db.session.flush()

    # Ensure Property
    property_obj = Property.query.filter_by(property_number="A-1-101").first()
    if not property_obj:
        property_obj = Property(
            owner_id=owner_profile.id,
            property_number="A-1-101",
            building="A",
            unit="1",
            floor="10",
            room_number="101",
            area=88.5,
            property_type="住宅",
            purchase_date=date(2020, 6, 1),
            is_occupied=True,
        )
        db.session.add(property_obj)
    else:
        if property_obj.owner_id != owner_profile.id:
            property_obj.owner_id = owner_profile.id
            db.session.add(property_obj)

    db.session.commit()
    return admin, staff, owner_user, owner_profile, property_obj


def ensure_fees(property_obj):
    existing_count = Fee.query.filter_by(property_id=property_obj.id).count()
    if existing_count == 0:
        billing_period = datetime.utcnow().strftime("%Y-%m")
        due_dt = (date.today().replace(day=1) + timedelta(days=40)).replace(day=1)
        fees = [
            Fee(
                property_id=property_obj.id,
                fee_type="物业费",
                amount=200.00,
                billing_period=billing_period,
                due_date=due_dt,
                description="本月物业费",
            ),
            Fee(
                property_id=property_obj.id,
                fee_type="水费",
                amount=35.50,
                billing_period=billing_period,
                due_date=due_dt,
                description="本月用水费用",
            ),
            Fee(
                property_id=property_obj.id,
                fee_type="电费",
                amount=58.75,
                billing_period=billing_period,
                due_date=due_dt,
                description="本月用电费用",
            ),
        ]
        for f in fees:
            db.session.add(f)
        db.session.commit()
    return Fee.query.filter_by(property_id=property_obj.id).all()


def ensure_announcements(admin):
    existing = Announcement.query.count()
    if existing == 0:
        now = datetime.utcnow()
        anns = [
            Announcement(
                title="停水通知",
                content="因检修，明日10:00-16:00区域性停水，请提前储水。",
                announcement_type="maintenance",
                priority=3,
                is_published=True,
                published_at=now,
                created_by=admin.id,
            ),
            Announcement(
                title="消防演练",
                content="本周五下午进行消防演练，请各位业主配合参加。",
                announcement_type="general",
                priority=1,
                is_published=True,
                published_at=now,
                created_by=admin.id,
            ),
            Announcement(
                title="紧急通知",
                content="今晚有强对流天气，请关闭门窗，注意安全。",
                announcement_type="emergency",
                priority=5,
                is_published=True,
                published_at=now,
                expires_at=now + timedelta(days=2),
                created_by=admin.id,
            ),
        ]
        for a in anns:
            db.session.add(a)
        db.session.commit()
    return Announcement.query.all()


def ensure_visitors(owner_user):
    existing = Visitor.query.filter_by(user_id=owner_user.id).count()
    if existing == 0:
        base = datetime.utcnow() + timedelta(days=1)
        v1 = Visitor(
            user_id=owner_user.id,
            visitor_name="王五",
            visitor_phone="13200000000",
            visit_purpose="拜访亲友",
            visit_time=base.replace(hour=9, minute=0, second=0, microsecond=0),
            expected_leave_time=base.replace(hour=11, minute=0, second=0, microsecond=0),
            qr_code="",
            access_code=f"AC{random.randint(100000, 999999)}",
            location_permission=json.dumps({
                "building_access": True,
                "floor_access": ["10"],
                "room_access": ["101"],
                "areas": ["lobby", "elevator", "corridor", "unit_entrance", "room"],
            }, ensure_ascii=False),
        )

        v2_base = datetime.utcnow() + timedelta(days=2)
        v2 = Visitor(
            user_id=owner_user.id,
            visitor_name="赵六",
            visitor_phone="13300000000",
            visit_purpose="快递投递",
            visit_time=v2_base.replace(hour=14, minute=0, second=0, microsecond=0),
            expected_leave_time=v2_base.replace(hour=15, minute=0, second=0, microsecond=0),
            qr_code="",
            access_code=f"AC{random.randint(100000, 999999)}",
            location_permission=json.dumps({
                "building_access": True,
                "floor_access": ["10"],
                "areas": ["lobby", "elevator", "corridor"],
            }, ensure_ascii=False),
        )

        db.session.add(v1)
        db.session.add(v2)
        db.session.commit()
    return Visitor.query.filter_by(user_id=owner_user.id).all()


def verify_with_api(admin, owner_user):
    client = app.test_client()

    admin_token = create_access_token(identity=admin.id)
    owner_token = create_access_token(identity=owner_user.id)

    # Fee
    fee_resp = client.get(
        "/api/fee/fees",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    fee_json = fee_resp.get_json() or {}

    # Announcement
    ann_resp = client.get(
        "/api/announcement/announcements",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    ann_json = ann_resp.get_json() or {}

    # Visitor
    visitor_resp = client.get(
        "/api/visitor/visitors",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    visitor_json = visitor_resp.get_json() or {}

    result = {
        "fee_status": fee_resp.status_code,
        "fee_count": len(fee_json.get("fees", [])),
        "announcement_status": ann_resp.status_code,
        "announcement_count": len(ann_json.get("announcements", [])),
        "visitor_status": visitor_resp.status_code,
        "visitor_count": len(visitor_json.get("visitors", [])),
        "samples": {
            "fee": (fee_json.get("fees") or [None])[0],
            "announcement": (ann_json.get("announcements") or [None])[0],
            "visitor": (visitor_json.get("visitors") or [None])[0],
        },
    }

    return result


def main():
    with app.app_context():
        db.create_all()
        admin, staff, owner_user, owner_profile, property_obj = ensure_users()
        fees = ensure_fees(property_obj)
        anns = ensure_announcements(admin)
        visitors = ensure_visitors(owner_user)

        print(f"[RESULT] Users: admin={admin.username}, staff={staff.username}, owner={owner_user.username}")
        print(f"[RESULT] Owner profile id={owner_profile.id}, Property id={property_obj.id}")
        print(f"[RESULT] Fees count={len(fees)}")
        print(f"[RESULT] Announcements count={len(anns)}")
        print(f"[RESULT] Visitors count={len(visitors)}")

        verify = verify_with_api(admin, owner_user)
        report = {
            "users": {
                "admin": admin.username,
                "staff": staff.username,
                "owner": owner_user.username,
            },
            "owner_profile_id": owner_profile.id,
            "property_id": property_obj.id,
            "counts": {
                "fees": len(fees),
                "announcements": len(anns),
                "visitors": len(visitors),
            },
            "api_verify": verify,
        }

        # Write report file
        with open("scripts/seed_report.json", "w", encoding="utf-8") as f:
            f.write(json.dumps(report, ensure_ascii=False, indent=2))
        print("[REPORT] scripts/seed_report.json generated")


if __name__ == "__main__":
    main()
