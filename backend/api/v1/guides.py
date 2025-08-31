# backend/api/v1/guides.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ...models.guide import Guide
from ...schemas.guide import GuideCreate, GuideUpdate, Guide, GuideListResponse, GuideWithUser
from ...services.guide_service import GuideService
from ...config.database import get_db
from ...api.v1.auth import get_current_user
from ...models.user import User

router = APIRouter(prefix="/guides", tags=["guides"])

def get_guide_service(db: Session = Depends(get_db)):
    return GuideService(db)

@router.get("/", response_model=GuideListResponse)
def get_guides(
    skip: int = 0,
    limit: int = 100,
    verified_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get list of guides"""
    service = GuideService(db)
    guides = service.get_all_guides(skip=skip, limit=limit, verified_only=verified_only)
    total = len(guides)
    return GuideListResponse(guides=guides, total=total)

@router.get("/search", response_model=GuideListResponse)
def search_guides(
    query: str = Query(None, description="Search term for guide name, bio, or specialities"),
    language: str = Query(None, description="Filter by language"),
    db: Session = Depends(get_db)
):
    """Search guides by name, bio, specialities, or language"""
    service = GuideService(db)
    guides = service.search_guides(query=query, language=language)
    total = len(guides)
    return GuideListResponse(guides=guides, total=total)

@router.get("/top-rated", response_model=GuideListResponse)
def get_top_rated_guides(
    limit: int = Query(10, description="Number of guides to return"),
    db: Session = Depends(get_db)
):
    """Get top-rated guides"""
    service = GuideService(db)
    guides = service.get_top_rated_guides(limit=limit)
    total = len(guides)
    return GuideListResponse(guides=guides, total=total)

@router.get("/{guide_id}", response_model=GuideWithUser)
def get_guide(
    guide_id: int,
    db: Session = Depends(get_db)
):
    """Get guide by ID"""
    service = GuideService(db)
    guide = service.get_guide_by_id(guide_id)
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found")
    return guide

@router.post("/", response_model=Guide)
def create_guide(
    guide: GuideCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new guide profile"""
    service = GuideService(db)
    try:
        # Only allow users to create guide profile for themselves
        if guide.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to create guide for this user")
            
        created_guide = service.create_guide(guide)
        return created_guide
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{guide_id}", response_model=Guide)
def update_guide(
    guide_id: int,
    guide_update: GuideUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update guide profile"""
    service = GuideService(db)
    existing_guide = service.get_guide_by_id(guide_id)
    
    if not existing_guide:
        raise HTTPException(status_code=404, detail="Guide not found")
        
    # Allow guide to update their own profile or admin
    if existing_guide.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to update this guide")
        
    try:
        updated_guide = service.update_guide(guide_id, guide_update)
        return updated_guide
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{guide_id}")
def delete_guide(
    guide_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete guide profile"""
    service = GuideService(db)
    guide = service.get_guide_by_id(guide_id)
    
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found")
        
    # Allow guide to delete their own profile or admin
    if guide.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to delete this guide")
        
    success = service.delete_guide(guide_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to delete guide")
        
    return {"message": "Guide deleted successfully"}

@router.post("/{guide_id}/verify")
def verify_guide(
    guide_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify a guide (admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
        
    service = GuideService(db)
    try:
        verified_guide = service.verify_guide(guide_id)
        return {"message": "Guide verified successfully", "guide": verified_guide}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))