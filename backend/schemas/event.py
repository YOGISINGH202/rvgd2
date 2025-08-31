# backend/schemas/event.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Event schemas
class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    location: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    start_time: datetime
    end_time: datetime
    category: Optional[str] = None
    organizer: Optional[str] = None
    contact_info: Optional[str] = None
    ticket_price: Optional[float] = None
    max_attendees: Optional[int] = None
    is_free: Optional[bool] = False
    is_featured: Optional[bool] = False
    image_url: Optional[str] = None

class EventCreate(EventBase):
    pass

class EventUpdate(EventBase):
    title: Optional[str] = None
    location: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class EventInDBBase(EventBase):
    id: int
    current_attendees: int
    is_active: bool
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class Event(EventInDBBase):
    pass

# Event Attendance schemas
class EventAttendanceBase(BaseModel):
    event_id: int
    user_id: int
    special_requirements: Optional[str] = None

class EventAttendanceCreate(EventAttendanceBase):
    pass

class EventAttendanceUpdate(BaseModel):
    attendance_status: Optional[str] = None

class EventAttendanceInDBBase(EventAttendanceBase):
    id: int
    attendance_status: str
    registration_date: datetime

    class Config:
        orm_mode = True

class EventAttendance(EventAttendanceInDBBase):
    pass

# Event Review schemas
class EventReviewBase(BaseModel):
    event_id: int
    user_id: int
    rating: int
    review_text: Optional[str] = None

class EventReviewCreate(EventReviewBase):
    pass

class EventReviewUpdate(BaseModel):
    rating: Optional[int] = None
    review_text: Optional[str] = None

class EventReviewInDBBase(EventReviewBase):
    id: int
    is_verified: bool
    created_at: datetime

    class Config:
        orm_mode = True

class EventReview(EventReviewInDBBase):
    pass

# Response schemas for API endpoints
class EventWithAttendance(Event):
    attendance_count: int
    is_user_attending: Optional[bool] = False

class UpcomingEventsResponse(BaseModel):
    events: List[Event]
    total_count: int

class EventAttendanceResponse(BaseModel):
    attendance: List[EventAttendance]
    total_count: int
