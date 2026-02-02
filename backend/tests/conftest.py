"""Pytest configuration and fixtures."""
import pytest
from unittest.mock import Mock, patch
from app import create_app


@pytest.fixture
def app():
    """Create Flask app for testing."""
    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def mock_mongo():
    """Mock MongoDB collections."""
    with patch("app.database.get_collection") as mock_get_collection:
        collections = {}
        
        def get_collection(name):
            if name not in collections:
                collections[name] = Mock()
            return collections[name]
        
        mock_get_collection.side_effect = get_collection
        yield collections
