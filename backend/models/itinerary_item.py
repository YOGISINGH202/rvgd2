# backend/models/itinerary_item.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Text, Float, Time, String
from sqlalchemy.orm import relationship
from config.database import Base
from datetime import datetime

class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    id = Column(Integer, primary_key=True, index=True)
    itinerary_id = Column(Integer, ForeignKey("itineraries.id"), nullable=False)
    poi_id = Column(Integer, ForeignKey("pois.id"), nullable=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    day_number = Column(Integer, nullable=False)  # Day 1, Day 2, etc.
    order = Column(Integer, nullable=False)  # Position in day
    start_time = Column(Time)
    end_time = Column(Time)
    estimated_cost = Column(Float, default=0.0)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    itinerary = relationship("Itinerary", back_populates="items")
    poi = relationship("PointOfInterest")
    event = relationship("Event")

    def __repr__(self):
        return f"<ItineraryItem(id={self.id}, title='{self.title}', day={self.day_number})>"
