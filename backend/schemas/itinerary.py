# backend/schemas/itinerary.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, time
from .poi import PointOfInterestResponse
from .event import EventResponse

class ItineraryItemBase(BaseModel):
    title: str
    description: Optional[str] = None
    day_number: int
    order: int
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    estimated_cost: Optional[float] = 0.0
    notes: Optional[str] = None
    poi_id: Optional[int] = None
    event_id: Optional[int] = None

class ItineraryItemCreate(ItineraryItemBase):
    pass

class ItineraryItemUpdate(ItineraryItemBase):
    pass

class ItineraryItemResponse(ItineraryItemBase):
    id: int
    itinerary_id: int
    created_at: datetime
    updated_at: datetime
    poi: Optional[PointOfInterestResponse] = None
    event: Optional[EventResponse] = None

    class Config:
        from_attributes = True

class ItineraryBase(BaseModel):
    name: str
    description: Optional[str] = None
    start_date: datetime
    end_date: datetime
    total_budget: Optional[float] = 0.0
    currency: Optional[str] = "INR"

class ItineraryCreate(ItineraryBase):
    pass

class ItineraryUpdate(ItineraryBase):
    pass

class ItineraryResponse(ItineraryBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    items: List[ItineraryItemResponse] = []

    class Config:
        from_attributes = True

class ItineraryReorderItem(BaseModel):
    id: int
    day_number: int
    order: int

class ItineraryReorderRequest(BaseModel):
    items: List[ItineraryReorderItem]
