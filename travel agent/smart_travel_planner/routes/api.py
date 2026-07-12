"""
API routes — JSON endpoints for AJAX calls (chat, tips, weather).
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import Trip, Itinerary, ChatMessage
from utils.watsonx_ai import chat_with_ai, generate_travel_tips
from utils.weather import get_weather

api_bp = Blueprint("api", __name__)


@api_bp.route("/chat", methods=["POST"])
@login_required
def api_chat():
    """Handle AI chat messages."""
    data = request.get_json(force=True, silent=True) or {}
    user_message = (data.get("message") or "").strip()
    trip_id = data.get("trip_id")

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    context = {}
    trip = None
    if trip_id:
        trip = Trip.query.filter_by(id=int(trip_id), user_id=current_user.id).first()
        if trip:
            context = {
                "destination": trip.destination,
                "origin": trip.origin,
                "budget": trip.budget,
                "interests": trip.interests_list(),
            }

    # Save user message
    user_msg = ChatMessage(
        user_id=current_user.id,
        trip_id=trip.id if trip else None,
        role="user",
        content=user_message,
    )
    db.session.add(user_msg)

    # Get AI response
    ai_response = chat_with_ai(user_message, context)

    # Save AI response
    ai_msg = ChatMessage(
        user_id=current_user.id,
        trip_id=trip.id if trip else None,
        role="assistant",
        content=ai_response,
    )
    db.session.add(ai_msg)
    db.session.commit()

    return jsonify({
        "response": ai_response,
        "timestamp": ai_msg.timestamp.strftime("%H:%M"),
    })


@api_bp.route("/tips/<destination>")
@login_required
def api_tips(destination: str):
    """Get AI travel tips for a destination."""
    tips = generate_travel_tips(destination)
    return jsonify({"tips": tips, "destination": destination})


@api_bp.route("/weather", methods=["GET"])
def api_weather():
    """Get weather for destination and dates."""
    dest = request.args.get("destination", "")
    start = request.args.get("start_date", "")
    end = request.args.get("end_date", "")
    if not dest:
        return jsonify({"error": "destination required"}), 400
    weather = get_weather(dest, start, end)
    return jsonify(weather)


@api_bp.route("/trips/<int:trip_id>/status", methods=["POST"])
@login_required
def update_status(trip_id: int):
    """Update trip status."""
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    data = request.get_json(force=True, silent=True) or {}
    new_status = data.get("status", trip.status)
    if new_status in ("upcoming", "ongoing", "completed"):
        trip.status = new_status
        db.session.commit()
    return jsonify({"status": trip.status})


@api_bp.route("/health")
def health():
    return jsonify({"status": "ok", "app": "Smart Travel Planner AI"})
