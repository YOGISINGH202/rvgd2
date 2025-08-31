# backend/models/gem_post.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Integer as IntColumn
from sqlalchemy.orm import relationship
from config.database import Base
from datetime import datetime

class GemPost(Base):
    __tablename__ = "gem_posts"

    id = Column(Integer, primary_key=True, index=True)
    gem_id = Column(Integer, ForeignKey("gems.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    caption = Column(Text)
    image_url = Column(String(500))  # S3 URL for post image
    votes = Column(IntColumn, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    gem = relationship("Gem", back_populates="posts")
    user = relationship("User", back_populates="gem_posts")
    comments = relationship("PostComment", back_populates="post")
