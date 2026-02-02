"""Scenario endpoints."""
from flask import Blueprint, jsonify
from app.auth import requires_auth
from app.models import seed_scenarios
from app.database import get_collection

bp = Blueprint("scenarios", __name__)


@bp.route("/scenarios", methods=["GET"])
@requires_auth
def get_scenarios():
    """Get all available scenarios, seeding if empty."""
    # Seed scenarios if collection is empty
    seed_scenarios()
    
    scenarios = get_collection("scenarios")
    all_scenarios = list(scenarios.find({}))
    
    # Convert ObjectIds to strings
    for scenario in all_scenarios:
        scenario["_id"] = str(scenario["_id"])
    
    return jsonify(all_scenarios)
