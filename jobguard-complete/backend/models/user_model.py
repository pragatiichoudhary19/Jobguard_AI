# ============================================================
#  models/user_model.py — User Database Operations
# ============================================================

from extensions import mongo
from datetime import datetime
from bson import ObjectId


def create_user(name: str, email: str, hashed_password: str) -> ObjectId:
    """Insert a new user into MongoDB and return their _id."""
    user_doc = {
        "name":       name,
        "email":      email,
        "password":   hashed_password,
        "role":       "user",            # "user" | "admin"
        "created_at": datetime.utcnow(),
        "last_login": None,
        "is_active":  True
    }
    result = mongo.db.users.insert_one(user_doc)
    return result.inserted_id


def find_user_by_email(email: str) -> dict | None:
    """Find a user document by email address."""
    return mongo.db.users.find_one({"email": email.lower()})


def find_user_by_id(user_id: str) -> dict | None:
    """Find a user document by _id string."""
    try:
        return mongo.db.users.find_one(
            {"_id": ObjectId(user_id)},
            {"password": 0}     # exclude password hash
        )
    except Exception:
        return None


def update_user(user_id: str, updates: dict) -> bool:
    """Update fields on a user document."""
    result = mongo.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": updates}
    )
    return result.modified_count > 0
