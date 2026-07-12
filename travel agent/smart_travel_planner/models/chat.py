"""
ChatMessage model — stores AI chat conversation history.
"""
from datetime import datetime
from extensions import db


class ChatMessage(db.Model):
    """Single message in an AI chat session."""

    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=True)

    role = db.Column(db.String(20), nullable=False)   # "user" or "assistant"
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.strftime("%H:%M"),
        }

    def __repr__(self) -> str:
        return f"<ChatMessage {self.role} at {self.timestamp}>"
