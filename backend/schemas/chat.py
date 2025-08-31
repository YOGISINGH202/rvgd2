# backend/schemas/chat.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MessageBase(BaseModel):
    sender_id: int
    receiver_id: int
    booking_id: Optional[int] = None
    content: str
    message_type: Optional[str] = "text"
    media_url: Optional[str] = None

class MessageCreate(MessageBase):
    pass

class MessageUpdate(BaseModel):
    read_status: bool

class MessageInDBBase(MessageBase):
    id: int
    read_status: bool
    created_at: datetime

    class Config:
        orm_mode = True

class Message(MessageInDBBase):
    pass

class ChatHistoryRequest(BaseModel):
    user1_id: int
    user2_id: int
    limit: Optional[int] = 50
    offset: Optional[int] = 0
