"""
Database seeding script for initial data population
"""
import json
import os
from sqlalchemy.orm import Session
from sqlalchemy import text
from geoalchemy2 import Geometry

# Add backend to path
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.database import get_db, engine
from models.poi import POI

def load_sample_pois():
    """Load sample POIs from JSON file"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(script_dir, '..', 'static', 'sample_pois.json')
    
    with open(json_path, 'r') as f:
        pois_data = json.load(f)
    
    return pois_data

def seed_pois(db: Session):
    """Seed POIs into database"""
    pois_data = load_sample_pois()
    
    print(f"Seeding {len(pois_data)} POIs...")
    
    for poi_data in pois_data:
        # Check if POI already exists
        existing_poi = db.query(POI).filter(POI.name == poi_data['name']).first()
        if existing_poi:
            print(f"Skipping existing POI: {poi_data['name']}")
            continue
            
        # Create new POI
        new_poi = POI(**poi_data)
        
        # Set location geometry
        new_poi.location = text(f"ST_SetSRID(ST_MakePoint({poi_data['lng']}, {poi_data['lat']}), 4326)")
        
        db.add(new_poi)
    
    db.commit()
    print("POI seeding completed!")

def main():
    """Main seeding function"""
    db = next(get_db())
    
    try:
        seed_pois(db)
        print("Database seeding completed successfully!")
    except Exception as e:
        print(f"Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
