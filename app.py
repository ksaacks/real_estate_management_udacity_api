import os
from flask import Flask, redirect, url_for, jsonify, request, abort
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from datetime import date
from dotenv import load_dotenv

from auth import AuthError, requires_auth

load_dotenv()

app = Flask(__name__)
CORS(app)
db = SQLAlchemy()
migrate = Migrate()

def setup_db(app, database_path=None):
    database_path = database_path or os.getenv('SQLALCHEMY_DATABASE_URI')
    if database_path and database_path.startswith('postgres://'):
        database_path = database_path.replace('postgres://', 'postgresql://', 1)

    app.config['SQLALCHEMY_DATABASE_URI'] = database_path
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    migrate.init_app(app, db)

# Only auto-bind to dev DB if not running under unittest
if 'UNITTEST_RUNNING' not in os.environ:
    setup_db(app)

from models import Landlord, Property, Tenant, Lease

# Helper function to ensure date variables are correctly formatted
def validate_date(value):
    if not isinstance(value,str) or not value.strip():
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


@app.route('/')
def index():
    return redirect(url_for('get_landlords_all'))


# Landlord Enpoints

@app.route('/landlords', methods=['GET'])
@requires_auth('get:landlords')
def get_landlords_all(payload):
    landlords = Landlord.query.all()
    formatted_landlords = [landlord.format() for landlord in landlords]    
    return jsonify({
        'success': True,
        'landlords': formatted_landlords,
        'total_landlords': len(landlords)
    }), 200

@app.route('/landlords/<int:landlord_id>', methods=['GET'])
@requires_auth('get:landlord')
def get_landlord(payload, landlord_id):
    landlord = Landlord.query.filter(Landlord.id == landlord_id).one_or_none()
    if not landlord:
        abort(404)

    formatted_landlord = landlord.format()
    return jsonify({
        'success': True,
        'landlord': formatted_landlord,
    }), 200

@app.route('/landlords', methods=['POST'])
@requires_auth('post:landlord')
def create_landlord(payload):
    body = request.get_json(silent=True)
    if not body:
        abort(400)

    # Validate landlord name is correct data type and strip any trailing spaces
    name = body.get('name', None)
    if not name or not isinstance(name, str) or not name.strip():
        abort(400)

    # Check uniqueness after stripping any trailing spaces
    sanitised_name = name.strip()
    existing_landlord = Landlord.query.filter(Landlord.name.ilike(sanitised_name)).one_or_none()
    if existing_landlord:
        abort(409)

    # Try insert sanitised name
    try:
        new_landlord = Landlord(name=sanitised_name)
        new_landlord.insert()

        return jsonify({
            'success': True,
            'landlord': new_landlord.format()
        }), 201

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)

@app.route('/landlords/<int:landlord_id>', methods=['PATCH'])
@requires_auth('patch:landlord')
def update_landlord(payload, landlord_id):
    landlord = Landlord.query.filter(Landlord.id == landlord_id).one_or_none()
    if not landlord:
        abort(404)

    body = request.get_json(silent=True)
    if not body:
        abort(400)

    # Validate landlord name is correct data type and strip any trailing spaces
    new_name = body.get('name', None)
    if new_name is not None:
        if not isinstance(new_name, str) or not new_name.strip():
            abort(400)
        sanitised_new_name = new_name.strip()
    else:
        sanitised_new_name = landlord.name

    # Check uniqueness after stripping any trailing spaces
    existing_landlord = Landlord.query.filter(
        Landlord.name.ilike(sanitised_new_name),
        Landlord.id != landlord_id
    ).one_or_none()
    if existing_landlord:
        abort(409)

    # Try update sanitised name
    try:
        landlord.name = sanitised_new_name
        landlord.update()

        return jsonify({
            'success': True,
            'landlord': landlord.format()
        }), 200

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)

@app.route('/landlords/<int:landlord_id>', methods=['DELETE'])
@requires_auth('delete:landlord')
def delete_landlord(payload, landlord_id):
    landlord = Landlord.query.filter(Landlord.id == landlord_id).one_or_none()
    if not landlord:
        abort(404)

    try:
        formatted_landlord = landlord.format()
        landlord.delete()

        return jsonify({
            'success': True,
            'deleted': landlord_id,
            'landlord_removed': formatted_landlord
        }), 200

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)


# Property Endpoints

@app.route('/properties', methods=['GET'])
@requires_auth('get:properties')
def get_properties_all(payload):
    properties = Property.query.all()
    formatted_properties = [property.format() for property in properties]
    return jsonify({
        'success': True,
        'properties': formatted_properties,
        'total_properties': len(properties)
    }), 200

