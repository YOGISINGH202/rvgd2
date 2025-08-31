# backend/services/gem_service.py
from sqlalchemy.orm import Session
from ..models.gem import Gem
from ..schemas.gem import GemCreate, GemUpdate
from typing import List, Optional
import uuid
import os
from pathlib import Path

def get_gem(db: Session, gem_id: int) -> Optional[Gem]:
    return db.query(Gem).filter(Gem.id == gem_id).first()

def get_gems(db: Session, skip: int = 0, limit: int = 100, status: str = "verified") -> List[Gem]:
    return db.query(Gem).filter(Gem.status == status).offset(skip).limit(limit).all()

def get_gems_by_location(db: Session, latitude: float, longitude: float, radius_km: float = 10.0) -> List[Gem]:
    # This is a simplified version - in production, you'd use PostGIS functions
    # For now, we'll return all verified gems (location filtering would be implemented with PostGIS)
    return db.query(Gem).filter(Gem.status == "verified").all()

def get_top_gems(db: Session, limit: int = 5) -> List[Gem]:
    return db.query(Gem).filter(Gem.status == "verified").order_by(Gem.votes.desc()).limit(limit).all()

def create_gem(db: Session, gem: GemCreate, user_id: int, image_url: Optional[str] = None) -> Gem:
    db_gem = Gem(
        title=gem.title,
        description=gem.description,
        user_id=user_id,
        image_url=image_url,
        latitude=gem.latitude,
        longitude=gem.longitude,
        votes=0,
        status="pending"
    )
    db.add(db_gem)
    db.commit()
    db.refresh(db_gem)
    return db_gem

def vote_gem(db: Session, gem_id: int) -> Optional[Gem]:
    db_gem = get_gem(db, gem_id)
    if db_gem:
        db_gem.votes += 1
        # Auto-verify if votes >= 5
        if db_gem.votes >= 5 and db_gem.status == "pending":
            db_gem.status = "verified"
        db.commit()
        db.refresh(db_gem)
        return db_gem
    return None

def update_gem_status(db: Session, gem_id: int, status: str) -> Optional[Gem]:
    db_gem = get_gem(db, gem_id)
    if db_gem:
        db_gem.status = status
        db.commit()
        db.refresh(db_gem)
        return db_gem
    return None

def delete_gem(db: Session, gem_id: int) -> bool:
    db_gem = get_gem(db, gem_id)
    if db_gem:
        db.delete(db_gem)
        db.commit()
        return True
    return False
