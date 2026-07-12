"""
Itinerary model — stores the AI-generated travel plan for a trip.
"""
from datetime import datetime
from extensions import db


class Itinerary(db.Model):
    """AI-generated itinerary attached to a trip."""

    __tablename__ = "itineraries"

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=False)

    # AI content
    full_itinerary = db.Column(db.Text, default="")
    attractions = db.Column(db.Text, default="")
    restaurants = db.Column(db.Text, default="")
    hotels = db.Column(db.Text, default="")
    transport_tips = db.Column(db.Text, default="")
    travel_tips = db.Column(db.Text, default="")
    packing_list = db.Column(db.Text, default="")
    safety_info = db.Column(db.Text, default="")
    weather_info = db.Column(db.Text, default="")

    # Budget breakdown (JSON string)
    budget_breakdown = db.Column(db.Text, default="{}")

    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Itinerary trip_id={self.trip_id}>"
