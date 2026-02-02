"""Tests for authentication."""
import pytest
from unittest.mock import patch, Mock
from app.auth import verify_token, requires_auth
from flask import Flask


def test_verify_token_valid(mock_mongo):
    """Test token verification with valid token."""
    with patch("app.auth.get_jwks_client") as mock_jwks:
        mock_signing_key = Mock()
        mock_signing_key.key = "test-key"
        mock_jwks_client = Mock()
        mock_jwks_client.get_signing_key_from_jwt.return_value = mock_signing_key
        
        mock_jwks.return_value = mock_jwks_client
        
        with patch("jwt.decode") as mock_decode:
            mock_decode.return_value = {
                "sub": "auth0|123",
                "name": "Test User",
                "email": "test@example.com"
            }
            
            result = verify_token("valid-token")
            assert result is not None
            assert result["sub"] == "auth0|123"


def test_verify_token_invalid():
    """Test token verification with invalid token."""
    with patch("app.auth.get_jwks_client") as mock_jwks:
        mock_jwks_client = Mock()
        mock_jwks_client.get_signing_key_from_jwt.side_effect = Exception("Invalid token")
        mock_jwks.return_value = mock_jwks_client
        
        result = verify_token("invalid-token")
        assert result is None


def test_requires_auth_decorator(client):
    """Test @requires_auth decorator."""
    from flask import jsonify
    
    @client.application.route("/test-protected")
    @requires_auth
    def protected_route():
        from flask import g
        return jsonify({"user": g.auth0_sub})
    
    # Test without token
    response = client.get("/test-protected")
    assert response.status_code == 401
    
    # Test with invalid token
    response = client.get(
        "/test-protected",
        headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401
