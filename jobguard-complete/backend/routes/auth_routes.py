# ============================================================
#  routes/auth_routes.py — Register, Login, Logout
# ============================================================

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import mongo
from models.user_model import create_user, find_user_by_email
from utils.validators import validate_email, validate_password
from datetime import datetime

auth_bp = Blueprint("auth", __name__)


# ── POST /api/auth/register ──────────────────────────────────
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    name     = data.get("name", "").strip()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    # Validation
    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    if not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400

    if not validate_password(password):
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    # Check if user already exists
    if find_user_by_email(email):
        return jsonify({"error": "Email already registered"}), 409

    # Hash password and create user
    hashed_pw = generate_password_hash(password)
    user_id   = create_user(name, email, hashed_pw)

    # Generate JWT token
    token = create_access_token(identity=str(user_id))

    return jsonify({
        "message": "Account created successfully",
        "token": token,
        "user": {"name": name, "email": email}
    }), 201


# ── POST /api/auth/login ─────────────────────────────────────
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = find_user_by_email(email)

    if not user or not check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    # Update last login
    mongo.db.users.update_one(
        {"email": email},
        {"$set": {"last_login": datetime.utcnow()}}
    )

    token = create_access_token(identity=str(user["_id"]))

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {
            "name":  user["name"],
            "email": user["email"],
            "role":  user.get("role", "user")
        }
    }), 200


# ── GET /api/auth/me ─────────────────────────────────────────
@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    from bson import ObjectId
    user = mongo.db.users.find_one({"_id": ObjectId(user_id)}, {"password": 0})

    if not user:
        return jsonify({"error": "User not found"}), 404

    user["_id"] = str(user["_id"])
    return jsonify(user), 200
