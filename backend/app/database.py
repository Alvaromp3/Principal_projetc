"""MongoDB database connection and helpers."""
import os
from typing import Optional
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection

_client: Optional[MongoClient] = None
_db: Optional[Database] = None


def get_db() -> Database:
    """Get MongoDB database instance."""
    global _db
    if _db is None:
        mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/appdb")
        client = MongoClient(mongodb_uri)
        # Extract database name from URI or use default
        db_name = mongodb_uri.split("/")[-1].split("?")[0] if "/" in mongodb_uri else "appdb"
        _db = client[db_name]
    return _db


def get_collection(name: str) -> Collection:
    """Get a MongoDB collection by name."""
    return get_db()[name]


def init_db():
    """Initialize database connection."""
    get_db()
    # Create indexes
    users = get_collection("users")
    users.create_index("auth0_sub", unique=True)
    
    score_events = get_collection("score_events")
    score_events.create_index("auth0_sub")
    score_events.create_index("created_at")
    
    scenarios = get_collection("scenarios")
    scenarios.create_index("scenario_id", unique=True)
