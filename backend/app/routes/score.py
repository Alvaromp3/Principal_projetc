"""Score submission endpoint."""
from flask import Blueprint, jsonify, request, g
from app.auth import requires_auth
from app.rate_limit import rate_limit
from app.models import (
    get_scenario,
    calculate_score,
    update_user_score,
    create_score_event
)

bp = Blueprint("score", __name__)


@bp.route("/score", methods=["POST"])
@requires_auth
@rate_limit
def submit_score():
    """Submit scenario completion and calculate score."""
    data = request.get_json()
    
    # Validate input
    if not data:
        return jsonify({"error": "Bad request", "message": "Request body required"}), 400
    
    scenario_id = data.get("scenario_id")
    completion_time_seconds = data.get("completion_time_seconds")
    
    if not scenario_id:
        return jsonify({"error": "Bad request", "message": "scenario_id is required"}), 400
    
    if completion_time_seconds is None:
        return jsonify({"error": "Bad request", "message": "completion_time_seconds is required"}), 400
    
    try:
        completion_time_seconds = float(completion_time_seconds)
        if completion_time_seconds < 0:
            return jsonify({"error": "Bad request", "message": "completion_time_seconds must be non-negative"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "Bad request", "message": "completion_time_seconds must be a number"}), 400
    
    # Get scenario
    scenario = get_scenario(scenario_id)
    if not scenario:
        return jsonify({"error": "Not found", "message": f"Scenario {scenario_id} not found"}), 404
    
    # Calculate score server-side
    difficulty = scenario.get("difficulty", 1)
    time_limit_seconds = scenario.get("time_limit_seconds", 300)
    score_delta = calculate_score(difficulty, time_limit_seconds, completion_time_seconds)
    
    # Update user score atomically
    auth0_sub = g.auth0_sub
    updated_user = update_user_score(auth0_sub, score_delta)
    
    # Create score event
    metadata = {
        "completion_time_seconds": completion_time_seconds,
        "client_answers": data.get("client_answers", {})
    }
    create_score_event(auth0_sub, scenario_id, score_delta, metadata)
    
    return jsonify({
        "score_delta": score_delta,
        "total_score": updated_user["total_score"]
    })
