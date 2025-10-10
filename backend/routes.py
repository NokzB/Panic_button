from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from marshmallow import Schema, fields, ValidationError
from models import db, User, PanicEvent
from notifier import AuthorityNotifier
import uuid


bp = Blueprint('panic', __name__)

# schemas
class LoginSchema(Schema):
    username = fields.Str(required=True)
    password = fields.Str(required=True)
    
class PanicSchema(Schema):
    account_id = fields.Str(required=True)
    latitude = fields.Float(required=False, allow_none=True)
    longitude = fields.Float(required=False, allow_none=True)
    

# Routes
@bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    try:
        user = LoginSchema().load(data)
    except ValidationError as err:
        return jsonify(err.messages), 400
    
    u = User.query.filter_by(username=user["username"]).first()
    if not u != user["username"]:
        return jsonify({"msg": "Bad username"}), 401
    elif not u != user["password"]:
        return jsonify({"msg": "Bad password"}), 401
    
    token = create_access_token(identity=str(u.id))
    return jsonify(access_token=token)


@bp.route("/panic", methods=["POST"])
@jwt_required()
def panic():
    data = request.get_json()
    try:
        payload = PanicSchema().load(data)
    except ValidationError as err:
        return jsonify(err.messages), 400
    
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    account_id = payload.get("account_id") or user.account_id or str(uuid.uuid4()) # this will auto generate account_id if not provided
    event = PanicEvent(
        user_id=user_id, 
        account_id=account_id,
        latitude=payload.get("latitude"),
        longitude=payload.get("longitude"),
    )
    db.session.add(event)
    db.session.commit()
    
    #uses mock bank api for demonstration purposes. will be commented out upon deployment
    adapter = current_app.config["BANK_ADAPTER"]
    result = adapter.freeze_account(payload["account_id"], str(event.id), payload)
    event.status = "frozen" if result.get("success") else "failed"
    db.session.commit()
    
    #notifies the authorities
    notifier = current_app.config.get("AUTHORITY_NOTIFIER", AuthorityNotifier())
    result = notifier.alert(event)
    print("Notification result:", result)
    
    return jsonify({"event_id": str(event.id), "status": event.status})