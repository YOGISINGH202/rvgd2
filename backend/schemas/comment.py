# backend/schemas/comment.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CommentBase(BaseModel):
    content: str

class CommentCreate(CommentBase):
    post_id: int
    user_id: int

class CommentUpdate(CommentBase):
    pass

class CommentInDBBase(CommentBase):
    id: int
    post_id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class Comment(CommentInDBBase):
    user_name: Optional[str] = None
    user_avatar: Optional[str] = None

class CommentResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Comment] = None