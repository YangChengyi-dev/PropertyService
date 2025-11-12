from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Owner, Property, Vehicle, User, UserRole
from datetime import datetime

owner_bp = Blueprint('owner', __name__)

@owner_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_owner_profile():
    """获取业主详细信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER:
            return jsonify({'error': 'Owner not found'}), 404
        
        if not user.owner_info:
            return jsonify({'error': 'Owner information not found'}), 404
        
        owner_data = user.owner_info.to_dict()
        owner_data['user'] = user.to_dict()
        
        # 获取房产信息
        properties = user.owner_info.properties.all()
        owner_data['properties'] = [prop.to_dict() for prop in properties]
        
        # 获取车辆信息
        vehicles = user.owner_info.vehicles.all()
        owner_data['vehicles'] = [vehicle.to_dict() for vehicle in vehicles]
        
        return jsonify(owner_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@owner_bp.route('/properties', methods=['GET'])
@jwt_required()
def get_properties():
    """获取业主的房产列表"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER or not user.owner_info:
            return jsonify({'error': 'Owner not found'}), 404
        
        properties = user.owner_info.properties.all()
        return jsonify({
            'properties': [prop.to_dict() for prop in properties]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@owner_bp.route('/properties', methods=['POST'])
@jwt_required()
def add_property():
    """添加房产信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER or not user.owner_info:
            return jsonify({'error': 'Owner not found'}), 404
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['property_number', 'building', 'unit', 'floor', 'room_number', 'area', 'property_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # 检查房产编号是否已存在
        existing_property = Property.query.filter_by(property_number=data['property_number']).first()
        if existing_property:
            return jsonify({'error': 'Property number already exists'}), 400
        
        # 创建房产信息
        property_obj = Property(
            owner_id=user.owner_info.id,
            property_number=data['property_number'],
            building=data['building'],
            unit=data['unit'],
            floor=data['floor'],
            room_number=data['room_number'],
            area=float(data['area']),
            property_type=data['property_type'],
            purchase_date=datetime.strptime(data['purchase_date'], '%Y-%m-%d').date() if data.get('purchase_date') else None,
            is_occupied=data.get('is_occupied', True)
        )
        
        db.session.add(property_obj)
        db.session.commit()
        
        return jsonify({
            'message': 'Property added successfully',
            'property': property_obj.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@owner_bp.route('/properties/<int:property_id>', methods=['PUT'])
@jwt_required()
def update_property(property_id):
    """更新房产信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER or not user.owner_info:
            return jsonify({'error': 'Owner not found'}), 404
        
        property_obj = Property.query.get(property_id)
        if not property_obj or property_obj.owner_id != user.owner_info.id:
            return jsonify({'error': 'Property not found or unauthorized'}), 404
        
        data = request.get_json()
        
        # 更新字段
        if 'building' in data:
            property_obj.building = data['building']
        if 'unit' in data:
            property_obj.unit = data['unit']
        if 'floor' in data:
            property_obj.floor = data['floor']
        if 'room_number' in data:
            property_obj.room_number = data['room_number']
        if 'area' in data:
            property_obj.area = float(data['area'])
        if 'property_type' in data:
            property_obj.property_type = data['property_type']
        if 'purchase_date' in data:
            property_obj.purchase_date = datetime.strptime(data['purchase_date'], '%Y-%m-%d').date()
        if 'is_occupied' in data:
            property_obj.is_occupied = data['is_occupied']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Property updated successfully',
            'property': property_obj.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@owner_bp.route('/vehicles', methods=['GET'])
@jwt_required()
def get_vehicles():
    """获取业主的车辆列表"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER or not user.owner_info:
            return jsonify({'error': 'Owner not found'}), 404
        
        vehicles = user.owner_info.vehicles.all()
        return jsonify({
            'vehicles': [vehicle.to_dict() for vehicle in vehicles]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@owner_bp.route('/vehicles', methods=['POST'])
@jwt_required()
def add_vehicle():
    """添加车辆信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER or not user.owner_info:
            return jsonify({'error': 'Owner not found'}), 404
        
        data = request.get_json()
        
        # 验证必填字段
        if not data.get('plate_number'):
            return jsonify({'error': 'Plate number is required'}), 400
        
        # 检查车牌号是否已存在
        existing_vehicle = Vehicle.query.filter_by(plate_number=data['plate_number']).first()
        if existing_vehicle:
            return jsonify({'error': 'Vehicle plate number already exists'}), 400
        
        # 创建车辆信息
        vehicle = Vehicle(
            owner_id=user.owner_info.id,
            plate_number=data['plate_number'],
            brand=data.get('brand'),
            model=data.get('model'),
            color=data.get('color'),
            parking_space=data.get('parking_space'),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(vehicle)
        db.session.commit()
        
        return jsonify({
            'message': 'Vehicle added successfully',
            'vehicle': vehicle.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@owner_bp.route('/vehicles/<int:vehicle_id>', methods=['PUT'])
@jwt_required()
def update_vehicle(vehicle_id):
    """更新车辆信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER or not user.owner_info:
            return jsonify({'error': 'Owner not found'}), 404
        
        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle or vehicle.owner_id != user.owner_info.id:
            return jsonify({'error': 'Vehicle not found or unauthorized'}), 404
        
        data = request.get_json()
        
        # 更新字段
        if 'brand' in data:
            vehicle.brand = data['brand']
        if 'model' in data:
            vehicle.model = data['model']
        if 'color' in data:
            vehicle.color = data['color']
        if 'parking_space' in data:
            vehicle.parking_space = data['parking_space']
        if 'is_active' in data:
            vehicle.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Vehicle updated successfully',
            'vehicle': vehicle.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@owner_bp.route('/vehicles/<int:vehicle_id>', methods=['DELETE'])
@jwt_required()
def delete_vehicle(vehicle_id):
    """删除车辆信息"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.OWNER or not user.owner_info:
            return jsonify({'error': 'Owner not found'}), 404
        
        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle or vehicle.owner_id != user.owner_info.id:
            return jsonify({'error': 'Vehicle not found or unauthorized'}), 404
        
        db.session.delete(vehicle)
        db.session.commit()
        
        return jsonify({'message': 'Vehicle deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500