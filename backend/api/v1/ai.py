"""
AI API Routes for Rajasthan Voice Tour Guide
Provides endpoints for AI-powered question answering

## Overview
The AI service provides natural language answers to questions about Rajasthan's
history, culture, and attractions. It uses a fine-tuned question-answering
model based on DistilBERT.

## Features
- Real-time question answering
- Multilingual support (English, Hindi, and other Indian languages)
- Voice input support through mobile app
- Context-aware responses
- Fallback mechanisms for robustness

## Usage
1. Send a POST request to `/ai/query` with a question
2. Receive an AI-generated answer in the response
3. Use the mobile app for voice input capabilities

## Error Handling
- 400: Invalid request (empty question)
- 500: Internal server error (AI service unavailable)
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import logging

from ....services.ai_qa_service import get_ai_answer, is_ai_service_available

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(
    prefix="/ai",
    tags=["AI"],
    responses={404: {"description": "Not found"}},
)

class AIQueryRequest(BaseModel):
    """Request model for AI question query"""
    question: str
    context: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "question": "What's the story behind the blue doors of Jodhpur?",
                "context": "Rajasthan's history, culture, and heritage"
            }
        }
    }

class AIQueryResponse(BaseModel):
    """Response model for AI question query"""
    answer: str
    confidence: Optional[float] = None
    is_fallback: bool = False

    model_config = {
        "json_schema_extra": {
            "example": {
                "answer": "The blue doors symbolize spiritual purity. Only Brahmins could paint their homes blue.",
                "is_fallback": False
            }
        }
    }

class AIHealthResponse(BaseModel):
    """Response model for AI health check"""
    status: str
    available: bool
    message: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "healthy",
                "available": True,
                "message": "AI service is available"
            }
        }
    }

@router.post(
    "/query", 
    response_model=AIQueryResponse,
    summary="Ask AI a question",
    description="Get AI-powered answers about Rajasthan tourism, history, and culture",
    responses={
        200: {"description": "Successful response with AI answer"},
        400: {"description": "Invalid request"},
        500: {"description": "Internal server error"}
    }
)
async def ask_ai(query: AIQueryRequest):
    """
    Ask AI a question about Rajasthan
    
    - **question**: The question to answer (required)
    - **context**: Additional context for the question (optional)
    
    Returns an AI-generated answer based on trained knowledge about Rajasthan.
    """
    try:
        logger.info(f"AI query received: {query.question}")
        
        # Validate input
        if not query.question or not query.question.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Question cannot be empty"
            )
        
        # Get answer from AI service
        answer = get_ai_answer(query.question, query.context)
        
        # Determine if this is a fallback response
        is_fallback = "currently unable to access" in answer.lower() or \
                     "don't have specific information" in answer.lower()
        
        logger.info(f"AI response generated: {answer[:100]}...")
        
        return AIQueryResponse(
            answer=answer,
            is_fallback=is_fallback
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing AI query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process AI query"
        )

@router.get(
    "/health", 
    response_model=AIHealthResponse,
    summary="Check AI service health",
    description="Verify that the AI service is available and functioning"
)
async def ai_health_check():
    """
    Check AI service health
    
    Returns the current status of the AI service.
    """
    try:
        available = is_ai_service_available()
        status_msg = "AI service is available" if available else "AI service is not available"
        
        logger.info(f"AI health check: {status_msg}")
        
        return AIHealthResponse(
            status="healthy" if available else "degraded",
            available=available,
            message=status_msg
        )
        
    except Exception as e:
        logger.error(f"Error in AI health check: {e}")
        return AIHealthResponse(
            status="unhealthy",
            available=False,
            message=f"Health check failed: {str(e)}"
        )

@router.get(
    "/test",
    summary="Test AI service",
    description="Run sample questions to test AI functionality"
)
async def test_ai():
    """
    Test AI service with sample questions
    
    Useful for verifying that the AI service is working correctly.
    """
    try:
        test_questions = [
            "What's the story behind the blue doors of Jodhpur?",
            "Who built Mehrangarh Fort?",
            "When was Umaid Bhawan Palace built?"
        ]
        
        results = []
        for question in test_questions:
            answer = get_ai_answer(question)
            results.append({
                "question": question,
                "answer": answer
            })
        
        return {
            "status": "success",
            "test_results": results
        }
        
    except Exception as e:
        logger.error(f"Error in AI test: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI test failed: {str(e)}"
        )