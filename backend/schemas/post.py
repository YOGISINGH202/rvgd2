# backend/schemas/post.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class PostBase(BaseModel):
    content: Optional[str] = None

class PostCreate(PostBase):
    user_id: int

class PostUpdate(PostBase):
    pass

class PostInDBBase(PostBase):
    id: int
    user_id: int
    image_url: Optional[str] = None
    likes_count: int = 0
    comments_count: int = 0
    created_at: datetime
    
    class Config:
        from_attributes = True

class Post(PostInDBBase):
    pass

class PostWithUser(Post):
    user_name: Optional[str] = None
    user_avatar: Optional[str] = None

class PostResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Post] = None