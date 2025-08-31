"""
Unit tests for AI Question-Answering service
"""

import pytest
from unittest.mock import patch, MagicMock
import sys
import os

# Add ai-models to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'ai-models', 'inference'))

def test_ai_service_import():
    """Test that AI service can be imported"""
    try:
        from backend.services.ai_qa_service import AIQAService, get_ai_answer, is_ai_service_available
        assert True
    except ImportError as e:
        pytest.fail(f"Failed to import AI service: {e}")

@patch('backend.services.ai_qa_service.AI_ENGINE_AVAILABLE', False)
def test_fallback_mode():
    """Test fallback mode when AI engine is not available"""
    from backend.services.ai_qa_service import get_ai_answer
    
    # Test fallback responses
    answer = get_ai_answer("What's the story behind the blue doors of Jodhpur?")
    assert "blue doors" in answer.lower() or "currently unable to access" in answer.lower()

def test_empty_question():
    """Test handling of empty questions"""
    from backend.services.ai_qa_service import get_ai_answer
    
    # Test with empty question
    answer = get_ai_answer("")
    assert "empty" in answer.lower() or "unable to access" in answer.lower()
    
    # Test with whitespace-only question
    answer = get_ai_answer("   ")
    assert "empty" in answer.lower() or "unable to access" in answer.lower()

def test_ai_api_endpoint():
    """Test AI API endpoint"""
    from fastapi.testclient import TestClient
    from backend.main import app
    
    client = TestClient(app)
    
    # Test health endpoint
    response = client.get("/api/v1/ai/health")
    assert response.status_code == 200
    
    # Test query endpoint with valid data
    response = client.post("/api/v1/ai/query", json={
        "question": "What is Rajasthan known for?"
    })
    assert response.status_code == 200
    assert "answer" in response.json()
    
    # Test query endpoint with empty question
    response = client.post("/api/v1/ai/query", json={
        "question": ""
    })
    assert response.status_code == 400

if __name__ == "__main__":
    pytest.main([__file__])
