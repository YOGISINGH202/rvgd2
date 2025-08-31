# backend/services/chat_service.py
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from ..models.message import Message
from ..schemas.chat import MessageCreate, MessageUpdate

class ChatService:
    def __init__(self, db: Session):
        self.db = db

    def get_messages_between_users(self, user1_id: int, user2_id: int, limit: int = 50, offset: int = 0) -> List[Message]:
        messages = self.db.query(Message).filter(
            ((Message.sender_id == user1_id) & (Message.receiver_id == user2_id)) |
            ((Message.sender_id == user2_id) & (Message.receiver_id == user1_id))
        ).order_by(Message.created_at.desc()).offset(offset).limit(limit).all()
        
        # Reverse to show oldest first
        return list(reversed(messages))

    def get_messages_for_booking(self, booking_id: int) -> List[Message]:
        return self.db.query(Message).filter(Message.booking_id == booking_id).order_by(Message.created_at.asc()).all()

    def create_message(self, message: MessageCreate) -> Message:
        db_message = Message(**message.dict())
        self.db.add(db_message)
        self.db.commit()
        self.db.refresh(db_message)
        return db_message

    def mark_message_as_read(self, message_id: int) -> Optional[Message]:
        db_message = self.db.query(Message).filter(Message.id == message_id).first()
        if db_message:
            db_message.read_status = True
            self.db.commit()
            self.db.refresh(db_message)
        return db_message

    def mark_messages_as_read_between_users(self, sender_id: int, receiver_id: int) -> int:
        updated_count = self.db.query(Message).filter(
            Message.sender_id == sender_id,
            Message.receiver_id == receiver_id,
            Message.read_status == False
        ).update({Message.read_status: True})
        self.db.commit()
        return updated_count

    def get_unread_messages_count(self, user_id: int) -> int:
        return self.db.query(Message).filter(
            Message.receiver_id == user_id,
            Message.read_status == False
        ).count()
