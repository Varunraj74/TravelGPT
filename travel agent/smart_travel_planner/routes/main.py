"""
Main routes — home, dashboard, static pages.
"""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models import Trip, ChatMessage
from extensions import db

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    trips = Trip.query.filter_by(user_id=current_user.id).order_by(Trip.created_at.desc()).all()

    upcoming = [t for t in trips if t.status == "upcoming"]
    completed = [t for t in trips if t.status == "completed"]
    favorites = [t for t in trips if t.is_favorite]

    # Aggregate budget
    total_budget = sum(t.budget for t in trips if t.budget)

    return render_template(
        "dashboard.html",
        trips=trips,
        upcoming=upcoming,
        completed=completed,
        favorites=favorites,
        total_budget=total_budget,
    )


@main_bp.route("/about")
def about():
    return render_template("about.html")
