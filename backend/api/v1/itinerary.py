# backend/api/v1/itinerary.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..schemas.itinerary import (
    ItineraryCreate,
    ItineraryUpdate,
    ItineraryResponse,
    ItineraryItemCreate,
    ItineraryItemUpdate,
    ItineraryItemResponse,
    ItineraryReorderRequest
)
from ..services.itinerary_service import get_itinerary_service
from ..config.database import get_db
from ..services.auth_service import get_current_user
from ..models.user import User

router = APIRouter(prefix="/itineraries", tags=["itineraries"])

@router.post("/", response_model=ItineraryResponse)
def create_itinerary(
    itinerary: ItineraryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new itinerary for the current user
    """
    try:
        itinerary_service = get_itinerary_service(db)
        db_itinerary = itinerary_service.create_itinerary(current_user.id, itinerary)
        return db_itinerary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create itinerary: {str(e)}"
        )

@router.get("/", response_model=List[ItineraryResponse])
def get_user_itineraries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all itineraries for the current user
    """
    try:
        itinerary_service = get_itinerary_service(db)
        return itinerary_service.get_user_itineraries(current_user.id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch itineraries: {str(e)}"
        )

@router.get("/{itinerary_id}", response_model=ItineraryResponse)
def get_itinerary(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific itinerary by ID
    """
    try:
        itinerary_service = get_itinerary_service(db)
        db_itinerary = itinerary_service.get_itinerary(itinerary_id)
        
        if not db_itinerary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Itinerary not found"
            )
        
        # Check if user owns this itinerary
        if db_itinerary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access this itinerary"
            )
        
        return db_itinerary
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch itinerary: {str(e)}"
        )

@router.put("/{itinerary_id}", response_model=ItineraryResponse)
def update_itinerary(
    itinerary_id: int,
    itinerary_update: ItineraryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update an existing itinerary
    """
    try:
        itinerary_service = get_itinerary_service(db)
        db_itinerary = itinerary_service.get_itinerary(itinerary_id)
        
        if not db_itinerary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Itinerary not found"
            )
        
        # Check if user owns this itinerary
        if db_itinerary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this itinerary"
            )
        
        updated_itinerary = itinerary_service.update_itinerary(itinerary_id, itinerary_update)
        if not updated_itinerary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Itinerary not found"
            )
        
        return updated_itinerary
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update itinerary: {str(e)}"
        )

@router.delete("/{itinerary_id}")
def delete_itinerary(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete an itinerary
    """
    try:
        itinerary_service = get_itinerary_service(db)
        db_itinerary = itinerary_service.get_itinerary(itinerary_id)
        
        if not db_itinerary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Itinerary not found"
            )
        
        # Check if user owns this itinerary
        if db_itinerary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this itinerary"
            )
        
        success = itinerary_service.delete_itinerary(itinerary_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Itinerary not found"
            )
        
        return {"message": "Itinerary deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete itinerary: {str(e)}"
        )

# Itinerary Items Routes

@router.post("/{itinerary_id}/items", response_model=ItineraryItemResponse)
def add_item_to_itinerary(
    itinerary_id: int,
    item: ItineraryItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add an item to an existing itinerary
    """
    try:
        itinerary_service = get_itinerary_service(db)
        db_itinerary = itinerary_service.get_itinerary(itinerary_id)
        
        if not db_itinerary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Itinerary not found"
            )
        
        # Check if user owns this itinerary
        if db_itinerary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to modify this itinerary"
            )
        
        db_item = itinerary_service.add_item_to_itinerary(itinerary_id, item)
        if not db_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Failed to add item to itinerary"
            )
        
        return db_item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add item: {str(e)}"
        )

@router.put("/items/{item_id}", response_model=ItineraryItemResponse)
def update_itinerary_item(
    item_id: int,
    item_update: ItineraryItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update an existing itinerary item
    """
    try:
        itinerary_service = get_itinerary_service(db)
        
        # First get the item to check ownership
        db_item = itinerary_service.db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
        if not db_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )
        
        # Check if user owns the itinerary this item belongs to
        db_itinerary = itinerary_service.get_itinerary(db_item.itinerary_id)
        if not db_itinerary or db_itinerary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this item"
            )
        
        updated_item = itinerary_service.update_itinerary_item(item_id, item_update)
        if not updated_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )
        
        return updated_item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update item: {str(e)}"
        )

@router.delete("/items/{item_id}")
def delete_itinerary_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete an itinerary item
    """
    try:
        itinerary_service = get_itinerary_service(db)
        
        # First get the item to check ownership
        db_item = itinerary_service.db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
        if not db_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )
        
        # Check if user owns the itinerary this item belongs to
        db_itinerary = itinerary_service.get_itinerary(db_item.itinerary_id)
        if not db_itinerary or db_itinerary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this item"
            )
        
        success = itinerary_service.delete_itinerary_item(item_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )
        
        return {"message": "Item deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete item: {str(e)}"
        )

@router.put("/{itinerary_id}/items/reorder")
def reorder_items(
    itinerary_id: int,
    reorder_request: ItineraryReorderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reorder items in an itinerary
    """
    try:
        itinerary_service = get_itinerary_service(db)
        db_itinerary = itinerary_service.get_itinerary(itinerary_id)
        
        if not db_itinerary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Itinerary not found"
            )
        
        # Check if user owns this itinerary
        if db_itinerary.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to reorder items in this itinerary"
            )
        
        success = itinerary_service.reorder_items(itinerary_id, reorder_request)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to reorder items"
            )
        
        return {"message": "Items reordered successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reorder items: {str(e)}"
        )

# Register router in main.py
# Add this to backend/main.py:
# from .api.v1 import itinerary
# app.include_router(itinerary.router)
