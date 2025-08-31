from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .... import models
from ....config.database import get_db

router = APIRouter()

@router.get("/nearby")
def get_nearby_pois(lat: float, lng: float, db: Session = Depends(get_db)):
    # This is a dummy implementation.
    # In a real application, you would query the database
    # to find nearby POIs based on the provided latitude and longitude.
    pois = [
        {
            "id": 1,
            "name": "Mehrangarh Fort",
            "description": "Perched on a hilltop...",
            "lat": 26.325,
            "lng": 73.0167,
            "category": "fort",
            "distance_km": 2.3,
            "address": "Mehrangarh Fort, Jodhpur...",
            "image_url": "https://example.com/image.jpg",
            "audio_url": "https://example.com/mehrangarh.mp3"
        }
    ]
    return {"pois": pois}
