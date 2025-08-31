# backend/models/leaderboard.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime
from config.database import Base
from datetime import datetime

class Leaderboard(Base):
    __tablename__ = "leaderboard"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    total_points = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "total_points": self.total_points,
            "streak_days": self.streak_days,
            "last_updated": self.last_updated.isoformat()
        }