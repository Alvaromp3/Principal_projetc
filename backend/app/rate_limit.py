"""In-memory rate limiting for score submissions."""
import time
from typing import Dict, List
from collections import defaultdict
from functools import wraps
from flask import g, jsonify

# Store timestamps per user: {auth0_sub: [timestamp1, timestamp2, ...]}
_rate_limit_store: Dict[str, List[float]] = defaultdict(list)

# Rate limit: 1 request per minute per user
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX_REQUESTS = 1


def _cleanup_old_entries(user_id: str, current_time: float):
    """Remove timestamps outside the rate limit window."""
    cutoff = current_time - RATE_LIMIT_WINDOW
    _rate_limit_store[user_id] = [
        ts for ts in _rate_limit_store[user_id] if ts > cutoff
    ]


def check_rate_limit(user_id: str) -> bool:
    """
    Check if user has exceeded rate limit.
    
    Args:
        user_id: Auth0 user ID (sub)
        
    Returns:
        True if within rate limit, False if exceeded
    """
    current_time = time.time()
    _cleanup_old_entries(user_id, current_time)
    
    count = len(_rate_limit_store[user_id])
    if count >= RATE_LIMIT_MAX_REQUESTS:
        return False
    
    # Record this request
    _rate_limit_store[user_id].append(current_time)
    return True


def rate_limit(f):
    """Decorator to rate limit a route (must be used after @requires_auth)."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not hasattr(g, 'auth0_sub'):
            return jsonify({"error": "Unauthorized", "message": "Authentication required"}), 401
        
        if not check_rate_limit(g.auth0_sub):
            return jsonify({
                "error": "Rate limit exceeded",
                "message": f"Maximum {RATE_LIMIT_MAX_REQUESTS} request(s) per {RATE_LIMIT_WINDOW} seconds"
            }), 429
        
        return f(*args, **kwargs)
    
    return decorated_function
