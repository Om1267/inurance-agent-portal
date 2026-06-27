"""
MongoDB database connection and collection registry.
"""
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.database import Database
from utils.logger import get_logger
import os

logger = get_logger("insurance.db")

_client: MongoClient = None
_db: Database = None


def get_db() -> Database:
    """Get the MongoDB database instance (singleton)."""
    global _client, _db
    if _db is None:
        mongo_uri = os.getenv("MONGO_URI")
        db_name = os.getenv("MONGO_DB_NAME", "insurance_portal")
        if not mongo_uri:
            raise ValueError("MONGO_URI environment variable is not set")
        _client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        _db = _client[db_name]
        logger.info(f"Connected to MongoDB database: {db_name}")
    return _db


def create_indexes():
    """Create all required MongoDB indexes for performance and uniqueness."""
    db = get_db()
    logger.info("Creating MongoDB indexes...")

    # Users
    db.users.create_index([("email", ASCENDING)], unique=True, background=True)
    db.users.create_index([("role", ASCENDING)], background=True)
    db.users.create_index([("is_active", ASCENDING)], background=True)

    # Policies
    db.policies.create_index([("policy_no", ASCENDING)], unique=True, background=True)
    db.policies.create_index([("company", ASCENDING)], background=True)
    db.policies.create_index([("end_date", ASCENDING)], background=True)
    db.policies.create_index([("proposer.contact.email", ASCENDING)], background=True)
    db.policies.create_index([("proposer.contact.phone", ASCENDING)], background=True)
    db.policies.create_index([("deleted_at", ASCENDING)], background=True)
    db.policies.create_index([
        ("policy_no", ASCENDING),
        ("company", ASCENDING),
        ("end_date", ASCENDING),
    ], background=True)

    # Customers
    db.customers.create_index([("email", ASCENDING)], unique=True, background=True)
    db.customers.create_index([("phone", ASCENDING)], background=True)
    db.customers.create_index([("aadhaar", ASCENDING)], background=True)
    db.customers.create_index([("customer_id", ASCENDING)], unique=True, background=True)

    # Claims
    db.claims.create_index([("claim_id", ASCENDING)], unique=True, background=True)
    db.claims.create_index([("policy_no", ASCENDING)], background=True)
    db.claims.create_index([("status", ASCENDING)], background=True)

    # Notifications
    db.notifications.create_index([("user_id", ASCENDING)], background=True)
    db.notifications.create_index([("is_read", ASCENDING)], background=True)

    # Audit Logs
    db.audit_logs.create_index([("timestamp", DESCENDING)], background=True)
    db.audit_logs.create_index([("user_id", ASCENDING)], background=True)
    db.audit_logs.create_index([("action", ASCENDING)], background=True)

    # OTP
    db.otps.create_index([("email", ASCENDING)], background=True)
    db.otps.create_index([("expires_at", ASCENDING)], expireAfterSeconds=0, background=True)

    logger.info("MongoDB indexes created successfully")


def close_db():
    """Close the MongoDB connection."""
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
        logger.info("MongoDB connection closed")
