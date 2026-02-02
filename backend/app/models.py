"""Data models and helper functions."""
from datetime import datetime
from typing import Dict, Any, Optional
from pymongo.collection import Collection
from app.database import get_collection


def calculate_score(difficulty: int, time_limit_seconds: int, completion_time_seconds: float) -> int:
    """
    Calculate score based on scenario difficulty and completion time.
    
    Formula:
    - base = difficulty * 100
    - time_bonus = max(0, time_limit_seconds - completion_time_seconds) * 2
    - score_delta = base + time_bonus
    
    Args:
        difficulty: Scenario difficulty (1-10)
        time_limit_seconds: Maximum allowed time
        completion_time_seconds: Actual completion time
        
    Returns:
        Calculated score delta
    """
    base = difficulty * 100
    time_bonus = max(0, time_limit_seconds - completion_time_seconds) * 2
    score_delta = int(base + time_bonus)
    return score_delta


def get_or_create_user(auth0_sub: str, user_info: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get existing user or create new user from Auth0 token claims.
    
    Args:
        auth0_sub: Auth0 user ID (sub claim)
        user_info: User info from token (name, email, picture)
        
    Returns:
        User document
    """
    users = get_collection("users")
    
    # Try to find existing user
    user = users.find_one({"auth0_sub": auth0_sub})
    
    if user:
        # Update last login
        users.update_one(
            {"auth0_sub": auth0_sub},
            {"$set": {"last_login_at": datetime.utcnow()}}
        )
        user["last_login_at"] = datetime.utcnow()
        return user
    
    # Create new user
    new_user = {
        "auth0_sub": auth0_sub,
        "name": user_info.get("name", ""),
        "email": user_info.get("email", ""),
        "picture": user_info.get("picture", ""),
        "created_at": datetime.utcnow(),
        "last_login_at": datetime.utcnow(),
        "total_score": 0,
        "games_played": 0
    }
    
    users.insert_one(new_user)
    new_user["_id"] = str(new_user["_id"])
    return new_user


def update_user_score(auth0_sub: str, score_delta: int) -> Dict[str, Any]:
    """
    Atomically update user's total score and games played.
    
    Args:
        auth0_sub: Auth0 user ID
        score_delta: Score to add
        
    Returns:
        Updated user document
    """
    users = get_collection("users")
    
    result = users.find_one_and_update(
        {"auth0_sub": auth0_sub},
        {
            "$inc": {
                "total_score": score_delta,
                "games_played": 1
            }
        },
        return_document=True
    )
    
    if not result:
        raise ValueError(f"User not found: {auth0_sub}")
    
    # Convert ObjectId to string for JSON serialization
    result["_id"] = str(result["_id"])
    return result


def create_score_event(auth0_sub: str, scenario_id: str, score_delta: int, metadata: Optional[Dict[str, Any]] = None) -> str:
    """
    Create a score event record.
    
    Args:
        auth0_sub: Auth0 user ID
        scenario_id: Scenario identifier
        score_delta: Score earned
        metadata: Optional metadata (e.g., completion_time_seconds)
        
    Returns:
        Event ID
    """
    score_events = get_collection("score_events")
    
    event = {
        "auth0_sub": auth0_sub,
        "scenario_id": scenario_id,
        "score_delta": score_delta,
        "created_at": datetime.utcnow(),
        "metadata": metadata or {}
    }
    
    result = score_events.insert_one(event)
    return str(result.inserted_id)


def get_scenario(scenario_id: str) -> Optional[Dict[str, Any]]:
    """Get scenario by ID."""
    scenarios = get_collection("scenarios")
    scenario = scenarios.find_one({"scenario_id": scenario_id})
    if scenario:
        scenario["_id"] = str(scenario["_id"])
    return scenario


def seed_scenarios():
    """Seed sample scenarios if collection is empty."""
    scenarios = get_collection("scenarios")
    
    if scenarios.count_documents({}) > 0:
        return  # Already seeded
    
    sample_scenarios = [
        {
            "scenario_id": "scenario-001",
            "title": "Basic Security Awareness",
            "difficulty": 3,
            "time_limit_seconds": 300,
            "prompt": "Identify the security risks in this email. Look for phishing indicators, suspicious links, and social engineering tactics.",
            "created_at": datetime.utcnow()
        },
        {
            "scenario_id": "scenario-002",
            "title": "Network Configuration Challenge",
            "difficulty": 5,
            "time_limit_seconds": 600,
            "prompt": "Configure a secure network firewall. Set up proper rules to allow only necessary traffic while blocking potential threats.",
            "created_at": datetime.utcnow()
        },
        {
            "scenario_id": "scenario-003",
            "title": "Incident Response Simulation",
            "difficulty": 7,
            "time_limit_seconds": 900,
            "prompt": "A security incident has been detected. Analyze the logs, identify the attack vector, and recommend containment steps.",
            "created_at": datetime.utcnow()
        },
        {
            "scenario_id": "scenario-004",
            "title": "Data Encryption Exercise",
            "difficulty": 4,
            "time_limit_seconds": 450,
            "prompt": "Implement proper encryption for sensitive data. Choose appropriate algorithms and key management practices.",
            "created_at": datetime.utcnow()
        },
        {
            "scenario_id": "scenario-005",
            "title": "Advanced Threat Analysis",
            "difficulty": 9,
            "time_limit_seconds": 1200,
            "prompt": "Analyze a sophisticated multi-stage attack. Trace the attack chain, identify compromised systems, and develop a remediation plan.",
            "created_at": datetime.utcnow()
        }
    ]
    
    scenarios.insert_many(sample_scenarios)
    return len(sample_scenarios)
