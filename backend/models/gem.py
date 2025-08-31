# backend/models/gem.py (update existing file)
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from config.database import Base
from datetime import datetime
from typing import Optional

class Gem(Base):
    __tablename__ = "gems"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    image_url = Column(String(500))  # S3 URL or other storage URL
    latitude = Column(Float)         # Enhanced precision for location
    longitude = Column(Float)        # Enhanced precision for location
    address = Column(String(500))    # Human-readable address
    category = Column(String(100))   # Type of gem (food, view, history, etc.)
    votes = Column(Integer, default=0)
    status = Column(Enum("pending", "verified", "rejected", name="gem_status"), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship with User model
    user = relationship("User", back_populates="gems")
    # Relationship with Posts
    posts = relationship("GemPost", back_populates="gem")