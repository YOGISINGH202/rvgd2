# backend/schemas/gem_post.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class PostCommentBase(BaseModel):
    content: str

class PostCommentCreate(PostCommentBase):
    pass

class PostComment(PostCommentBase):
    id: int
    post_id: int
    user_id: int
    created_at: datetime
    user_name: Optional[str] = None

    class Config:
        orm_mode = True

class GemPostBase(BaseModel):
    caption: Optional[str] = None

class GemPostCreate(GemPostBase):
    gem_id: int

class GemPostUpdate(BaseModel):
    votes: Optional[int] = None

class GemPostInDBBase(GemPostBase):
    id: int
    gem_id: int
    user_id: int
    image_url: Optional[str] = None
    votes: int
    created_at: datetime
    user_name: Optional[str] = None
    gem_title: Optional[str] = None
    gem_location: Optional[str] = None

    class Config:
        orm_mode = True

class GemPost(GemPostInDBBase):
    comments: List[PostComment] = []

class GemPostWithDistance(GemPostInDBBase):
    distance_km: float
