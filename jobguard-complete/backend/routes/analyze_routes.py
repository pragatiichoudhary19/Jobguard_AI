# ============================================================
#  routes/analyze_routes.py — Scam Detection API
# ============================================================

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import mongo
from ml.scam_detector import ScamDetector
from datetime import datetime
from bson import ObjectId

analyze_bp  = Blueprint("analyze", __name__)
detector    = ScamDetector()


# ── POST /api/analyze ────────────────────────────────────────
@analyze_bp.route("/analyze", methods=["POST"])
@jwt_required()
def analyze():
    """
    Analyze a job offer text for scam indicators.

    Request body:
        { "text": "paste job offer here..." }

    Response:
        {
            "score":   82,
            "level":  "HIGH",
            "reasons": [...],
            "tone":    {...},
            "safe_jobs": [...]
        }
    """
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "Job offer text is required"}), 400

    if len(text) < 10:
        return jsonify({"error": "Text is too short to analyze"}), 400

    # ── Run AI analysis ──
    result = detector.analyze(text)

    # ── Save scan history to MongoDB ──
    user_id = get_jwt_identity()
    scan_doc = {
        "user_id":    ObjectId(user_id),
        "text":       text[:1000],          # store first 1000 chars
        "score":      result["score"],
        "level":      result["level"],
        "reasons":    result["reasons"],
        "tone":       result["tone"],
        "source":     data.get("source", "unknown"),   # whatsapp / email / etc.
        "created_at": datetime.utcnow(),
        "reported":   False
    }
    scan_id = mongo.db.scans.insert_one(scan_doc).inserted_id

    result["scan_id"] = str(scan_id)
    return jsonify(result), 200


# ── GET /api/history ─────────────────────────────────────────
@analyze_bp.route("/history", methods=["GET"])
@jwt_required()
def get_history():
    """Return the last 20 scans for the logged-in user."""
    user_id = get_jwt_identity()
    page    = int(request.args.get("page", 1))
    limit   = int(request.args.get("limit", 20))
    skip    = (page - 1) * limit

    cursor = (
        mongo.db.scans
        .find({"user_id": ObjectId(user_id)}, {"text": 0})
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    scans = []
    for scan in cursor:
        scan["_id"]     = str(scan["_id"])
        scan["user_id"] = str(scan["user_id"])
        scans.append(scan)

    total = mongo.db.scans.count_documents({"user_id": ObjectId(user_id)})

    return jsonify({"scans": scans, "total": total, "page": page}), 200
