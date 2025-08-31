from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging

from ..dependencies import get_current_user, get_db
from ...models.user import User
from ...models.sos import SOSAlert, EmergencyContact
from ...schemas.safety import (
    SOSAlertCreate, SOSAlertResponse, 
    EmergencyContactCreate, EmergencyContactResponse
)
from ...services.notification_service import send_sos_notification

router = APIRouter(prefix="/safety", tags=["safety"])
logger = logging.getLogger(__name__)

@router.post("/sos", response_model=SOSAlertResponse)
async def send_sos_alert(
    sos_data: SOSAlertCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Send SOS alert with user's location
    """
    try:
        # Create SOS alert record
        db_sos = SOSAlert(
            user_id=current_user.id,
            latitude=sos_data.location.latitude,
            longitude=sos_data.location.longitude,
            accuracy=sos_data.location.accuracy,
            message=sos_data.message,
            device_id=sos_data.device_id
        )
        db.add(db_sos)
        db.commit()
        db.refresh(db_sos)
        
        # Get user's emergency contacts
        emergency_contacts = db.query(EmergencyContact).filter(
            EmergencyContact.user_id == current_user.id
        ).all()
        
        # Get default emergency services
        default_contacts = [
            {"name": "Police", "number": "112"},
            {"name": "Ambulance", "number": "102"},
            {"name": "Women Helpline", "number": "181"}
        ]
        
        # Send notifications (in real implementation, this would send SMS/emails)
        await send_sos_notification(
            user=current_user,
            location=sos_data.location,
            message=sos_data.message,
            emergency_contacts=emergency_contacts,
            default_contacts=default_contacts
        )
        
        logger.info(f"SOS alert sent by user {current_user.id}")
        
        return db_sos
        
    except Exception as e:
        logger.error(f"Error sending SOS alert: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send SOS alert"
        )

@router.get("/emergency-contacts", response_model=List[EmergencyContactResponse])
async def get_emergency_contacts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's emergency contacts
    """
    try:
        contacts = db.query(EmergencyContact).filter(
            EmergencyContact.user_id == current_user.id
        ).all()
        return contacts
    except Exception as e:
        logger.error(f"Error fetching emergency contacts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch emergency contacts"
        )

@router.post("/emergency-contacts", response_model=EmergencyContactResponse)
async def add_emergency_contact(
    contact_data: EmergencyContactCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add emergency contact for user
    """
    try:
        # Check if contact already exists
        existing_contact = db.query(EmergencyContact).filter(
            EmergencyContact.user_id == current_user.id,
            EmergencyContact.phone_number == contact_data.phone_number
        ).first()
        
        if existing_contact:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Emergency contact already exists"
            )
        
        # Create new emergency contact
        db_contact = EmergencyContact(
            user_id=current_user.id,
            name=contact_data.name,
            phone_number=contact_data.phone_number,
            relationship=contact_data.relationship,
            is_active=True
        )
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)
        
        logger.info(f"Emergency contact added for user {current_user.id}")
        return db_contact
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding emergency contact: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add emergency contact"
        )

@router.delete("/emergency-contacts/{contact_id}")
async def remove_emergency_contact(
    contact_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Remove emergency contact
    """
    try:
        contact = db.query(EmergencyContact).filter(
            EmergencyContact.id == contact_id,
            EmergencyContact.user_id == current_user.id
        ).first()
        
        if not contact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Emergency contact not found"
            )
        
        db.delete(contact)
        db.commit()
        
        logger.info(f"Emergency contact removed for user {current_user.id}")
        return {"message": "Emergency contact removed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing emergency contact: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to remove emergency contact"
        )