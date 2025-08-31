# backend/models/guide.py
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base
from datetime import datetime

class Guide(Base):
    __tablename__ = "guides"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    bio = Column(Text)
    languages = Column(String(200))  # e.g., "English,Hindi,French"
    rating = Column(Float, default=0.0)
    total_bookings = Column(Integer, default=0)
    is_verified = Column(Boolean, default=False)
    hourly_rate = Column(Float, default=500.0)  # ₹500 per hour default
    profile_image_url = Column(String(500))
    years_of_experience = Column(Integer, default=1)
    specialities = Column(Text)  # e.g., "Fort Tours, Wildlife, Cultural Heritage"
    availability_schedule = Column(Text)  # JSON string for availability slots
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="guide")
    bookings = relationship("Booking", back_populates="guide")
    reviews = relationship("Review", back_populates="guide")

    def __repr__(self):
        return f"<Guide(id={self.id}, name='{self.name}', rating={self.rating})>"