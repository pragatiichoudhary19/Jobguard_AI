# ============================================================
#  routes/dashboard_routes.py — Admin Dashboard Stats
# ============================================================

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from extensions import mongo
from datetime import datetime, timedelta

dashboard_bp = Blueprint("dashboard", __name__)


# ── GET /api/dashboard/stats ─────────────────────────────────
@dashboard_bp.route("/dashboard/stats", methods=["GET"])
@jwt_required()
def get_stats():
    """Return overall platform statistics."""
    db = mongo.db

    total_scans   = db.scans.count_documents({})
    high_risk     = db.scans.count_documents({"level": "HIGH"})
    medium_risk   = db.scans.count_documents({"level": "MEDIUM"})
    low_risk      = db.scans.count_documents({"level": "LOW"})
    total_reports = db.reports.count_documents({})
    total_users   = db.users.count_documents({})

    # ── Weekly scan counts (last 7 days) ──
    weekly = []
    for i in range(6, -1, -1):
        day_start = datetime.utcnow().replace(hour=0, minute=0, second=0) - timedelta(days=i)
        day_end   = day_start + timedelta(days=1)
        count     = db.scans.count_documents({
            "created_at": {"$gte": day_start, "$lt": day_end}
        })
        weekly.append({
            "day":   day_start.strftime("%a"),
            "date":  day_start.strftime("%Y-%m-%d"),
            "count": count
        })

    # ── Top scam sources ──
    pipeline = [
        {"$group": {"_id": "$source", "count": {"$sum": 1}}},
        {"$sort":  {"count": -1}},
        {"$limit": 5}
    ]
    sources = [{"source": r["_id"], "count": r["count"]}
               for r in db.scans.aggregate(pipeline)]

    return jsonify({
        "total_scans":   total_scans,
        "high_risk":     high_risk,
        "medium_risk":   medium_risk,
        "low_risk":      low_risk,
        "total_reports": total_reports,
        "total_users":   total_users,
        "scam_rate":     round((high_risk / total_scans * 100), 1) if total_scans else 0,
        "weekly":        weekly,
        "top_sources":   sources
    }), 200


# ── GET /api/dashboard/recent ────────────────────────────────
@dashboard_bp.route("/dashboard/recent", methods=["GET"])
@jwt_required()
def get_recent():
    """Return the 10 most recent scans across all users (admin)."""
    cursor = (
        mongo.db.scans
        .find({}, {"text": 0})
        .sort("created_at", -1)
        .limit(10)
    )
    scans = []
    for s in cursor:
        s["_id"]     = str(s["_id"])
        s["user_id"] = str(s["user_id"])
        scans.append(s)

    return jsonify({"recent": scans}), 200
