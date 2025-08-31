# backend/schemas/gem.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class GemBase(BaseModel):
    title: str
    description: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None

class GemCreate(GemBase):
    pass

class GemUpdate(BaseModel):
    status: Optional[str] = None

class GemInDBBase(GemBase):
    id: int
    user_id: int
    image_url: Optional[str] = None
    votes: int
    status: str
    created_at: datetime

    class Config:
        orm_mode = True

class Gem(GemInDBBase):
    pass

class GemWithUser(GemInDBBase):
    user_name: Optional[str] = None

class GemVoteResponse(BaseModel):
    message: str
    new_votes: int
