"""User endpoints."""
from flask import Blueprint, jsonify, g
from app.auth import requires_auth
from app.models import get_or_create_user

bp = Blueprint("user", __name__)


@bp.route("/me", methods=["GET"])
@requires_auth
def get_me():
    """Get current user, creating if doesn't exist."""
    auth0_sub = g.auth0_sub
    user_info = {
        "name": g.user.get("name", ""),
        "email": g.user.get("email", ""),
        "picture": g.user.get("picture", "")
    }
    
    user = get_or_create_user(auth0_sub, user_info)
    
    # Convert ObjectId to string if present
    if "_id" in user and not isinstance(user["_id"], str):
        user["_id"] = str(user["_id"])
    
    return jsonify(user)
