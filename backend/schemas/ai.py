"""
Pydantic schemas for AI API endpoints
"""

from pydantic import BaseModel
from typing import Optional

class AIQueryRequest(BaseModel):
    """Request schema for AI question query"""
    question: str
    context: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What's the story behind the blue doors of Jodhpur?",
                "context": "Rajasthan's history, culture, and heritage"
            }
        }

class AIQueryResponse(BaseModel):
    """Response schema for AI question query"""
    answer: str
    confidence: Optional[float] = None
    is_fallback: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "The blue doors symbolize spiritual purity. Only Brahmins could paint their homes blue.",
                "is_fallback": False
            }
        }

class AIHealthResponse(BaseModel):
    """Response schema for AI health check"""
    status: str
    available: bool
    message: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "available": True,
                "message": "AI service is available"
            }
        }