@app.route('/properties/<int:property_id>', methods=['GET'])
@requires_auth('get:property')
def get_property(payload, property_id):
    target_property = Property.query.filter(Property.id == property_id).one_or_none()
    if not target_property:
        abort(404)

    formatted_property = target_property.format()
    return jsonify({
        'success': True,
        'property': formatted_property,
    }), 200

@app.route('/properties', methods=['POST'])
@requires_auth('post:property')
def create_property(payload):
    body = request.get_json(silent=True)
    if not body:
        abort(400)

    name = body.get('name', None)
    address = body.get('address', None)
    landlord_id = body.get('landlord_id', None)

    # Validate property fields are correct data types and strip any trailing spaces
    if (
        not name or not isinstance(name, str) or not name.strip()
        or not address or not isinstance(address, str) or not address.strip()
        or not landlord_id or not isinstance(landlord_id, int) or isinstance(landlord_id, bool)
    ):
        abort(400)

    sanitised_name = name.strip()
    sanitised_address = address.strip()

    # Check uniqueness after stripping any trailing spaces
    existing_property = Property.query.filter(Property.name.ilike(sanitised_name)).one_or_none()
    if existing_property:
        abort(409)

    # Try insert sanitised name and address and link to landlord
    try:
        new_property = Property(
            name=sanitised_name,
            address=sanitised_address,
            landlord_id=landlord_id
        )
        new_property.insert()

        return jsonify({
            'success': True,
            'property': new_property.format()
        }), 201

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)

@app.route('/properties/<int:property_id>', methods=['PATCH'])
@requires_auth('patch:property')
def update_property(payload, property_id):
    target_property = Property.query.filter(Property.id == property_id).one_or_none()
    if not target_property:
        abort(404)

    body = request.get_json(silent=True)
    if not body:
        abort(400)

    # Validate property name is correct data type and strip any trailing spaces
    new_name = body.get('name', None)
    if new_name is not None:
        if not isinstance(new_name, str) or not new_name.strip():
            abort(400)
        sanitised_new_name = new_name.strip()
    else:
        sanitised_new_name = target_property.name

    # Validate property address is correct data type and strip any trailing spaces
    new_address = body.get('address', None)
    if new_address is not None:
        if not isinstance(new_address, str) or not new_address.strip():
            abort(400)
        sanitised_new_address = new_address.strip()
    else:
        sanitised_new_address = target_property.address

    new_landlord_id = body.get('landlord_id', None)
    if new_landlord_id is not None:
        if not isinstance(new_landlord_id, int) or isinstance(new_landlord_id, bool):
            abort(400)
    else:
        new_landlord_id = target_property.landlord_id

    # Check uniqueness by ensuring changed property name doesn't match an existing property
    # ...while enabling other field changes (e.g. property address) to itself
    existing_property = Property.query.filter(
        Property.name.ilike(sanitised_new_name),
        Property.id != property_id
    ).one_or_none()
    if existing_property:
        abort(409)

    # Try update sanitised fields
    try:
        target_property.name = sanitised_new_name
        target_property.address = sanitised_new_address
        target_property.landlord_id = new_landlord_id
        target_property.update()

        return jsonify({
            'success': True,
            'property': target_property.format()
        }), 200

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)

@app.route('/properties/<int:property_id>', methods=['DELETE'])
@requires_auth('delete:property')
def delete_property(payload, property_id):
    target_property = Property.query.filter(Property.id == property_id).one_or_none()
    if not target_property:
        abort(404)

    try:
        formatted_property = target_property.format()
        target_property.delete()

        return jsonify({
            'success': True,
            'deleted': property_id,
            'property_removed': formatted_property
        }), 200

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)


# Tenant Endpoints

@app.route('/tenants', methods=['GET'])
@requires_auth('get:tenants')
def get_tenants_all(payload):
    tenants = Tenant.query.all()
    formatted_tenants = [tenant.format() for tenant in tenants]
    return jsonify({
        'success': True,
        'tenants': formatted_tenants,
        'total_tenants': len(tenants)
    }), 200

@app.route('/tenants/<int:tenant_id>', methods=['GET'])
@requires_auth('get:tenant')
def get_tenant(payload, tenant_id):
    tenant = Tenant.query.filter(Tenant.id == tenant_id).one_or_none()
    if not tenant:
        abort(404)

    formatted_tenant = tenant.format()
    return jsonify({
        'success': True,
        'tenant': formatted_tenant,
    }), 200

