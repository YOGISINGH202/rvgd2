# backend/api/v1/gems.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import os
from pathlib import Path

from ...models.gem import Gem
from ...schemas.gem import GemCreate, GemUpdate, Gem, GemWithUser, GemVoteResponse
from ...config.database import get_db
from ...services.gem_service import (
    get_gem, get_gems, create_gem, vote_gem, update_gem_status, 
    get_top_gems, get_gems_by_location
)
from ...services.file_storage_service import upload_file_to_s3
from ...services.geolocation_service import get_gems_in_radius, calculate_distance

router = APIRouter(prefix="/gems", tags=["gems"])

@router.post("/", response_model=Gem)
async def create_gem_endpoint(
    title: str = Form(...),
    description: str = Form(...),
    latitude: Optional[str] = Form(None),
    longitude: Optional[str] = Form(None),
    user_id: int = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """
    Submit a new hidden gem
    """
    # Upload image if provided
    image_url = None
    if image:
        try:
            # Generate unique filename
            file_extension = os.path.splitext(image.filename)[1]
            unique_filename = f"gems/{uuid.uuid4()}{file_extension}"
            
            # Upload to S3 (or local storage for development)
            image_url = await upload_file_to_s3(image, unique_filename)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to upload image: {str(e)}")
    
    # Create gem object
    gem_data = GemCreate(
        title=title,
        description=description,
        latitude=latitude,
        longitude=longitude
    )
    
    db_gem = create_gem(db, gem_data, user_id, image_url)
    return db_gem

@router.get("/", response_model=List[GemWithUser])
def read_gems(
    skip: int = 0,
    limit: int = 100,
    status: str = "verified",
    latitude: Optional[float] = Query(None),
    longitude: Optional[float] = Query(None),
    radius: float = Query(10.0),
    db: Session = Depends(get_db)
):
    """
    Get all gems, optionally filtered by location
    """
    if latitude is not None and longitude is not None:
        # Location-based filtering
        gems = get_gems_by_location(db, latitude, longitude, radius)
    else:
        # Standard filtering
        gems = get_gems(db, skip=skip, limit=limit, status=status)
    
    # Add user information
    result = []
    for gem in gems:
        gem_dict = gem.__dict__.copy()
        if gem.user:
            gem_dict['user_name'] = gem.user.name if hasattr(gem.user, 'name') else gem.user.email
        else:
            gem_dict['user_name'] = "Anonymous"
        result.append(GemWithUser(**gem_dict))
    
    return result

@router.get("/nearby", response_model=List[Gem])
def get_nearby_gems(
    latitude: float,
    longitude: float,
    radius_km: float = 5.0,  # Default 5km radius
    db: Session = Depends(get_db)
):
    """
    Get nearby gems based on user location
    """
    nearby_gems_with_distance = get_gems_in_radius(db, latitude, longitude, radius_km)
    
    # Convert to response format with distance info
    result = []
    for gem, distance in nearby_gems_with_distance:
        gem_dict = gem.__dict__.copy()
        if gem.user:
            gem_dict['user_name'] = gem.user.name if hasattr(gem.user, 'name') else gem.user.email
        else:
            gem_dict['user_name'] = "Anonymous"
        result.append(Gem(**gem_dict))
    
    return result

@router.get("/discover", response_model=List[Gem])
def discover_gems_by_expanding_radius(
    latitude: float,
    longitude: float,
    max_radius_km: float = 15.0,
    db: Session = Depends(get_db)
):
    """
    Discover gems by expanding radius from 5km to max_radius_km
    """
    all_found_gems = []
    processed_gem_ids = set()
    
    # Check radii in expanding order: 5km, 10km, 15km
    for radius in [5.0, 10.0, min(15.0, max_radius_km)]:
        nearby_gems_with_distance = get_gems_in_radius(db, latitude, longitude, radius)
        
        # Add only new gems (not already found in smaller radius)
        for gem, distance in nearby_gems_with_distance:
            if gem.id not in processed_gem_ids:
                all_found_gems.append((gem, distance))
                processed_gem_ids.add(gem.id)
    
    # Sort by distance (closest first)
    all_found_gems.sort(key=lambda x: x[1])
    
    # Convert to response format
    result = []
    for gem, distance in all_found_gems:
        gem_dict = gem.__dict__.copy()
        if gem.user:
            gem_dict['user_name'] = gem.user.name if hasattr(gem.user, 'name') else gem.user.email
        else:
            gem_dict['user_name'] = "Anonymous"
        result.append(Gem(**gem_dict))
    
    return result

@router.get("/top", response_model=List[Gem])
def read_top_gems(
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """
    Get top voted gems
    """
    gems = get_top_gems(db, limit=limit)
    return gems

@router.get("/{gem_id}", response_model=GemWithUser)
def read_gem(
    gem_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific gem by ID
    """
    db_gem = get_gem(db, gem_id)
    if db_gem is None:
        raise HTTPException(status_code=404, detail="Gem not found")
    
    # Add user information
    gem_dict = db_gem.__dict__.copy()
    if db_gem.user:
        gem_dict['user_name'] = db_gem.user.name if hasattr(db_gem.user, 'name') else db_gem.user.email
    else:
        gem_dict['user_name'] = "Anonymous"
        
    return GemWithUser(**gem_dict)

@router.patch("/{gem_id}/vote", response_model=GemVoteResponse)
def vote_gem_endpoint(
    gem_id: int,
    db: Session = Depends(get_db)
):
    """
    Vote for a gem
    """
    db_gem = vote_gem(db, gem_id)
    if db_gem is None:
        raise HTTPException(status_code=404, detail="Gem not found")
    
    return GemVoteResponse(
        message="Vote recorded successfully",
        new_votes=db_gem.votes
    )

@router.patch("/{gem_id}/status", response_model=Gem)
def update_gem_status_endpoint(
    gem_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """
    Update gem status (admin only in production)
    """
    db_gem = update_gem_status(db, gem_id, status)
    if db_gem is None:
        raise HTTPException(status_code=404, detail="Gem not found")
    
    return db_gem

@router.delete("/{gem_id}")
def delete_gem_endpoint(
    gem_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a gem (admin only in production)
    """
    success = delete_gem(db, gem_id)
    if not success:
        raise HTTPException(status_code=404, detail="Gem not found")
    
    return {"message": "Gem deleted successfully"}
