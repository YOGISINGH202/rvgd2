# backend/services/message_service.py
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.message import Message
from ..models.user import User
from ..models.booking import Booking
from ..schemas.message import MessageCreate, MessageUpdate
from datetime import datetime

class MessageService:
    def __init__(self, db: Session):
        self.db = db

    def get_message_by_id(self, message_id: int) -> Optional[Message]:
        return self.db.query(Message).filter(Message.id == message_id).first()

    def get_messages_between_users(self, sender_id: int, receiver_id: int, skip: int = 0, limit: int = 100) -> List[Message]:
        return self.db.query(Message)\
            .filter(
                ((Message.sender_id == sender_id) & (Message.receiver_id == receiver_id)) |
                ((Message.sender_id == receiver_id) & (Message.receiver_id == sender_id))
            )\
            .order_by(Message.created_at.desc())\
            .offset(skip)\
            .limit(limit)\
            .all()

    def get_messages_for_booking(self, booking_id: int, skip: int = 0, limit: int = 100) -> List[Message]:
        return self.db.query(Message)\
            .filter(Message.booking_id == booking_id)\
            .order_by(Message.created_at.asc())\
            .offset(skip)\
            .limit(limit)\
            .all()

    def create_message(self, message_data: MessageCreate, sender_id: int) -> Message:
        # Validate sender exists
        sender = self.db.query(User).filter(User.id == sender_id).first()
        if not sender:
            raise ValueError("Sender not found")
            
        # Validate receiver exists
        receiver = self.db.query(User).filter(User.id == message_data.receiver_id).first()
        if not receiver:
            raise ValueError("Receiver not found")
            
        # Validate booking if provided
        if message_data.booking_id:
            booking = self.db.query(Booking).filter(Booking.id == message_data.booking_id).first()
            if not booking:
                raise ValueError("Booking not found")
                
        # Create message
        db_message = Message(
            sender_id=sender_id,
            receiver_id=message_data.receiver_id,
            booking_id=message_data.booking_id,
            content=message_data.content,
            message_type=message_data.message_type or "text",
            media_url=message_data.media_url
        )
        
        self.db.add(db_message)
        self.db.commit()
        self.db.refresh(db_message)
        return db_message

    def update_message(self, message_id: int, message_data: MessageUpdate) -> Message:
        db_message = self.get_message_by_id(message_id)
        if not db_message:
            raise ValueError("Message not found")
            
        update_data = message_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_message, key, value)
            
        self.db.commit()
        self.db.refresh(db_message)
        return db_message

    def mark_message_as_read(self, message_id: int) -> Message:
        return self.update_message(message_id, MessageUpdate(read_status=True))

    def mark_conversation_as_read(self, sender_id: int, receiver_id: int) -> int:
        updated_count = self.db.query(Message)\
            .filter(
                Message.sender_id == sender_id,
                Message.receiver_id == receiver_id,
                Message.read_status == False
            )\
            .update({Message.read_status: True})
            
        self.db.commit()
        return updated_count

    def get_unread_messages_count(self, user_id: int) -> int:
        return self.db.query(Message)\
            .filter(
                Message.receiver_id == user_id,
                Message.read_status == False
            )\
            .count()

    def delete_message(self, message_id: int) -> bool:
        db_message = self.get_message_by_id(message_id)
        if not db_message:
            return False
            
        self.db.delete(db_message)
        self.db.commit()
        return True

message_service = MessageService
