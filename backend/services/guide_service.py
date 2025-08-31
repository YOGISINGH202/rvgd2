# backend/services/guide_service.py
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.guide import Guide
from ..models.user import User
from ..schemas.guide import GuideCreate, GuideUpdate
from datetime import datetime

class GuideService:
    def __init__(self, db: Session):
        self.db = db

    def get_guide_by_id(self, guide_id: int) -> Optional[Guide]:
        return self.db.query(Guide).filter(Guide.id == guide_id).first()

    def get_guide_by_user_id(self, user_id: int) -> Optional[Guide]:
        return self.db.query(Guide).filter(Guide.user_id == user_id).first()

    def get_all_guides(self, skip: int = 0, limit: int = 100, verified_only: bool = True) -> List[Guide]:
        query = self.db.query(Guide)
        if verified_only:
            query = query.filter(Guide.is_verified == True)
        return query.offset(skip).limit(limit).all()

    def create_guide(self, guide_data: GuideCreate) -> Guide:
        # Check if user already has a guide profile
        existing_guide = self.get_guide_by_user_id(guide_data.user_id)
        if existing_guide:
            raise ValueError("User already has a guide profile")
            
        # Check if user exists
        user = self.db.query(User).filter(User.id == guide_data.user_id).first()
        if not user:
            raise ValueError("User not found")
            
        db_guide = Guide(**guide_data.dict())
        self.db.add(db_guide)
        self.db.commit()
        self.db.refresh(db_guide)
        return db_guide

    def update_guide(self, guide_id: int, guide_data: GuideUpdate) -> Guide:
        db_guide = self.get_guide_by_id(guide_id)
        if not db_guide:
            raise ValueError("Guide not found")
            
        update_data = guide_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_guide, key, value)
            
        db_guide.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_guide)
        return db_guide

    def delete_guide(self, guide_id: int) -> bool:
        db_guide = self.get_guide_by_id(guide_id)
        if not db_guide:
            return False
            
        self.db.delete(db_guide)
        self.db.commit()
        return True

    def verify_guide(self, guide_id: int) -> Guide:
        db_guide = self.get_guide_by_id(guide_id)
        if not db_guide:
            raise ValueError("Guide not found")
            
        db_guide.is_verified = True
        db_guide.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_guide)
        return db_guide

    def search_guides(self, query: str, language: Optional[str] = None) -> List[Guide]:
        db_query = self.db.query(Guide).filter(Guide.is_verified == True)
        
        if query:
            db_query = db_query.filter(
                (Guide.name.ilike(f"%{query}%")) |
                (Guide.bio.ilike(f"%{query}%")) |
                (Guide.specialities.ilike(f"%{query}%"))
            )
            
        if language:
            db_query = db_query.filter(Guide.languages.ilike(f"%{language}%"))
            
        return db_query.all()

    def get_top_rated_guides(self, limit: int = 10) -> List[Guide]:
        return self.db.query(Guide)\
            .filter(Guide.is_verified == True)\
            .order_by(Guide.rating.desc())\
            .limit(limit)\
            .all()

guide_service = GuideService