# ============================================================
#  routes/report_routes.py — Scam Reporting System
# ============================================================

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import mongo
from datetime import datetime
from bson import ObjectId

report_bp = Blueprint("report", __name__)


# ── POST /api/report ─────────────────────────────────────────
@report_bp.route("/report", methods=["POST"])
@jwt_required()
def submit_report():
    """
    Submit a scam report for a job offer.

    Request body:
        {
            "scan_id":    "abc123",          (optional, if already analyzed)
            "text":       "job offer text",
            "source":     "whatsapp",
            "company":    "Fake Corp Pvt Ltd",
            "contact":    "9876543210",
            "notes":      "additional info"
        }
    """
    data    = request.get_json()
    user_id = get_jwt_identity()

    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "Job offer text is required"}), 400

    report_doc = {
        "user_id":    ObjectId(user_id),
        "scan_id":    data.get("scan_id"),
        "text":       text[:2000],
        "source":     data.get("source", "unknown"),
        "company":    data.get("company", ""),
        "contact":    data.get("contact", ""),
        "notes":      data.get("notes", ""),
        "status":     "pending",           # pending | reviewed | confirmed | rejected
        "created_at": datetime.utcnow(),
        "reviewed_at": None,
        "reviewed_by": None
    }

    report_id = mongo.db.reports.insert_one(report_doc).inserted_id

    # Mark the original scan as reported
    if data.get("scan_id"):
        try:
            mongo.db.scans.update_one(
                {"_id": ObjectId(data["scan_id"])},
                {"$set": {"reported": True}}
            )
        except Exception:
            pass

    return jsonify({
        "message":   "Report submitted. Thank you for helping the community!",
        "report_id": str(report_id)
    }), 201


# ── GET /api/reports ─────────────────────────────────────────
@report_bp.route("/reports", methods=["GET"])
@jwt_required()
def get_reports():
    """Get all community scam reports (admin view)."""
    status = request.args.get("status")        # filter by status
    limit  = int(request.args.get("limit", 50))

    query = {}
    if status:
        query["status"] = status

    cursor = (
        mongo.db.reports
        .find(query, {"text": 0})
        .sort("created_at", -1)
        .limit(limit)
    )

    reports = []
    for r in cursor:
        r["_id"]     = str(r["_id"])
        r["user_id"] = str(r["user_id"])
        reports.append(r)

    return jsonify({"reports": reports, "total": len(reports)}), 200


# ── PATCH /api/reports/<id>/review ───────────────────────────
@report_bp.route("/reports/<report_id>/review", methods=["PATCH"])
@jwt_required()
def review_report(report_id):
    """Admin: update the status of a report."""
    data   = request.get_json()
    status = data.get("status")

    if status not in ("reviewed", "confirmed", "rejected"):
        return jsonify({"error": "Invalid status"}), 400

    mongo.db.reports.update_one(
        {"_id": ObjectId(report_id)},
        {"$set": {
            "status":      status,
            "reviewed_at": datetime.utcnow(),
            "reviewed_by": get_jwt_identity()
        }}
    )

    return jsonify({"message": f"Report marked as {status}"}), 200
