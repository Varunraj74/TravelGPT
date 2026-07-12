"""
Flask-SQLAlchemy and Flask-Login extension singletons.
Imported by both app.py and models to avoid circular imports.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
