import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy.orm import Session
from backend.config.database import SessionLocal
from backend.services.social_service import get_social_service

def initialize_social_features():
    db = SessionLocal()
    try:
        social_service = get_social_service(db)
        social_service.initialize_badges()
        print("Social features initialized successfully!")
    except Exception as e:
        print(f"Error initializing social features: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    initialize_social_features()