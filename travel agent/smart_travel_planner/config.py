"""
Application configuration classes.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _database_url() -> str:
    """
    Return a SQLAlchemy-compatible database URL.

    - In production the DATABASE_URL env var is expected (PostgreSQL on Render/Railway).
    - Render/Heroku historically returned 'postgres://' which SQLAlchemy 2.x rejects;
      we patch it to 'postgresql://'.
    - Falls back to SQLite for local development.
    """
    url = os.environ.get("DATABASE_URL", "")
    if url:
        # SQLAlchemy 2.x requires 'postgresql://' not 'postgres://'
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        return url
    # Local dev: write into the project's database/ folder
    return f"sqlite:///{BASE_DIR / 'database' / 'travel_planner.db'}"


class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production-use-a-long-random-string")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

    # IBM watsonx.ai
    WATSONX_API_KEY = os.environ.get("WATSONX_API_KEY", "")
    WATSONX_PROJECT_ID = os.environ.get("WATSONX_PROJECT_ID", "")
    WATSONX_URL = os.environ.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    WATSONX_MODEL_ID = os.environ.get("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # Disable CSRF only if you have a custom AJAX CSRF strategy; keep True otherwise.
    WTF_CSRF_ENABLED = True


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
