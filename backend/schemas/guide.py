# backend/schemas/guide.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class GuideBase(BaseModel):
    name: str
    bio: Optional[str] = None
    languages: Optional[str] = None
    hourly_rate: Optional[float] = 500.0
    years_of_experience: Optional[int] = 1
    specialities: Optional[str] = None
    availability_schedule: Optional[str] = None

class GuideCreate(GuideBase):
    user_id: int

class GuideUpdate(GuideBase):
    is_verified: Optional[bool] = None

class Guide(GuideBase):
    id: int
    user_id: int
    rating: float = 0.0
    total_bookings: int = 0
    is_verified: bool = False
    profile_image_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class GuideWithUser(Guide):
    user: "UserMinimal"
    
class UserMinimal(BaseModel):
    id: int
    username: str
    email: str
    
    class Config:
        orm_mode = True

class GuideListResponse(BaseModel):
    guides: List[Guide]
    total: int