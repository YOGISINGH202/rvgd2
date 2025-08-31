# backend/schemas/badge.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BadgeBase(BaseModel):
    name: str
    description: Optional[str] = None
    icon_url: Optional[str] = None
    points_required: int = 0
    category: Optional[str] = None

class BadgeCreate(BadgeBase):
    pass

class BadgeUpdate(BadgeBase):
    pass

class BadgeInDBBase(BadgeBase):
    id: int
    created_at: datetime
    is_active: int
    
    class Config:
        from_attributes = True

class Badge(BadgeInDBBase):
    pass

class UserBadgeResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Badge] = None