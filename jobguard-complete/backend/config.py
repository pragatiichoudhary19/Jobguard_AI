# ============================================================
#  config.py — App Configuration
# ============================================================

import os
from datetime import timedelta

class Config:
    # ── Flask ──
    SECRET_KEY = os.environ.get("SECRET_KEY", "jobguard-secret-key-change-in-production")
    DEBUG = os.environ.get("DEBUG", "True") == "True"

    # ── MongoDB ──
    MONGO_URI = os.environ.get(
        "MONGO_URI",
        "mongodb://localhost:27017/jobguard_db"
    )

    # ── JWT ──
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-secret-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # ── CORS ──
    CORS_HEADERS = "Content-Type"
