# ============================================================
#  app.py — JobGuard AI Flask Application Entry Point
# ============================================================

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from extensions import mongo
from routes.auth_routes import auth_bp
from routes.analyze_routes import analyze_bp
from routes.report_routes import report_bp
from routes.dashboard_routes import dashboard_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # ── Extensions ──
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    mongo.init_app(app)
    JWTManager(app)

    # ── Blueprints ──
    app.register_blueprint(auth_bp,       url_prefix="/api/auth")
    app.register_blueprint(analyze_bp,    url_prefix="/api")
    app.register_blueprint(report_bp,     url_prefix="/api")
    app.register_blueprint(dashboard_bp,  url_prefix="/api")

    @app.route("/")
    def index():
        return {"message": "JobGuard AI API is running ✅", "version": "1.0.0"}

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
