# backend/api/v1/bookings.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from ...models.booking import Booking
from ...schemas.booking import BookingCreate, BookingUpdate, Booking, BookingListResponse, BookingWithDetails
from ...services.booking_service import BookingService
from ...config.database import get_db
from ...api.v1.auth import get_current_user
from ...models.user import User

router = APIRouter(prefix="/bookings", tags=["bookings"])

def get_booking_service(db: Session = Depends(get_db)):
    return BookingService(db)

@router.get("/", response_model=BookingListResponse)
def get_bookings(
    skip: int = 0,
    limit: int = 100,
    status: str = Query(None, description="Filter by booking status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's bookings"""
    service = BookingService(db)
    
    if status:
        bookings = service.get_bookings_by_status(status, skip=skip, limit=limit)
    else:
        # Get bookings where user is either client or guide
        client_bookings = service.get_bookings_by_user(current_user.id, skip=skip, limit=limit//2)
        guide_bookings = service.get_bookings_by_guide(current_user.id, skip=skip, limit=limit//2) if hasattr(current_user, 'guide') and current_user.guide else []
        bookings = client_bookings + guide_bookings
    
    total = len(bookings)
    return BookingListResponse(bookings=bookings, total=total)

@router.get("/{booking_id}", response_model=BookingWithDetails)
def get_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get booking by ID"""
    service = BookingService(db)
    booking = service.get_booking_by_id(booking_id)
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    # Only allow booking owner or guide to view
    if booking.user_id != current_user.id and booking.guide_id != (current_user.guide.id if current_user.guide else None):
        raise HTTPException(status_code=403, detail="Not authorized to view this booking")
        
    return booking

@router.post("/", response_model=Booking)
def create_booking(
    booking: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new booking"""
    service = BookingService(db)
    
    # Only allow users to book for themselves
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to create booking for this user")
        
    try:
        created_booking = service.create_booking(booking)
        return created_booking
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{booking_id}", response_model=Booking)
def update_booking(
    booking_id: int,
    booking_update: BookingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update booking"""
    service = BookingService(db)
    existing_booking = service.get_booking_by_id(booking_id)
    
    if not existing_booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    # Allow booking owner or admin to update
    if existing_booking.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to update this booking")
        
    try:
        updated_booking = service.update_booking(booking_id, booking_update)
        return updated_booking
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{booking_id}/confirm")
def confirm_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Confirm a booking (guide action)"""
    service = BookingService(db)
    booking = service.get_booking_by_id(booking_id)
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    # Only guide can confirm their own booking
    if not current_user.guide or current_user.guide.id != booking.guide_id:
        raise HTTPException(status_code=403, detail="Not authorized to confirm this booking")
        
    try:
        confirmed_booking = service.confirm_booking(booking_id)
        return {"message": "Booking confirmed successfully", "booking": confirmed_booking}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel a booking"""
    service = BookingService(db)
    booking = service.get_booking_by_id(booking_id)
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    # Allow booking owner or admin to cancel
    if booking.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to cancel this booking")
        
    try:
        canceled_booking = service.cancel_booking(booking_id, reason)
        return {"message": "Booking canceled successfully", "booking": canceled_booking}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{booking_id}/complete")
def complete_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Complete a booking (guide action)"""
    service = BookingService(db)
    booking = service.get_booking_by_id(booking_id)
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    # Only guide can complete their own booking
    if not current_user.guide or current_user.guide.id != booking.guide_id:
        raise HTTPException(status_code=403, detail="Not authorized to complete this booking")
        
    try:
        completed_booking = service.complete_booking(booking_id)
        return {"message": "Booking completed successfully", "booking": completed_booking}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/upcoming", response_model=BookingListResponse)
def get_upcoming_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get upcoming bookings for current user"""
    service = BookingService(db)
    
    # Get bookings where user is either client or guide
    client_upcoming = service.get_upcoming_bookings(user_id=current_user.id)
    guide_upcoming = service.get_upcoming_bookings(guide_id=current_user.guide.id if current_user.guide else None)
    
    all_upcoming = client_upcoming + guide_upcoming if guide_upcoming else client_upcoming
    total = len(all_upcoming)
    return BookingListResponse(bookings=all_upcoming, total=total)