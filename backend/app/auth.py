"""Auth0 JWT verification and authentication decorator."""
import os
import functools
from typing import Optional, Dict, Any
from flask import request, g, jsonify
import jwt
from jwt import PyJWKClient
import logging

logger = logging.getLogger(__name__)

# Cache for JWKS client
_jwks_client: Optional[PyJWKClient] = None


def get_jwks_client() -> PyJWKClient:
    """Get or create JWKS client for Auth0."""
    global _jwks_client
    if _jwks_client is None:
        auth0_domain = os.getenv("AUTH0_DOMAIN")
        if not auth0_domain:
            raise ValueError("AUTH0_DOMAIN environment variable is required")
        jwks_url = f"https://{auth0_domain}/.well-known/jwks.json"
        _jwks_client = PyJWKClient(jwks_url)
    return _jwks_client


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify Auth0 JWT token and return decoded payload.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded token payload if valid, None otherwise
    """
    try:
        auth0_domain = os.getenv("AUTH0_DOMAIN")
        auth0_audience = os.getenv("AUTH0_AUDIENCE")
        auth0_issuer = os.getenv("AUTH0_ISSUER", f"https://{auth0_domain}/")
        
        if not auth0_domain or not auth0_audience:
            logger.error("AUTH0_DOMAIN and AUTH0_AUDIENCE must be set")
            return None
        
        # Get signing key from JWKS
        jwks_client = get_jwks_client()
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        
        # Verify and decode token
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=auth0_audience,
            issuer=auth0_issuer,
        )
        
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("Token has expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning(f"Invalid token: {e}")
        return None
    except Exception as e:
        logger.error(f"Error verifying token: {e}")
        return None


def get_token_from_request() -> Optional[str]:
    """Extract JWT token from Authorization header."""
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    
    # Expect "Bearer <token>"
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    
    return parts[1]


def requires_auth(f):
    """Decorator to require authentication for a route."""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        token = get_token_from_request()
        if not token:
            return jsonify({"error": "Unauthorized", "message": "No token provided"}), 401
        
        payload = verify_token(token)
        if not payload:
            return jsonify({"error": "Unauthorized", "message": "Invalid or expired token"}), 401
        
        # Store user info in Flask g for use in route handlers
        g.user = payload
        g.auth0_sub = payload.get("sub")
        
        if not g.auth0_sub:
            return jsonify({"error": "Unauthorized", "message": "Token missing user identifier"}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function
