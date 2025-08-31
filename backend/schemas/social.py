# backend/schemas/social.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# --- Post Schemas ---
class PostBase(BaseModel):
    content: Optional[str] = None

class PostCreate(PostBase):
    pass

class Post(PostBase):
    id: int
    user_id: int
    image_url: Optional[str] = None
    created_at: datetime
    likes_count: int
    comments_count: int

    class Config:
        orm_mode = True

# --- Comment Schemas ---
class CommentBase(BaseModel):
    content: str

class CommentCreate(CommentBase):
    pass

class Comment(CommentBase):
    id: int
    post_id: int
    user_id: int
    created_at: datetime

    class Config:
        orm_mode = True

# --- Like Schemas ---
class LikeBase(BaseModel):
    post_id: int
    user_id: int

class LikeCreate(LikeBase):
    pass

class Like(LikeBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True

# --- Badge Schemas ---
class BadgeBase(BaseModel):
    name: str
    description: Optional[str] = None
    icon_url: Optional[str] = None

class BadgeCreate(BadgeBase):
    pass

class Badge(BadgeBase):
    id: int
    earned_count: int

    class Config:
        orm_mode = True

# --- UserBadge Schemas ---
class UserBadgeBase(BaseModel):
    user_id: int
    badge_id: int

class UserBadgeCreate(UserBadgeBase):
    pass

class UserBadge(UserBadgeBase):
    id: int
    earned_at: datetime

    class Config:
        orm_mode = True

# --- Leaderboard Schemas ---
class LeaderboardEntry(BaseModel):
    user_id: int
    total_points: int
    streak_days: int
    last_updated: datetime

    class Config:
        orm_mode = True