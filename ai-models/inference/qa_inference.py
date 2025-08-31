"""
QA Inference Engine for Rajasthan Voice Tour Guide
Loads trained model and provides question-answering capabilities
"""

import os
import torch
import logging
from typing import Optional, Dict, Any
from transformers import pipeline, AutoTokenizer, AutoModelForQuestionAnswering

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QAEngine:
    """
    Question-Answering Engine using fine-tuned DistilBERT model
    Provides real-time answers to Rajasthan tourism questions
    """
    
    def __init__(self, model_path: str = "../models"):
        """
        Initialize the QA Engine
        
        Args:
            model_path (str): Path to the trained model directory
        """
        self.model_path = model_path
        self.qa_pipeline = None
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the trained model and initialize the QA pipeline"""
        try:
            logger.info(f"Loading model from {self.model_path}")
            
            # Check if model files exist
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model directory not found: {self.model_path}")
            
            model_files = os.listdir(self.model_path)
            if not model_files:
                raise FileNotFoundError(f"No model files found in {self.model_path}")
            
            # Load tokenizer and model
            tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            model = AutoModelForQuestionAnswering.from_pretrained(self.model_path)
            
            # Initialize QA pipeline
            device = 0 if torch.cuda.is_available() else -1
            self.qa_pipeline = pipeline(
                "question-answering",
                model=model,
                tokenizer=tokenizer,
                device=device,
                max_length=512,
                truncation=True
            )
            
            logger.info("Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def answer(self, question: str, context: Optional[str] = None) -> str:
        """
        Get answer for a given question
        
        Args:
            question (str): The question to answer
            context (str, optional): Context for the question. If None, uses default Rajasthan context
            
        Returns:
            str: The answer to the question
        """
        if not question or not question.strip():
            raise ValueError("Question cannot be empty")
        
        # Provide default context if none provided
        if not context:
            context = (
                "Rajasthan is a state in northern India known for its royal palaces, forts, "
                "and rich cultural heritage. Major cities include Jaipur, Jodhpur, Udaipur, "
                "and Jaisalmer. Famous landmarks include Mehrangarh Fort, Hawa Mahal, "
                "Umaid Bhawan Palace, and Amber Fort. The state is known for its vibrant "
                "culture, traditional crafts, and desert landscapes."
            )
        
        try:
            # Get answer from model
            result = self.qa_pipeline(question=question, context=context)
            
            # Validate result
            if not result or 'answer' not in result:
                raise ValueError("Model returned invalid result")
            
            answer = result['answer'].strip()
            
            # If answer is empty or too short, provide a fallback
            if not answer or len(answer) < 2:
                logger.warning(f"Model returned empty answer for question: {question}")
                return "I don't have specific information about that. Please try rephrasing your question."
            
            logger.info(f"Question: {question}")
            logger.info(f"Answer: {answer}")
            
            return answer
            
        except Exception as e:
            logger.error(f"Error getting answer: {e}")
            return "Sorry, I couldn't process that question. Please try again."
    
    def health_check(self) -> bool:
        """
        Perform a health check on the model
        
        Returns:
            bool: True if model is working, False otherwise
        """
        try:
            test_question = "What is Rajasthan known for?"
            test_answer = self.answer(test_question)
            return len(test_answer) > 0
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

# Test the engine
if __name__ == "__main__":
    try:
        # Initialize engine
        engine = QAEngine()
        
        # Test questions
        test_questions = [
            "What's the story behind the blue doors of Jodhpur?",
            "Who built Mehrangarh Fort?",
            "When was Umaid Bhawan Palace built?",
            "Why is Jaisalmer Fort called the Golden Fort?"
        ]
        
        print("=== QA Engine Test ===")
        for question in test_questions:
            answer = engine.answer(question)
            print(f"\nQ: {question}")
            print(f"A: {answer}")
        
        # Health check
        print(f"\nHealth Check: {'✓ PASS' if engine.health_check() else '✗ FAIL'}")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")