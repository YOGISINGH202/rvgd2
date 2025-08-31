# backend/schemas/user.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class BadgeBase(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    icon_url: Optional[str] = None
    points_required: Optional[int] = None

class BadgeCreate(BadgeBase):
    pass

class Badge(BadgeBase):
    created_at: datetime
    
    class Config:
        orm_mode = True

class UserBase(BaseModel):
    email: str
    name: str
    country: str
    language_pref: str = "en"
    bio: Optional[str] = None

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    language_pref: Optional[str] = None

class TravelHistoryItem(BaseModel):
    poi_id: int
    timestamp: str
    poi_name: Optional[str] = None

class PostBase(BaseModel):
    title: str
    content: Optional[str] = None
    image_url: Optional[str] = None

class PostCreate(PostBase):
    pass

class Post(PostBase):
    id: int
    author_id: int
    likes_count: int
    comments_count: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class User(UserBase):
    id: int
    avatar_url: Optional[str] = None
    points: int
    travel_history: List[TravelHistoryItem] = []
    badges: List[Badge] = []
    followers_count: int
    following_count: int
    is_verified: bool
    posts: List[Post] = []
    created_at: datetime
    
    class Config:
        orm_mode = True

class UserProfileResponse(User):
    total_visits: int
    last_visited: Optional[str] = None
    rank: Optional[int] = None
    
    class Config:
        orm_mode = True