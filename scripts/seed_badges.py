# scripts/seed_badges.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models.badge import Badge
from backend.config.database import DATABASE_URL

def seed_badges():
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    badges_data = [
        {
            "name": "First Visit",
            "description": "Visited your first tourist spot in Rajasthan",
            "icon_url": "https://example.com/badges/first_visit.png",
            "points_required": 10
        },
        {
            "name": "Explorer",
            "description": "Visited 5 different places",
            "icon_url": "https://example.com/badges/explorer.png",
            "points_required": 50
        },
        {
            "name": "Adventurer",
            "description": "Visited 10 different places",
            "icon_url": "https://example.com/badges/adventurer.png",
            "points_required": 100
        },
        {
            "name": "Rajasthan Expert",
            "description": "Visited 20 different places",
            "icon_url": "https://example.com/badges/expert.png",
            "points_required": 200
        },
        {
            "name": "Community Star",
            "description": "Created 5 posts in the community",
            "icon_url": "https://example.com/badges/community_star.png",
            "points_required": 75
        },
        {
            "name": "Social Butterfly",
            "description": "Followed 10 other travelers",
            "icon_url": "https://example.com/badges/social_butterfly.png",
            "points_required": 30
        }
    ]
    
    try:
        for badge_data in badges_data:
            # Check if badge already exists
            existing = db.query(Badge).filter(Badge.name == badge_data["name"]).first()
            if not existing:
                badge = Badge(**badge_data)
                db.add(badge)
                print(f"Added badge: {badge_data['name']}")
        
        db.commit()
        print("Badge seeding completed successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding badges: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_badges()