from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Location(BaseModel):
    latitude: float
    longitude: float
    accuracy: Optional[float] = None

class SOSAlertCreate(BaseModel):
    location: Location
    message: Optional[str] = None
    device_id: Optional[str] = None

class SOSAlertResponse(SOSAlertCreate):
    id: int
    user_id: int
    created_at: datetime
    is_resolved: bool
    
    class Config:
        orm_mode = True

class EmergencyContactCreate(BaseModel):
    name: str
    phone_number: str
    contact_relationship: Optional[str] = None

class EmergencyContactResponse(EmergencyContactCreate):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        orm_mode = True