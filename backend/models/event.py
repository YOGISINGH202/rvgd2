# backend/models/event.py
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base
from datetime import datetime

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    location = Column(String, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    category = Column(String)  # e.g., "Festival", "Cultural", "Historical"
    organizer = Column(String)
    contact_info = Column(String)
    ticket_price = Column(Float)
    max_attendees = Column(Integer)
    current_attendees = Column(Integer, default=0)
    is_free = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    image_url = Column(String)
    created_by = Column(Integer, ForeignKey("users.id"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    creator = relationship("User", back_populates="created_events")
    event_attendees = relationship("EventAttendance", back_populates="event")
    event_reviews = relationship("EventReview", back_populates="event")

class EventAttendance(Base):
    __tablename__ = "event_attendances"
    
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    attendance_status = Column(String, default="registered")  # registered, attended, cancelled
    registration_date = Column(DateTime, default=datetime.utcnow)
    special_requirements = Column(Text)
    
    # Relationships
    event = relationship("Event", back_populates="event_attendees")
    user = relationship("User", back_populates="attended_events")

class EventReview(Base):
    __tablename__ = "event_reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rating = Column(Integer)  # 1-5 stars
    review_text = Column(Text)
    is_verified = Column(Boolean, default=False)  # Verified attendance
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    event = relationship("Event", back_populates="event_reviews")
    user = relationship("User", back_populates="event_reviews_given")
