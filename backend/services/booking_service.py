# backend/services/booking_service.py
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.booking import Booking
from ..models.guide import Guide
from ..models.user import User
from ..schemas.booking import BookingCreate, BookingUpdate
from datetime import datetime, timedelta
import math

class BookingService:
    def __init__(self, db: Session):
        self.db = db

    def get_booking_by_id(self, booking_id: int) -> Optional[Booking]:
        return self.db.query(Booking).filter(Booking.id == booking_id).first()

    def get_bookings_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Booking]:
        return self.db.query(Booking)
            .filter(Booking.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()

    def get_bookings_by_guide(self, guide_id: int, skip: int = 0, limit: int = 100) -> List[Booking]:
        return self.db.query(Booking)
            .filter(Booking.guide_id == guide_id)
            .offset(skip)
            .limit(limit)
            .all()

    def get_bookings_by_status(self, status: str, skip: int = 0, limit: int = 100) -> List[Booking]:
        return self.db.query(Booking)
            .filter(Booking.status == status)
            .offset(skip)
            .limit(limit)
            .all()

    def create_booking(self, booking_data: BookingCreate) -> Booking:
        # Validate guide exists and is verified
        guide = self.db.query(Guide).filter(
            Guide.id == booking_data.guide_id,
            Guide.is_verified == True
        ).first()
        
        if not guide:
            raise ValueError("Verified guide not found")
            
        # Validate user exists
        user = self.db.query(User).filter(User.id == booking_data.user_id).first()
        if not user:
            raise ValueError("User not found")
            
        # Validate time slots
        if booking_data.start_time >= booking_data.end_time:
            raise ValueError("End time must be after start time")
            
        # Calculate duration and validate
        duration = (booking_data.end_time - booking_data.start_time).total_seconds() / 3600
        if duration <= 0:
            raise ValueError("Invalid booking duration")
            
        # Calculate amount based on guide's hourly rate if not provided
        amount = booking_data.amount
        if amount <= 0:
            amount = guide.hourly_rate * duration
            
        # Check for overlapping bookings
        overlapping = self.db.query(Booking).filter(
            Booking.guide_id == booking_data.guide_id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.start_time < booking_data.end_time,
            Booking.end_time > booking_data.start_time
        ).first()
        
        if overlapping:
            raise ValueError("Guide is not available during this time slot")
            
        # Create booking
        db_booking = Booking(
            guide_id=booking_data.guide_id,
            user_id=booking_data.user_id,
            start_time=booking_data.start_time,
            end_time=booking_data.end_time,
            duration_hours=round(duration, 2),
            amount=amount,
            currency=booking_data.currency or "INR",
            notes=booking_data.notes,
            meeting_point=booking_data.meeting_point
        )
        
        self.db.add(db_booking)
        self.db.commit()
        self.db.refresh(db_booking)
        
        return db_booking

    def update_booking(self, booking_id: int, booking_data: BookingUpdate) -> Booking:
        db_booking = self.get_booking_by_id(booking_id)
        if not db_booking:
            raise ValueError("Booking not found")
            
        update_data = booking_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_booking, key, value)
            
        db_booking.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_booking)
        return db_booking

    def cancel_booking(self, booking_id: int, reason: Optional[str] = None) -> Booking:
        db_booking = self.get_booking_by_id(booking_id)
        if not db_booking:
            raise ValueError("Booking not found")
            
        if db_booking.status in ["canceled", "completed"]:
            raise ValueError("Booking cannot be canceled")
            
        # Check cancellation policy (24 hours before)
        if datetime.utcnow() > db_booking.start_time - timedelta(hours=24):
            raise ValueError("Cannot cancel booking within 24 hours of start time")
            
        db_booking.status = "canceled"
        db_booking.cancellation_reason = reason
        db_booking.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(db_booking)
        return db_booking

    def confirm_booking(self, booking_id: int) -> Booking:
        db_booking = self.get_booking_by_id(booking_id)
        if not db_booking:
            raise ValueError("Booking not found")
            
        if db_booking.status != "pending":
            raise ValueError("Only pending bookings can be confirmed")
            
        db_booking.status = "confirmed"
        db_booking.updated_at = datetime.utcnow()
        
        # Update guide's total bookings
        guide = self.db.query(Guide).filter(Guide.id == db_booking.guide_id).first()
        if guide:
            guide.total_bookings += 1
            
        self.db.commit()
        self.db.refresh(db_booking)
        return db_booking

    def complete_booking(self, booking_id: int) -> Booking:
        db_booking = self.get_booking_by_id(booking_id)
        if not db_booking:
            raise ValueError("Booking not found")
            
        if db_booking.status != "confirmed":
            raise ValueError("Only confirmed bookings can be completed")
            
        if datetime.utcnow() < db_booking.end_time:
            raise ValueError("Booking cannot be completed before end time")
            
        db_booking.status = "completed"
        db_booking.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_booking)
        return db_booking

    def get_upcoming_bookings(self, user_id: Optional[int] = None, guide_id: Optional[int] = None) -> List[Booking]:
        query = self.db.query(Booking).filter(Booking.status == "confirmed")
        
        if user_id:
            query = query.filter(Booking.user_id == user_id)
        if guide_id:
            query = query.filter(Booking.guide_id == guide_id)
            
        return query.filter(Booking.start_time > datetime.utcnow()).all()

    def get_booking_history(self, user_id: Optional[int] = None, guide_id: Optional[int] = None) -> List[Booking]:
        query = self.db.query(Booking)
        
        if user_id:
            query = query.filter(Booking.user_id == user_id)
        if guide_id:
            query = query.filter(Booking.guide_id == guide_id)
            
        return query.filter(Booking.status.in_(["completed", "canceled"])).all()

booking_service = BookingService
