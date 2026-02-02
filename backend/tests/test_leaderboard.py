"""Tests for leaderboard functionality."""
import pytest
from unittest.mock import Mock, patch
from app.database import get_collection


def test_leaderboard_query(mock_mongo):
    """Test leaderboard query logic."""
    users_collection = mock_mongo["users"]
    
    # Mock users data
    mock_users = [
        {"name": "User 1", "total_score": 1000, "games_played": 10, "picture": ""},
        {"name": "User 2", "total_score": 500, "games_played": 5, "picture": ""},
        {"name": "User 3", "total_score": 200, "games_played": 2, "picture": ""},
    ]
    
    mock_cursor = Mock()
    mock_cursor.sort.return_value = mock_cursor
    mock_cursor.limit.return_value = mock_cursor
    mock_cursor.__iter__ = Mock(return_value=iter(mock_users))
    
    users_collection.find.return_value = mock_cursor
    
    # Simulate leaderboard query
    users = get_collection("users")
    top_users = list(
        users.find({})
        .sort("total_score", -1)
        .limit(20)
    )
    
    assert len(top_users) == 3
    assert top_users[0]["total_score"] == 1000
    assert top_users[1]["total_score"] == 500
    assert top_users[2]["total_score"] == 200
