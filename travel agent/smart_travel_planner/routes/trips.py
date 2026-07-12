"""
Trip routes — create, view, edit, delete trips + itinerary + PDF download.
"""
import json
import io
from datetime import datetime

from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, jsonify, send_file, abort,
)
from flask_login import login_required, current_user

from extensions import db
from models import Trip, Itinerary, ChatMessage
from utils.watsonx_ai import generate_itinerary, generate_travel_tips
from utils.weather import get_weather
from utils.pdf_generator import generate_pdf_report

trips_bp = Blueprint("trips", __name__)


@trips_bp.route("/planner")
def planner():
    """Trip planning form."""
    return render_template("planner.html")


@trips_bp.route("/trips/create", methods=["POST"])
@login_required
def create_trip():
    """Handle trip planner form submission."""
    try:
        start_date = request.form.get("start_date", "")
        end_date = request.form.get("end_date", "")
        origin = request.form.get("origin", "").strip()
        destination = request.form.get("destination", "").strip()

        if not all([origin, destination, start_date, end_date]):
            flash("Please fill in all required fields.", "danger")
            return redirect(url_for("trips.planner"))

        # Parse duration
        try:
            sd = datetime.strptime(start_date, "%Y-%m-%d").date()
            ed = datetime.strptime(end_date, "%Y-%m-%d").date()
            if ed < sd:
                flash("End date must be after start date.", "danger")
                return redirect(url_for("trips.planner"))
            days = max((ed - sd).days, 1)
        except ValueError:
            flash("Invalid date format.", "danger")
            return redirect(url_for("trips.planner"))

        interests = request.form.getlist("interests")
        budget_str = request.form.get("budget", "0").replace(",", "")
        try:
            budget = float(budget_str)
        except ValueError:
            budget = 0.0

        trip_name = f"{destination} Adventure" if not request.form.get("trip_name") else request.form.get("trip_name")

        trip = Trip(
            user_id=current_user.id,
            trip_name=trip_name,
            origin=origin,
            destination=destination,
            start_date=start_date,
            end_date=end_date,
            num_travelers=int(request.form.get("num_travelers", 1)),
            budget=budget,
            currency=request.form.get("currency", "USD"),
            transport_type=request.form.get("transport_type", ""),
            accommodation_type=request.form.get("accommodation_type", ""),
            interests=", ".join(interests),
            status="upcoming",
        )
        db.session.add(trip)
        db.session.commit()

        # Generate AI itinerary
        trip_data = {
            "destination": destination,
            "origin": origin,
            "duration_days": days,
            "budget": budget,
            "currency": trip.currency,
            "num_travelers": trip.num_travelers,
            "transport_type": trip.transport_type,
            "accommodation_type": trip.accommodation_type,
            "interests": interests,
        }

        ai_result = generate_itinerary(trip_data)
        weather = get_weather(destination, start_date, end_date)

        bd = ai_result.get("budget_breakdown", {})
        if isinstance(bd, dict):
            bd_json = json.dumps(bd)
        else:
            bd_json = "{}"

        itinerary = Itinerary(
            trip_id=trip.id,
            full_itinerary=ai_result.get("itinerary", ""),
            attractions=ai_result.get("attractions", ""),
            restaurants=ai_result.get("restaurants", ""),
            hotels=ai_result.get("hotels", ""),
            transport_tips=ai_result.get("transport_tips", ""),
            travel_tips=ai_result.get("travel_tips", ""),
            packing_list=ai_result.get("packing_list", ""),
            safety_info=ai_result.get("safety_info", ""),
            weather_info=json.dumps(weather),
            budget_breakdown=bd_json,
        )
        db.session.add(itinerary)
        db.session.commit()

        flash("Your AI itinerary has been generated!", "success")
        return redirect(url_for("trips.view_trip", trip_id=trip.id))

    except Exception as exc:
        db.session.rollback()
        flash(f"Error creating trip: {exc}", "danger")
        return redirect(url_for("trips.planner"))


@trips_bp.route("/trips/<int:trip_id>")
@login_required
def view_trip(trip_id: int):
    """View a trip's full AI-generated itinerary."""
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    itinerary = Itinerary.query.filter_by(trip_id=trip.id).first()

    # Parse stored JSON fields
    weather = {}
    budget_breakdown = {}

    if itinerary:
        try:
            weather = json.loads(itinerary.weather_info or "{}")
        except (json.JSONDecodeError, TypeError):
            weather = {}
        try:
            budget_breakdown = json.loads(itinerary.budget_breakdown or "{}")
        except (json.JSONDecodeError, TypeError):
            budget_breakdown = {}

    recent_chats = (
        ChatMessage.query
        .filter_by(user_id=current_user.id, trip_id=trip.id)
        .order_by(ChatMessage.timestamp.desc())
        .limit(20)
        .all()
    )
    recent_chats.reverse()

    return render_template(
        "itinerary.html",
        trip=trip,
        itinerary=itinerary,
        weather=weather,
        budget_breakdown=budget_breakdown,
        recent_chats=recent_chats,
    )


@trips_bp.route("/trips/<int:trip_id>/toggle-favorite", methods=["POST"])
@login_required
def toggle_favorite(trip_id: int):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    trip.is_favorite = not trip.is_favorite
    db.session.commit()
    return jsonify({"is_favorite": trip.is_favorite})


@trips_bp.route("/trips/<int:trip_id>/delete", methods=["POST"])
@login_required
def delete_trip(trip_id: int):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    db.session.delete(trip)
    db.session.commit()
    flash("Trip deleted.", "info")
    return redirect(url_for("main.dashboard"))


@trips_bp.route("/trips/<int:trip_id>/pdf")
@login_required
def download_pdf(trip_id: int):
    """Download trip itinerary as PDF."""
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    itinerary = Itinerary.query.filter_by(trip_id=trip.id).first()

    pdf_bytes = generate_pdf_report(trip, itinerary)
    if not pdf_bytes:
        flash("PDF generation failed. Please ensure reportlab is installed.", "danger")
        return redirect(url_for("trips.view_trip", trip_id=trip.id))

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"{trip.trip_name.replace(' ', '_')}_Itinerary.pdf",
    )


@trips_bp.route("/chat")
@login_required
def chat():
    """AI chat assistant page."""
    trips = Trip.query.filter_by(user_id=current_user.id).order_by(Trip.created_at.desc()).limit(5).all()
    recent_msgs = (
        ChatMessage.query
        .filter_by(user_id=current_user.id)
        .order_by(ChatMessage.timestamp.desc())
        .limit(30)
        .all()
    )
    recent_msgs.reverse()
    return render_template("chat.html", trips=trips, recent_msgs=recent_msgs)


@trips_bp.route("/packing/<int:trip_id>")
@login_required
def packing(trip_id: int):
    """Packing assistant page."""
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    itinerary = Itinerary.query.filter_by(trip_id=trip.id).first()
    packing_list = []
    if itinerary and itinerary.packing_list:
        packing_list = [l for l in itinerary.packing_list.split("\n") if l.strip()]
    return render_template("packing.html", trip=trip, packing_list=packing_list)
