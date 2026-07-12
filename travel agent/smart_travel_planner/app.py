"""
Smart Travel Planner AI — Flask Application Entry Point.

Powered by IBM watsonx.ai (Granite) + IBM watsonx Orchestrate.
"""
import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime, date, timedelta

# ── Ensure the project directory is on sys.path ───────────────────────────────
# Required when gunicorn is invoked from outside this folder (e.g. from the
# repo root on Render/Railway). All bare local imports (models, extensions,
# routes, utils) depend on this directory being importable.
_PROJECT_DIR = Path(__file__).resolve().parent
if str(_PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(_PROJECT_DIR))

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, jsonify, session, send_file, abort,
)
from flask_login import (
    login_user, logout_user, login_required, current_user,
)
from dotenv import load_dotenv

# ── Load environment variables ────────────────────────────────────────────────
load_dotenv()

# ── App factory ───────────────────────────────────────────────────────────────
from extensions import db, login_manager
from config import config_map

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


def create_app(env: str = "default") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_map[env])

    # Propagate watsonx env vars so utils can read them
    for key in ("WATSONX_API_KEY", "WATSONX_PROJECT_ID", "WATSONX_URL", "WATSONX_MODEL_ID"):
        if app.config.get(key):
            os.environ.setdefault(key, app.config[key])

    db.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "info"

    with app.app_context():
        from models import User, Trip, Itinerary, ChatMessage
        db.create_all()

    # Register blueprints
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.trips import trips_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(trips_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    return app


# ── Login manager user loader ─────────────────────────────────────────────────
@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))


# ── Application entry ─────────────────────────────────────────────────────────
# Map FLASK_ENV values to config_map keys.
# Render/Railway set FLASK_ENV=production; default to development locally.
_env = os.environ.get("FLASK_ENV", "development")
if _env not in ("development", "production"):
    _env = "development"
app = create_app(_env)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    logger.info("Starting Smart Travel Planner AI on port %d", port)
    app.run(host="0.0.0.0", port=port, debug=debug)
