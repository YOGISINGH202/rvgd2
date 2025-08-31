# backend/models/booking.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Boolean, Float, Text
from sqlalchemy.orm import relationship
from config.database import Base
from datetime import datetime

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    guide_id = Column(Integer, ForeignKey("guides.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    duration_hours = Column(Float, default=1.0)
    status = Column(String(20), default="pending")  # pending, confirmed, canceled, completed, rejected
    payment_status = Column(String(20), default="pending")  # pending, paid, failed, refunded
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR")
    notes = Column(Text)
    meeting_point = Column(String(200))  # GPS coordinates or address
    cancellation_reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    guide = relationship("Guide", foreign_keys=[guide_id], back_populates="bookings")
    client = relationship("User", foreign_keys=[user_id], back_populates="bookings_as_client")
    messages = relationship("Message", back_populates="booking")
    
    def __repr__(self):
        return f"<Booking(id={self.id}, guide_id={self.guide_id}, status='{self.status}')>"