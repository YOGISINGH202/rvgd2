# backend/schemas/message.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class MessageBase(BaseModel):
    content: str
    message_type: Optional[str] = "text"
    media_url: Optional[str] = None

class MessageCreate(MessageBase):
    receiver_id: int
    booking_id: Optional[int] = None

class MessageUpdate(BaseModel):
    read_status: Optional[bool] = None

class Message(MessageBase):
    id: int
    sender_id: int
    receiver_id: int
    booking_id: Optional[int] = None
    read_status: bool
    created_at: datetime

    class Config:
        orm_mode = True

class MessageWithUsers(Message):
    sender: "UserMinimal"
    receiver: "UserMinimal"
    
class UserMinimal(BaseModel):
    id: int
    username: str
    
    class Config:
        orm_mode = True

class MessageListResponse(BaseModel):
    messages: List[Message]
    total: int