from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Announcement, User, UserRole
from datetime import datetime

announcement_bp = Blueprint('announcement', __name__)

@announcement_bp.route('/announcements', methods=['GET'])
@jwt_required()
def get_announcements():
    """获取公告通知列表"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取查询参数
        announcement_type = request.args.get('type')
        priority = request.args.get('priority')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询 - 只显示已发布的公告
        query = Announcement.query.filter_by(is_published=True)
        
        if announcement_type:
            query = query.filter_by(announcement_type=announcement_type)
        
        if priority:
            query = query.filter_by(priority=int(priority))
        
        # 过滤过期的公告
        current_time = datetime.utcnow()
        query = query.filter(
            db.or_(
                Announcement.expires_at.is_(None),
                Announcement.expires_at > current_time
            )
        )
        
        # 分页
        announcements = query.order_by(
            Announcement.priority.desc(),
            Announcement.published_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'announcements': [announcement.to_dict() for announcement in announcements.items],
            'total': announcements.total,
            'pages': announcements.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@announcement_bp.route('/announcements/<int:announcement_id>', methods=['GET'])
@jwt_required()
def get_announcement_detail(announcement_id):
    """获取公告详情"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        announcement = Announcement.query.get(announcement_id)
        if not announcement:
            return jsonify({'error': 'Announcement not found'}), 404
        
        # 检查公告是否已发布
        if not announcement.is_published:
            return jsonify({'error': 'Announcement not published'}), 404
        
        return jsonify(announcement.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@announcement_bp.route('/announcements', methods=['POST'])
@jwt_required()
def create_announcement():
    """创建公告通知"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.PROPERTY_STAFF, UserRole.ADMIN]:
            return jsonify({'error': 'Only property staff can create announcements'}), 403
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['title', 'content', 'announcement_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # 创建公告
        announcement = Announcement(
            title=data['title'],
            content=data['content'],
            announcement_type=data['announcement_type'],
            priority=int(data.get('priority', 1)),
            is_published=data.get('is_published', False),
            created_by=user_id
        )
        
        # 设置发布时间和过期时间
        if data.get('published_at'):
            announcement.published_at = datetime.strptime(data['published_at'], '%Y-%m-%d %H:%M:%S')
        
        if data.get('expires_at'):
            announcement.expires_at = datetime.strptime(data['expires_at'], '%Y-%m-%d %H:%M:%S')
        
        db.session.add(announcement)
        db.session.commit()
        
        return jsonify({
            'message': 'Announcement created successfully',
            'announcement': announcement.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@announcement_bp.route('/announcements/<int:announcement_id>', methods=['PUT'])
@jwt_required()
def update_announcement(announcement_id):
    """更新公告通知"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.PROPERTY_STAFF, UserRole.ADMIN]:
            return jsonify({'error': 'Only property staff can update announcements'}), 403
        
        announcement = Announcement.query.get(announcement_id)
        if not announcement:
            return jsonify({'error': 'Announcement not found'}), 404
        
        data = request.get_json()
        
        # 更新字段
        if 'title' in data:
            announcement.title = data['title']
        if 'content' in data:
            announcement.content = data['content']
        if 'announcement_type' in data:
            announcement.announcement_type = data['announcement_type']
        if 'priority' in data:
            announcement.priority = int(data['priority'])
        if 'is_published' in data:
            announcement.is_published = data['is_published']
            if data['is_published'] and not announcement.published_at:
                announcement.published_at = datetime.utcnow()
        
        if 'published_at' in data:
            announcement.published_at = datetime.strptime(data['published_at'], '%Y-%m-%d %H:%M:%S')
        
        if 'expires_at' in data:
            announcement.expires_at = datetime.strptime(data['expires_at'], '%Y-%m-%d %H:%M:%S')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Announcement updated successfully',
            'announcement': announcement.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@announcement_bp.route('/announcements/<int:announcement_id>', methods=['DELETE'])
@jwt_required()
def delete_announcement(announcement_id):
    """删除公告通知"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.PROPERTY_STAFF, UserRole.ADMIN]:
            return jsonify({'error': 'Only property staff can delete announcements'}), 403
        
        announcement = Announcement.query.get(announcement_id)
        if not announcement:
            return jsonify({'error': 'Announcement not found'}), 404
        
        db.session.delete(announcement)
        db.session.commit()
        
        return jsonify({'message': 'Announcement deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@announcement_bp.route('/announcements/statistics', methods=['GET'])
@jwt_required()
def get_announcement_statistics():
    """获取公告统计信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.PROPERTY_STAFF, UserRole.ADMIN]:
            return jsonify({'error': 'Only property staff can view statistics'}), 403
        
        # 基础统计
        total_announcements = Announcement.query.count()
        published_announcements = Announcement.query.filter_by(is_published=True).count()
        unpublished_announcements = Announcement.query.filter_by(is_published=False).count()
        
        # 按类型统计
        announcement_types = db.session.query(
            Announcement.announcement_type,
            db.func.count(Announcement.id).label('count')
        ).group_by(Announcement.announcement_type).all()
        
        # 按优先级统计
        priority_stats = db.session.query(
            Announcement.priority,
            db.func.count(Announcement.id).label('count')
        ).group_by(Announcement.priority).all()
        
        return jsonify({
            'total_announcements': total_announcements,
            'published_announcements': published_announcements,
            'unpublished_announcements': unpublished_announcements,
            'announcement_types': [{'type': at[0], 'count': at[1]} for at in announcement_types],
            'priority_stats': [{'priority': ps[0], 'count': ps[1]} for ps in priority_stats]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500