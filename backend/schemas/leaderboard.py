# backend/schemas/leaderboard.py
from pydantic import BaseModel
from typing import List, Optional

class LeaderboardEntry(BaseModel):
    user_id: int
    user_name: Optional[str] = None
    user_avatar: Optional[str] = None
    total_points: int
    streak_days: int
    rank: int

class LeaderboardResponse(BaseModel):
    success: bool
    message: str
    data: List[LeaderboardEntry]

class UserRankResponse(BaseModel):
    success: bool
    message: str
    data: Optional[LeaderboardEntry] = None