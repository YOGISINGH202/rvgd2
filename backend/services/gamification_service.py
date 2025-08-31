# backend/services/gamification_service.py (enhanced)
from sqlalchemy.orm import Session
from ..models.leaderboard import Leaderboard
from ..models.user_badge import UserBadge
from ..models.badge import Badge

def award_points(db: Session, user_id: int, points: int):
    leaderboard_entry = db.query(Leaderboard).filter(Leaderboard.user_id == user_id).first()
    if not leaderboard_entry:
        leaderboard_entry = Leaderboard(user_id=user_id, total_points=points)
        db.add(leaderboard_entry)
    else:
        leaderboard_entry.total_points += points
    db.commit()
    db.refresh(leaderboard_entry)
    
    # Check for badge eligibility
    check_badge_eligibility(db, user_id, "points", leaderboard_entry.total_points)
    
    return leaderboard_entry

def award_badge(db: Session, user_id: int, badge_id: int):
    existing_badge = db.query(UserBadge).filter(
        UserBadge.user_id == user_id,
        UserBadge.badge_id == badge_id
    ).first()
    if not existing_badge:
        new_badge = UserBadge(user_id=user_id, badge_id=badge_id)
        db.add(new_badge)
        db.commit()
        db.refresh(new_badge)
        
        # Update badge earned count
        badge = db.query(Badge).filter(Badge.id == badge_id).first()
        if badge:
            badge.earned_count += 1
            db.commit()
        
        return new_badge
    return existing_badge

def check_badge_eligibility(db: Session, user_id: int, criteria: str, value: int):
    # Example badge logic - can be expanded
    if criteria == "points" and value >= 100:
        # Award "Community Leader" badge (assuming badge ID 5)
        award_badge(db, user_id, 5)
    elif criteria == "posts" and value >= 5:
        # Award "Photo Enthusiast" badge (assuming badge ID 3)
        award_badge(db, user_id, 3)
