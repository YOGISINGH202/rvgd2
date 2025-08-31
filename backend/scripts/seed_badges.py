# backend/scripts/seed_badges.py
from sqlalchemy.orm import Session
from ..models.badge import Badge
from ..config.database import SessionLocal

def seed_badges():
    db: Session = SessionLocal()
    
    badges = [
        {"name": "First Post", "description": "Made your first post", "icon_url": "/icons/first_post.png"},
        {"name": "Social Butterfly", "description": "Liked 10 posts", "icon_url": "/icons/social_butterfly.png"},
        {"name": "Photo Enthusiast", "description": "Posted 5 photos", "icon_url": "/icons/photo_enthusiast.png"},
        {"name": "Community Builder", "description": "Commented on 20 posts", "icon_url": "/icons/community_builder.png"},
    ]
    
    for badge_data in badges:
        existing = db.query(Badge).filter(Badge.name == badge_data["name"]).first()
        if not existing:
            badge = Badge(**badge_data)
            db.add(badge)
    
    db.commit()
    db.close()
    print("Badges seeded successfully!")

if __name__ == "__main__":
    seed_badges()