@app.route('/tenants', methods=['POST'])
@requires_auth('post:tenant')
def create_tenant(payload):
    body = request.get_json(silent=True)
    if not body:
        abort(400)

    # Validate tenant name is correct data type and strip any trailing spaces
    name = body.get('name', None)
    if not name or not isinstance(name, str) or not name.strip():
        abort(400)    

    # Check uniqueness after stripping any trailing spaces
    sanitised_name = name.strip()
    existing_tenant = Tenant.query.filter(Tenant.name.ilike(sanitised_name)).one_or_none()
    if existing_tenant:
        abort(409)

    # Try insert sanitised name
    try:
        new_tenant = Tenant(name=sanitised_name)
        new_tenant.insert()

        return jsonify({
            'success': True,
            'tenant': new_tenant.format()
        }), 201

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)

@app.route('/tenants/<int:tenant_id>', methods=['PATCH'])
@requires_auth('patch:tenant')
def update_tenant(payload, tenant_id):
    tenant = Tenant.query.filter(Tenant.id == tenant_id).one_or_none()
    if not tenant:
        abort(404)

    body = request.get_json(silent=True)
    if not body:
        abort(400)

    # Validate tenant name is correct data type and strip any trailing spaces
    new_name = body.get('name', None)
    if new_name is not None:
        if not isinstance(new_name, str) or not new_name.strip():
            abort(400)
        sanitised_new_name = new_name.strip()
    else:
        sanitised_new_name = tenant.name

    # Check uniqueness by ensuring changed tenant name doesn't match an existing tenant    
    existing_tenant = Tenant.query.filter(
        Tenant.name.ilike(sanitised_new_name),
        Tenant.id != tenant_id
    ).one_or_none()
    if existing_tenant:
        abort(409)

    # Try update sanitised name
    try:
        tenant.name = sanitised_new_name        
        tenant.update()

        return jsonify({
            'success': True,
            'tenant': tenant.format()
        }), 200

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)

@app.route('/tenants/<int:tenant_id>', methods=['DELETE'])
@requires_auth('delete:tenant')
def delete_tenant(payload, tenant_id):
    tenant = Tenant.query.filter(Tenant.id == tenant_id).one_or_none()
    if not tenant:
        abort(404)

    try:
        formatted_tenant = tenant.format()
        tenant.delete()

        return jsonify({
            'success': True,
            'deleted': tenant_id,
            'tenant_removed': formatted_tenant
        }), 200

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)


# Lease Endpoints

@app.route('/leases', methods=['GET'])
@requires_auth('get:leases')
def get_leases_all(payload):
    leases = Lease.query.all()
    formatted_leases = [lease.format() for lease in leases]
    return jsonify({
        'success': True,
        'leases': formatted_leases,
        'total_leases': len(leases)
    }), 200

@app.route('/leases/<int:lease_id>', methods=['GET'])
@requires_auth('get:lease')
def get_lease(payload, lease_id):
    lease = Lease.query.filter(Lease.id == lease_id).one_or_none()
    if not lease:
        abort(404)

    formatted_lease = lease.format()
    return jsonify({
        'success': True,
        'lease': formatted_lease,
    }), 200

@app.route('/leases', methods=['POST'])
@requires_auth('post:lease')
def create_lease(payload):    
    body = request.get_json(silent=True)
    if not body:
        abort(400)

    description = body.get('description', None)
    start_date = body.get('start_date', None)
    end_date = body.get('end_date', None)
    property_id = body.get('property_id', None)
    tenant_id = body.get('tenant_id', None)

    # Validate lease fields are correct data types
    validated_start_date = validate_date(start_date)
    if (
        not description or not isinstance(description, str) or not description.strip()
        or not validated_start_date
        or not isinstance(property_id, int) or isinstance(property_id, bool)
        or not isinstance(tenant_id, int) or isinstance(tenant_id, bool)
    ):
        abort(400)

    # Validate lease end date is correct data type and not earlier than lease start date
    validated_end_date = None
    if end_date is not None:
        validated_end_date = validate_date(end_date)
        if not validated_end_date or validated_end_date < validated_start_date:
            abort(400)

    sanitised_description = description.strip()    

    # Check property, tenant and lease start date combination is unique
    existing_lease = Lease.query.filter(
        Lease.start_date == validated_start_date,        
        Lease.property_id == property_id,
        Lease.tenant_id == tenant_id
    ).first()
    if existing_lease:
        abort(409)

    # Try insert sanitised fields
    try:
        new_lease = Lease(
            description=sanitised_description,
            start_date=validated_start_date,
            end_date=validated_end_date,
            property_id=property_id,
            tenant_id=tenant_id
        )
        new_lease.insert()

        return jsonify({
            'success': True,
            'lease': new_lease.format()
        }), 201

    except HTTPException:
        raise
    except Exception:        
        db.session.rollback()
        abort(422)

