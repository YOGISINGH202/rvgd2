# backend/schemas/like.py
from pydantic import BaseModel
from datetime import datetime

class LikeBase(BaseModel):
    post_id: int
    user_id: int

class LikeCreate(LikeBase):
    pass

class LikeInDBBase(LikeBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class Like(LikeInDBBase):
    pass

class LikeResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Like] = None