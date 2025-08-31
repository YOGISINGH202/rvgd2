# scripts/seed_social_data.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy.orm import Session
from backend.config.database import SessionLocal
from backend.services.social_service import get_social_service
from backend.schemas.social import BadgeCreate

def seed_social_data():
    db = SessionLocal()
    try:
        social_service = get_social_service(db)
        
        # Create sample badges
        badges_data = [
            {"name": "First Post", "description": "Create your first post", "points_required": 15, "category": "social"},
            {"name": "Social Butterfly", "description": "Like 10 posts", "points_required": 50, "category": "social"},
            {"name": "Commentator", "description": "Add 5 comments", "points_required": 50, "category": "social"},
            {"name": "Explorer", "description": "Visit 5 places", "points_required": 100, "category": "explorer"},
            {"name": "Culture Vulture", "description": "Learn 10 local phrases", "points_required": 75, "category": "culture"}
        ]
        
        print("Creating sample badges...")
        for badge_data in badges_data:
            badge_create = BadgeCreate(**badge_data)
            badge = social_service.create_badge(badge_create)
            print(f"Created badge: {badge.name}")
        
        print("Sample social data seeded successfully!")
        
    except Exception as e:
        print(f"Error seeding social data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_social_data()
