# backend/schemas/booking.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class BookingBase(BaseModel):
    guide_id: int
    start_time: datetime
    end_time: datetime
    duration_hours: Optional[float] = 1.0
    amount: float
    currency: Optional[str] = "INR"
    notes: Optional[str] = None
    meeting_point: Optional[str] = None

class BookingCreate(BookingBase):
    user_id: int

class BookingUpdate(BaseModel):
    status: Optional[str] = None
    payment_status: Optional[str] = None
    cancellation_reason: Optional[str] = None

class Booking(BookingBase):
    id: int
    user_id: int
    status: str
    payment_status: str
    cancellation_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class BookingWithDetails(Booking):
    guide: "GuideMinimal"
    client: "UserMinimal"
    
class GuideMinimal(BaseModel):
    id: int
    name: str
    rating: float
    
    class Config:
        orm_mode = True
        
class UserMinimal(BaseModel):
    id: int
    username: str
    email: str
    
    class Config:
        orm_mode = True

class BookingListResponse(BaseModel):
    bookings: List[Booking]
    total: int