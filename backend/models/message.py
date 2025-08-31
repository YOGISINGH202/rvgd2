# backend/models/message.py
from sqlalchemy import Column, Integer, ForeignKey, Text, DateTime, Boolean, String
from sqlalchemy.orm import relationship
from config.database import Base
from datetime import datetime

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=True)  # Link to booking if related
    content = Column(Text, nullable=False)
    read_status = Column(Boolean, default=False)
    message_type = Column(String(20), default="text")  # text, image, location
    media_url = Column(String(500))  # For images/attachments
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_messages")
    booking = relationship("Booking", back_populates="messages")

    def __repr__(self):
        return f"<Message(id={self.id}, sender={self.sender_id}, receiver={self.receiver_id})>"