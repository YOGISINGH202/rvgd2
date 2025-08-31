# backend/services/itinerary_service.py
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.itinerary import Itinerary
from ..models.itinerary_item import ItineraryItem
from ..schemas.itinerary import (
    ItineraryCreate, 
    ItineraryUpdate, 
    ItineraryItemCreate, 
    ItineraryItemUpdate,
    ItineraryReorderRequest
)
from datetime import datetime

class ItineraryService:
    def __init__(self, db: Session):
        self.db = db

    def get_itinerary(self, itinerary_id: int) -> Optional[Itinerary]:
        return self.db.query(Itinerary).filter(Itinerary.id == itinerary_id).first()

    def get_user_itineraries(self, user_id: int) -> List[Itinerary]:
        return self.db.query(Itinerary).filter(Itinerary.user_id == user_id).all()

    def create_itinerary(self, user_id: int, itinerary_data: ItineraryCreate) -> Itinerary:
        db_itinerary = Itinerary(
            user_id=user_id,
            name=itinerary_data.name,
            description=itinerary_data.description,
            start_date=itinerary_data.start_date,
            end_date=itinerary_data.end_date,
            total_budget=itinerary_data.total_budget,
            currency=itinerary_data.currency
        )
        self.db.add(db_itinerary)
        self.db.commit()
        self.db.refresh(db_itinerary)
        return db_itinerary

    def update_itinerary(self, itinerary_id: int, itinerary_data: ItineraryUpdate) -> Optional[Itinerary]:
        db_itinerary = self.get_itinerary(itinerary_id)
        if not db_itinerary:
            return None
        
        for field, value in itinerary_data.dict(exclude_unset=True).items():
            setattr(db_itinerary, field, value)
        
        db_itinerary.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_itinerary)
        return db_itinerary

    def delete_itinerary(self, itinerary_id: int) -> bool:
        db_itinerary = self.get_itinerary(itinerary_id)
        if not db_itinerary:
            return False
        
        self.db.delete(db_itinerary)
        self.db.commit()
        return True

    def add_item_to_itinerary(self, itinerary_id: int, item_data: ItineraryItemCreate) -> Optional[ItineraryItem]:
        # Verify itinerary exists
        itinerary = self.get_itinerary(itinerary_id)
        if not itinerary:
            return None
        
        db_item = ItineraryItem(
            itinerary_id=itinerary_id,
            title=item_data.title,
            description=item_data.description,
            day_number=item_data.day_number,
            order=item_data.order,
            start_time=item_data.start_time,
            end_time=item_data.end_time,
            estimated_cost=item_data.estimated_cost,
            notes=item_data.notes,
            poi_id=item_data.poi_id,
            event_id=item_data.event_id
        )
        
        self.db.add(db_item)
        self.db.commit()
        self.db.refresh(db_item)
        return db_item

    def update_itinerary_item(self, item_id: int, item_data: ItineraryItemUpdate) -> Optional[ItineraryItem]:
        db_item = self.db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
        if not db_item:
            return None
        
        for field, value in item_data.dict(exclude_unset=True).items():
            setattr(db_item, field, value)
        
        db_item.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_item)
        return db_item

    def delete_itinerary_item(self, item_id: int) -> bool:
        db_item = self.db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
        if not db_item:
            return False
        
        self.db.delete(db_item)
        self.db.commit()
        return True

    def reorder_items(self, itinerary_id: int, reorder_data: ItineraryReorderRequest) -> bool:
        # Verify itinerary exists
        itinerary = self.get_itinerary(itinerary_id)
        if not itinerary:
            return False
        
        # Update each item
        for item_update in reorder_data.items:
            db_item = self.db.query(ItineraryItem).filter(
                ItineraryItem.id == item_update.id,
                ItineraryItem.itinerary_id == itinerary_id
            ).first()
            
            if db_item:
                db_item.day_number = item_update.day_number
                db_item.order = item_update.order
        
        self.db.commit()
        return True

    def get_itinerary_items(self, itinerary_id: int) -> List[ItineraryItem]:
        return self.db.query(ItineraryItem).filter(
            ItineraryItem.itinerary_id == itinerary_id
        ).order_by(ItineraryItem.day_number, ItineraryItem.order).all()

# Singleton instance for dependency injection
def get_itinerary_service(db: Session):
    return ItineraryService(db)
