"""
Trip model for storing user travel plans.
"""
from datetime import datetime
from extensions import db


class Trip(db.Model):
    """A planned trip with all travel preferences."""

    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # Trip basics
    trip_name = db.Column(db.String(200), nullable=False)
    origin = db.Column(db.String(150), nullable=False)
    destination = db.Column(db.String(150), nullable=False)
    start_date = db.Column(db.String(20), nullable=False)
    end_date = db.Column(db.String(20), nullable=False)
    num_travelers = db.Column(db.Integer, default=1)

    # Preferences
    budget = db.Column(db.Float, default=0)
    currency = db.Column(db.String(10), default="USD")
    transport_type = db.Column(db.String(80), default="")
    accommodation_type = db.Column(db.String(80), default="")
    interests = db.Column(db.Text, default="")  # comma-separated

    # Status & metadata
    is_favorite = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(30), default="upcoming")  # upcoming / ongoing / completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    itineraries = db.relationship("Itinerary", backref="trip", lazy=True, cascade="all, delete-orphan")

    def interests_list(self) -> list:
        return [i.strip() for i in self.interests.split(",") if i.strip()]

    def duration_days(self) -> int:
        try:
            from datetime import date
            start = datetime.strptime(self.start_date, "%Y-%m-%d").date()
            end = datetime.strptime(self.end_date, "%Y-%m-%d").date()
            return max((end - start).days, 1)
        except Exception:
            return 1

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "trip_name": self.trip_name,
            "origin": self.origin,
            "destination": self.destination,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "num_travelers": self.num_travelers,
            "budget": self.budget,
            "currency": self.currency,
            "transport_type": self.transport_type,
            "accommodation_type": self.accommodation_type,
            "interests": self.interests_list(),
            "is_favorite": self.is_favorite,
            "status": self.status,
        }

    def __repr__(self) -> str:
        return f"<Trip {self.trip_name}>"
