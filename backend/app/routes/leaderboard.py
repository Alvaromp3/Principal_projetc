"""Leaderboard endpoint."""
from flask import Blueprint, jsonify, request
from app.auth import requires_auth
from app.database import get_collection

bp = Blueprint("leaderboard", __name__)


@bp.route("/leaderboard", methods=["GET"])
@requires_auth
def get_leaderboard():
    """Get top users by total score."""
    limit = request.args.get("limit", 20, type=int)
    limit = min(max(1, limit), 100)  # Clamp between 1 and 100
    
    users = get_collection("users")
    
    # Get top users sorted by total_score descending
    top_users = list(
        users.find({})
        .sort("total_score", -1)
        .limit(limit)
    )
    
    # Format response with rank
    result = []
    for idx, user in enumerate(top_users, start=1):
        result.append({
            "rank": idx,
            "name": user.get("name", "Anonymous"),
            "picture": user.get("picture", ""),
            "total_score": user.get("total_score", 0),
            "games_played": user.get("games_played", 0)
        })
    
    return jsonify(result)