@app.route('/leases/<int:lease_id>', methods=['PATCH'])
@requires_auth('patch:lease')
def update_lease(payload, lease_id):
    lease = Lease.query.filter(Lease.id == lease_id).one_or_none()
    if not lease:
        abort(404)

    body = request.get_json(silent=True)
    if not body:
        abort(400)

    # Validate lease description is correct data type and strip any trailing spaces
    new_description = body.get('description', None)
    if new_description is not None:
        if not isinstance(new_description, str) or not new_description.strip():
            abort(400)
        sanitised_new_description = new_description.strip()
    else:
        sanitised_new_description = lease.description

    # Validate lease start date exists and is correct data type
    new_start_date = body.get('start_date', None)
    if new_start_date is not None:
        validated_new_start_date = validate_date(new_start_date)
        if not validated_new_start_date:
            abort(400)        
    else:
        validated_new_start_date = lease.start_date

    # Validate lease end date is correct data type or is set to None
    if 'end_date' in body:
        new_end_date = body.get('end_date', None)
        if new_end_date is None or new_end_date == "":
            validated_new_end_date = None
        else:
            validated_new_end_date = validate_date(new_end_date)
            if not validated_new_end_date:
                abort(400)
    else:
        validated_new_end_date = lease.end_date

    # Validate lease end date is not earlier than lease start date
    if validated_new_end_date and validated_new_end_date < validated_new_start_date:
        abort(400)

    # Validate lease is linked to a valid property id
    new_property_id = body.get('property_id', None)
    if new_property_id is not None:
        if not isinstance(new_property_id, int) or isinstance(new_property_id, bool):
            abort(400)
    else:
        new_property_id = lease.property_id

    # Validate lease is linked to a valid tenant id
    new_tenant_id = body.get('tenant_id', None)
    if new_tenant_id is not None:
        if not isinstance(new_tenant_id, int) or isinstance(new_tenant_id, bool):
            abort(400)
    else:
        new_tenant_id = lease.tenant_id

    # Check uniqueness by ensuring changed lease fields doesn't match an existing lease
    # ...while enabling other field changes (e.g. lease end date) to itself
    existing_lease = Lease.query.filter(
        Lease.start_date == validated_new_start_date,
        Lease.property_id == new_property_id,
        Lease.tenant_id == new_tenant_id,
        Lease.id != lease_id
    ).one_or_none()
    if existing_lease:
        abort(409)

    # Try update sanitised fields
    try:
        lease.description = sanitised_new_description
        lease.start_date = validated_new_start_date
        lease.end_date = validated_new_end_date
        lease.property_id = new_property_id
        lease.tenant_id = new_tenant_id
        lease.update()

        return jsonify({
            'success': True,
            'lease': lease.format()
        }), 200

    except HTTPException:
        raise
    except Exception:        
        db.session.rollback()
        abort(422)

@app.route('/leases/<int:lease_id>', methods=['DELETE'])
@requires_auth('delete:lease')
def delete_lease(payload, lease_id):
    lease = Lease.query.filter(Lease.id == lease_id).one_or_none()
    if not lease:
        abort(404)

    try:
        formatted_lease = lease.format()
        lease.delete()

        return jsonify({
            'success': True,
            'deleted': lease_id,
            'lease_removed': formatted_lease
        }), 200

    except HTTPException:
        raise
    except Exception:
        db.session.rollback()
        abort(422)


# Error Handling

@app.errorhandler(AuthError)
def handle_auth_error(error):
    return jsonify({
        "success": False,
        "error": error.status_code,
        "message": error.error['description']
    }), error.status_code

@app.errorhandler(400)
def bad_request(error):
    return jsonify({
        "success": False,
        "error": 400,
        "message": "bad request"
    }), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": 404,
        "message": "resource not found"
    }), 404

@app.errorhandler(409)
def conflict(error):
    return jsonify({
        "success": False,
        "error": 409,
        "message": "duplicate resource exists"
    }), 409

@app.errorhandler(422)
def unprocessable(error):
    return jsonify({
        "success": False,
        "error": 422,
        "message": "unprocessable"
    }), 422

@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "success": False,
        "error": 500,
        "message": "unexpected server error"
    }), 500
