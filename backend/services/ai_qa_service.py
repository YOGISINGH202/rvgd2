"""
AI Question-Answering Service for Rajasthan Voice Tour Guide
Integrates with trained HuggingFace model for real-time responses
"""

import os
import sys
import logging
from typing import Optional, Dict, Any

# Add ai-models to path for imports
ai_models_path = os.path.join(os.path.dirname(__file__), '..', '..', 'ai-models', 'inference')
sys.path.append(ai_models_path)

try:
    from qa_inference import QAEngine
    AI_ENGINE_AVAILABLE = True
except ImportError as e:
    logging.warning(f"AI Engine not available: {e}")
    AI_ENGINE_AVAILABLE = False

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIQAService:
    """
    AI Question-Answering Service
    Provides interface between FastAPI and the trained QA model
    """
    
    _instance = None
    _engine = None
    
    def __new__(cls):
        """Singleton pattern to ensure single instance"""
        if cls._instance is None:
            cls._instance = super(AIQAService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize the AI service"""
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self._initialize_engine()
    
    def _initialize_engine(self) -> None:
        """Initialize the QA engine"""
        if not AI_ENGINE_AVAILABLE:
            logger.warning("AI Engine not available - using fallback mode")
            return
            
        try:
            # Determine model path relative to backend directory
            model_path = os.path.join(
                os.path.dirname(__file__), 
                '..', '..', 'ai-models', 'models'
            )
            
            logger.info(f"Initializing AI engine with model path: {model_path}")
            self._engine = QAEngine(model_path=model_path)
            
            # Perform health check
            if self._engine.health_check():
                logger.info("AI engine initialized successfully")
            else:
                logger.warning("AI engine health check failed")
                
        except Exception as e:
            logger.error(f"Failed to initialize AI engine: {e}")
            self._engine = None
    
    def get_answer(self, question: str, context: Optional[str] = None) -> str:
        """
        Get answer for a question using AI engine
        
        Args:
            question (str): The question to answer
            context (str, optional): Additional context for the question
            
        Returns:
            str: The answer to the question
        """
        # Fallback if AI engine is not available
        if not AI_ENGINE_AVAILABLE or self._engine is None:
            return self._get_fallback_answer(question)
        
        try:
            return self._engine.answer(question, context)
        except Exception as e:
            logger.error(f"AI engine error: {e}")
            return self._get_fallback_answer(question)
    
    def _get_fallback_answer(self, question: str) -> str:
        """
        Provide fallback answers when AI is not available
        
        Args:
            question (str): The question asked
            
        Returns:
            str: Fallback answer
        """
        # Simple keyword-based responses for fallback
        question_lower = question.lower()
        
        fallback_responses = {
            "blue doors": "The blue doors in Jodhpur are painted by Brahmin families and symbolize spiritual purity.",
            "mehrangarh": "Mehrangarh Fort was built in 1459 by Rao Jodha, founder of Jodhpur.",
            "udaipur": "Udaipur is known as the City of Lakes and is famous for its beautiful palaces.",
            "jaisalmer": "Jaisalmer Fort is called the Golden Fort due to its yellow sandstone construction.",
            "hawa mahal": "Hawa Mahal has 953 windows and was built so royal ladies could observe festivals unseen.",
            "fort": "Rajasthan has many historic forts including Mehrangarh, Amber, and Chittorgarh.",
            "palace": "Famous palaces include Umaid Bhawan, City Palace, and Jal Mahal.",
            "history": "Rajasthan has a rich history of Rajput kingdoms and royal dynasties.",
            "culture": "Rajasthan is known for its vibrant culture, traditional crafts, and folk music.",
            "food": "Rajasthani cuisine includes dal baati churma, gatte ki sabzi, and laal maas."
        }
        
        # Check for keyword matches
        for keyword, response in fallback_responses.items():
            if keyword in question_lower:
                return response
        
        # Default fallback
        return (
            "I'm currently unable to access detailed information. "
            "Please try asking about specific Rajasthan landmarks like forts, palaces, or cultural aspects."
        )
    
    def is_available(self) -> bool:
        """
        Check if AI service is available
        
        Returns:
            bool: True if AI service is working, False otherwise
        """
        return AI_ENGINE_AVAILABLE and self._engine is not None

# Global instance
_ai_service = AIQAService()

def get_ai_answer(question: str, context: Optional[str] = None) -> str:
    """
    Get AI-powered answer for a question
    
    Args:
        question (str): The question to answer
        context (str, optional): Additional context for the question
        
    Returns:
        str: The answer to the question
    """
    return _ai_service.get_answer(question, context)

def is_ai_service_available() -> bool:
    """
    Check if AI service is available
    
    Returns:
        bool: True if AI service is working
    """
    return _ai_service.is_available()

# Test the service
if __name__ == "__main__":
    print("=== AI QA Service Test ===")
    
    test_questions = [
        "What's the story behind the blue doors of Jodhpur?",
        "Who built Mehrangarh Fort?",
        "Tell me about Rajasthan's culture",
        "What food is Rajasthan famous for?"
    ]
    
    for question in test_questions:
        answer = get_ai_answer(question)
        print(f"\nQ: {question}")
        print(f"A: {answer}")
    
    print(f"\nService Available: {'Yes' if is_ai_service_available() else 'No'}")