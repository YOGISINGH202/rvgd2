# backend/services/geolocation_service.py (add these functions)
import math
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models.gem import Gem
from ..models.gem_post import GemPost

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two points in kilometers using Haversine formula
    """
    R = 6371  # Earth's radius in kilometers
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = (math.sin(dlat/2) * math.sin(dlat/2) + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
         math.sin(dlon/2) * math.sin(dlon/2))
    
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    distance = R * c
    
    return distance

def get_gems_in_radius(db: Session, center_lat: float, center_lon: float, radius_km: float):
    """
    Get gems within specified radius (simplified version - production would use PostGIS)
    """
    all_gems = db.query(Gem).filter(Gem.status == "verified").all()
    
    nearby_gems = []
    for gem in all_gems:
        if gem.latitude and gem.longitude:
            distance = calculate_distance(
                center_lat, center_lon, 
                gem.latitude, gem.longitude
            )
            if distance <= radius_km:
                nearby_gems.append((gem, distance))
    
    # Sort by distance
    nearby_gems.sort(key=lambda x: x[1])
    return nearby_gems

def get_posts_for_gem_in_radius(db: Session, gem_id: int, center_lat: float, center_lon: float, max_distance_km: float = 15.0):
    """
    Get posts for a specific gem within radius, ordered by votes
    """
    # First get the gem to check its location
    gem = db.query(Gem).filter(Gem.id == gem_id).first()
    if not gem or not gem.latitude or not gem.longitude:
        return []
    
    # Check if gem is within max distance
    distance = calculate_distance(center_lat, center_lon, gem.latitude, gem.longitude)
    if distance > max_distance_km:
        return []
    
    # Get posts ordered by votes
    posts = db.query(GemPost).filter(GemPost.gem_id == gem_id).order_by(GemPost.votes.desc()).all()
    return posts
