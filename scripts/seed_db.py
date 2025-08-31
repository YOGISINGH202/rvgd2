#!/usr/bin/env python3

"""
Database Seeding Script for Rajasthan Voice Tour Guide
Populates the database with initial data for development and testing
"""

import os
import sys
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import random
import uuid

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    from passlib.context import CryptContext
except ImportError as e:
    print(f"Required packages not installed: {e}")
    print("Please install: sqlalchemy, psycopg2, passlib")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class DatabaseSeeder:
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        self.Session = sessionmaker(bind=self.engine)
        
    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt"""
        return pwd_context.hash(password)
    
    def seed_users(self, count: int = 50) -> List[int]:
        """Seed the database with test users"""
        logger.info(f"Seeding {count} users...")
        
        session = self.Session()
        user_ids = []
        
        try:
            # Sample user data
            first_names = ['Aarav', 'Vivaan', 'Aditya', 'Arjun', 'Reyansh', 'Sai', 'Krishna', 'Rudra', 'Dhruv', 'Kabir',
                          'Priya', 'Riya', 'Anaya', 'Diya', 'Isha', 'Aisha', 'Kiara', 'Anika', 'Neha', 'Kavya']
            
            last_names = ['Sharma', 'Verma', 'Gupta', 'Patel', 'Reddy', 'Singh', 'Kumar', 'Das', 'Jain', 'Mehta',
                         'Chopra', 'Rao', 'Mishra', 'Kaur', 'Pillai', 'Nair', 'Iyer', 'Trivedi', 'Agarwal', 'Bhatia']
            
            cities = ['Jaipur', 'Jodhpur', 'Udaipur', 'Jaisalmer', 'Bikaner', 'Ajmer', 'Pushkar', 'Mount Abu']
            states = ['Rajasthan', 'Gujarat', 'Madhya Pradesh', 'Punjab', 'Haryana']
            countries = ['India', 'USA', 'UK', 'Canada', 'Australia', 'Germany']
            
            for i in range(count):
                email = f"user{i+1}@example.com"
                password_hash = self.hash_password(f"password{i+1}")
                first_name = random.choice(first_names)
                last_name = random.choice(last_names)
                full_name = f"{first_name} {last_name}"
                
                # Check if user already exists
                existing_user = session.execute(
                    text("SELECT id FROM users WHERE email = :email"),
                    {"email": email}
                ).fetchone()
                
                if existing_user:
                    user_ids.append(existing_user[0])
                    continue
                
                # Insert user
                result = session.execute(
                    text("""
                        INSERT INTO users (
                            email, password_hash, full_name, phone, 
                            city, state, country, language,
                            created_at, updated_at, is_active, is_verified
                        ) VALUES (
                            :email, :password_hash, :full_name, :phone,
                            :city, :state, :country, :language,
                            :created_at, :updated_at, :is_active, :is_verified
                        ) RETURNING id
                    """),
                    {
                        "email": email,
                        "password_hash": password_hash,
                        "full_name": full_name,
                        "phone": f"+91{random.randint(9000000000, 9999999999)}",
                        "city": random.choice(cities),
                        "state": random.choice(states),
                        "country": random.choice(countries),
                        "language": "en" if random.random() > 0.1 else "hi",
                        "created_at": datetime.now() - timedelta(days=random.randint(1, 365)),
                        "updated_at": datetime.now(),
                        "is_active": True,
                        "is_verified": random.random() > 0.05  # 5% unverified
                    }
                )
                
                user_id = result.fetchone()[0]
                user_ids.append(user_id)
                
                # Insert user profile
                session.execute(
                    text("""
                        INSERT INTO user_profiles (
                            user_id, bio, avatar_url, travel_preferences,
                            created_at, updated_at
                        ) VALUES (
                            :user_id, :bio, :avatar_url, :travel_preferences,
                            :created_at, :updated_at
                        )
                    """),
                    {
                        "user_id": user_id,
                        "bio": f"Travel enthusiast from {random.choice(cities)}",
                        "avatar_url": f"https://example.com/avatars/user{user_id}.jpg",
                        "travel_preferences": json.dumps({
                            "categories": ["historical", "cultural", "food"],
                            "budget": random.choice(["low", "medium", "high"]),
                            "group_size": random.randint(1, 5)
                        }),
                        "created_at": datetime.now(),
                        "updated_at": datetime.now()
                    }
                )
            
            session.commit()
            logger.info(f"Successfully seeded {len(user_ids)} users")
            return user_ids
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to seed users: {str(e)}")
            raise
        finally:
            session.close()
    
    def seed_pois(self, count: int = 100) -> List[int]:
        """Seed the database with Points of Interest"""
        logger.info(f"Seeding {count} POIs...")
        
        session = self.Session()
        poi_ids = []
        
        try:
            # Sample POI data for Rajasthan
            poi_data = [
                {"name": "Hawa Mahal", "category": "historical", "city": "Jaipur", "description": "The Palace of Winds"},
                {"name": "Amber Fort", "category": "historical", "city": "Jaipur", "description": "Majestic hilltop fort"},
                {"name": "City Palace", "category": "historical", "city": "Jaipur", "description": "Royal palace complex"},
                {"name": "Jantar Mantar", "category": "historical", "city": "Jaipur", "description": "Astronomical instruments"},
                {"name": "Lake Palace", "category": "historical", "city": "Udaipur", "description": "Floating palace on Lake Pichola"},
                {"name": "Jag Mandir", "category": "historical", "city": "Udaipur", "description": "Garden palace on an island"},
                {"name": "Mehrangarh Fort", "category": "historical", "city": "Jodhpur", "description": "Impressive hilltop fortress"},
                {"name": "Umaid Bhawan Palace", "category": "historical", "city": "Jodhpur", "description": "Luxury palace hotel"},
                {"name": "Jaisalmer Fort", "category": "historical", "city": "Jaisalmer", "description": "Golden fort in the desert"},
                {"name": "Patwon Ki Haveli", "category": "historical", "city": "Jaisalmer", "description": "Intricate merchant mansion"},
                {"name": "Junagarh Fort", "category": "historical", "city": "Bikaner", "description": "Fort complex with palaces"},
                {"name": "Laxmi Niwas Palace", "category": "historical", "city": "Bikaner", "description": "Former royal residence"},
                {"name": "Pushkar Lake", "category": "religious", "city": "Pushkar", "description": "Sacred lake with ghats"},
                {"name": "Brahma Temple", "category": "religious", "city": "Pushkar", "description": "Rare temple dedicated to Brahma"},
                {"name": "Ranthambore National Park", "category": "natural", "city": "Sawai Madhopur", "description": "Tiger reserve"},
                {"name": "Keoladeo National Park", "category": "natural", "city": "Bharatpur", "description": "Bird sanctuary"},
                {"name": "Desert National Park", "category": "natural", "city": "Jaisalmer", "description": "Desert ecosystem"},
                {"name": "Sariska Tiger Reserve", "category": "natural", "city": "Alwar", "description": "Tiger conservation area"},
                {"name": "Chokhi Dhani", "category": "cultural", "city": "Jaipur", "description": "Rajasthani village resort"},
                {"name": "Rajasthali", "category": "cultural", "city": "Jaipur", "description": "Cultural village experience"}
            ]
            
            # Generate coordinates around Rajasthan
            base_lat = 26.9124  # Jaipur
            base_lng = 75.7873  # Jaipur
            
            for i in range(count):
                if i < len(poi_data):
                    # Use real POI data
                    poi = poi_data[i]
                    name = poi["name"]
                    category = poi["category"]
                    city = poi["city"]
                    description = poi["description"]
                else:
                    # Generate synthetic data
                    categories = ["historical", "natural", "religious", "cultural", "food"]
                    category = random.choice(categories)
                    name = f"{random.choice(['Royal', 'Ancient', 'Sacred', 'Beautiful'])} {random.choice(['Palace', 'Fort', 'Temple', 'Garden', 'Lake'])} {i+1}"
                    city = random.choice(["Jaipur", "Jodhpur", "Udaipur", "Jaisalmer", "Bikaner"])
                    description = f"A beautiful {category} site in {city}"
                
                # Generate coordinates with some variation
                lat = base_lat + random.uniform(-2.0, 2.0)
                lng = base_lng + random.uniform(-2.0, 2.0)
                
                # Check if POI already exists
                existing_poi = session.execute(
                    text("SELECT id FROM pois WHERE name = :name AND latitude = :lat AND longitude = :lng"),
                    {"name": name, "lat": lat, "lng": lng}
                ).fetchone()
                
                if existing_poi:
                    poi_ids.append(existing_poi[0])
                    continue
                
                # Insert POI
                result = session.execute(
                    text("""
                        INSERT INTO pois (
                            name, description, category, address,
                            latitude, longitude, city, state, country,
                            opening_time, closing_time, entry_fee,
                            rating, visit_count, created_at, updated_at,
                            is_active, verified
                        ) VALUES (
                            :name, :description, :category, :address,
                            :latitude, :longitude, :city, :state, :country,
                            :opening_time, :closing_time, :entry_fee,
                            :rating, :visit_count, :created_at, :updated_at,
                            :is_active, :verified
                        ) RETURNING id
                    """),
                    {
                        "name": name,
                        "description": description,
                        "category": category,
                        "address": f"{random.randint(1, 1000)}, {city}, Rajasthan",
                        "latitude": lat,
                        "longitude": lng,
                        "city": city,
                        "state": "Rajasthan",
                        "country": "India",
                        "opening_time": "09:00:00",
                        "closing_time": "18:00:00",
                        "entry_fee": random.choice([0, 20, 50, 100, 200]),
                        "rating": round(random.uniform(3.0, 5.0), 1),
                        "visit_count": random.randint(0, 1000),
                        "created_at": datetime.now() - timedelta(days=random.randint(1, 365)),
                        "updated_at": datetime.now(),
                        "is_active": True,
                        "verified": random.random() > 0.1  # 10% unverified
                    }
                )
                
                poi_id = result.fetchone()[0]
                poi_ids.append(poi_id)
            
            session.commit()
            logger.info(f"Successfully seeded {len(poi_ids)} POIs")
            return poi_ids
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to seed POIs: {str(e)}")
            raise
        finally:
            session.close()
    
    def seed_reviews(self, user_ids: List[int], poi_ids: List[int], count: int = 200) -> List[int]:
        """Seed the database with reviews"""
        logger.info(f"Seeding {count} reviews...")
        
        session = self.Session()
        review_ids = []
        
        try:
            reviews_text = [
                "Absolutely amazing experience! The history and architecture are breathtaking.",
                "Wonderful place to visit. Learned so much about Rajasthani culture.",
                "Beautiful location with great facilities. Highly recommended!",
                "The audio guide was very informative and helpful.",
                "A must-visit destination in Rajasthan. Will definitely come back.",
                "Good experience overall, though it was quite crowded.",
                "Interesting historical site with beautiful views.",
                "Well maintained and clean. Great for families.",
                "The staff was very helpful and friendly.",
                "Amazing photography opportunities everywhere.",
                "Rich cultural experience. Loved the traditional performances.",
                "Beautiful architecture and design. Very impressive.",
                "Great value for money. Worth every penny.",
                "Peaceful and serene environment. Perfect for relaxation.",
                "Educational and entertaining at the same time."
            ]
            
            for i in range(count):
                user_id = random.choice(user_ids) if user_ids else 1
                poi_id = random.choice(poi_ids) if poi_ids else 1
                rating = random.randint(1, 5)
                review_text = random.choice(reviews_text)
                
                # Check if review already exists
                existing_review = session.execute(
                    text("SELECT id FROM reviews WHERE user_id = :user_id AND poi_id = :poi_id"),
                    {"user_id": user_id, "poi_id": poi_id}
                ).fetchone()
                
                if existing_review:
                    review_ids.append(existing_review[0])
                    continue
                
                # Insert review
                result = session.execute(
                    text("""
                        INSERT INTO reviews (
                            user_id, poi_id, rating, comment,
                            created_at, updated_at, is_verified
                        ) VALUES (
                            :user_id, :poi_id, :rating, :comment,
                            :created_at, :updated_at, :is_verified
                        ) RETURNING id
                    """),
                    {
                        "user_id": user_id,
                        "poi_id": poi_id,
                        "rating": rating,
                        "comment": review_text,
                        "created_at": datetime.now() - timedelta(days=random.randint(1, 30)),
                        "updated_at": datetime.now(),
                        "is_verified": random.random() > 0.05  # 5% unverified
                    }
                )
                
                review_id = result.fetchone()[0]
                review_ids.append(review_id)
            
            session.commit()
            logger.info(f"Successfully seeded {len(review_ids)} reviews")
            return review_ids
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to seed reviews: {str(e)}")
            raise
        finally:
            session.close()
    
    def seed_gems(self, user_ids: List[int], count: int = 50) -> List[int]:
        """Seed the database with hidden gems"""
        logger.info(f"Seeding {count} hidden gems...")
        
        session = self.Session()
        gem_ids = []
        
        try:
            gem_titles = [
                "Hidden Street Food Gem",
                "Secret Viewpoint",
                "Local Artisan Workshop",
                "Traditional Music Venue",
                "Ancient Temple Off the Beaten Path",
                "Best Sunset Spot",
                "Local Market Favorite",
                "Traditional Craft Demonstration",
                "Historic Haveli with Stories",
                "Local Guide's Secret Spot"
            ]
            
            gem_descriptions = [
                "This place is known only to locals and offers the most authentic experience.",
                "A hidden gem that most tourists miss but provides incredible value.",
                "Discovered by chance and now one of my favorite spots in the city.",
                "Not in any guidebook but definitely worth a visit.",
                "A local secret that showcases the true essence of Rajasthan.",
                "This spot offers something unique that you won't find anywhere else.",
                "Perfect for travelers looking for authentic local experiences.",
                "A must-visit for those who want to go beyond the typical tourist trail."
            ]
            
            for i in range(count):
                user_id = random.choice(user_ids) if user_ids else 1
                title = random.choice(gem_titles)
                description = random.choice(gem_descriptions)
                
                # Generate coordinates
                lat = 26.9124 + random.uniform(-1.0, 1.0)
                lng = 75.7873 + random.uniform(-1.0, 1.0)
                
                # Insert gem
                result = session.execute(
                    text("""
                        INSERT INTO gems (
                            user_id, title, description, category,
                            latitude, longitude, address, city,
                            upvotes, downvotes, created_at, updated_at,
                            is_active, verified
                        ) VALUES (
                            :user_id, :title, :description, :category,
                            :latitude, :longitude, :address, :city,
                            :upvotes, :downvotes, :created_at, :updated_at,
                            :is_active, :verified
                        ) RETURNING id
                    """),
                    {
                        "user_id": user_id,
                        "title": title,
                        "description": description,
                        "category": random.choice(["food", "viewpoint", "culture", "history", "shopping"]),
                        "latitude": lat,
                        "longitude": lng,
                        "address": f"Hidden location in {random.choice(['Jaipur', 'Jodhpur', 'Udaipur'])}",
                        "city": random.choice(["Jaipur", "Jodhpur", "Udaipur"]),
                        "upvotes": random.randint(0, 100),
                        "downvotes": random.randint(0, 10),
                        "created_at": datetime.now() - timedelta(days=random.randint(1, 60)),
                        "updated_at": datetime.now(),
                        "is_active": True,
                        "verified": random.random() > 0.2  # 20% unverified
                    }
                )
                
                gem_id = result.fetchone()[0]
                gem_ids.append(gem_id)
            
            session.commit()
            logger.info(f"Successfully seeded {len(gem_ids)} gems")
            return gem_ids
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to seed gems: {str(e)}")
            raise
        finally:
            session.close()
    
    def seed_events(self, count: int = 30) -> List[int]:
        """Seed the database with events"""
        logger.info(f"Seeding {count} events...")
        
        session = self.Session()
        event_ids = []
        
        try:
            event_titles = [
                "Traditional Music Night",
                "Cultural Dance Performance",
                "Local Food Festival",
                "Heritage Walk Tour",
                "Photography Workshop",
                "Cooking Class",
                "Artisan Market",
                "Sunset Yoga Session",
                "Storytelling Evening",
                "Traditional Craft Workshop"
            ]
            
            event_descriptions = [
                "Experience the rich musical heritage of Rajasthan with live traditional performances.",
                "Enjoy an evening of classical Rajasthani dance performed by local artists.",
                "Taste authentic local cuisine from various regions of Rajasthan.",
                "Guided walking tour through historical sites with expert commentary.",
                "Learn photography techniques while capturing the beauty of Rajasthan.",
                "Master the art of traditional Rajasthani cooking with local chefs.",
                "Meet local artisans and shop for unique handmade crafts and souvenirs.",
                "Relax and rejuvenate with yoga sessions at beautiful locations.",
                "Listen to captivating stories about Rajasthan's history and legends.",
                "Hands-on workshop to learn traditional crafts from local masters."
            ]
            
            for i in range(count):
                title = random.choice(event_titles)
                description = random.choice(event_descriptions)
                start_time = datetime.now() + timedelta(days=random.randint(1, 30))
                end_time = start_time + timedelta(hours=random.randint(1, 4))
                
                # Insert event
                result = session.execute(
                    text("""
                        INSERT INTO events (
                            title, description, category, location,
                            latitude, longitude, address, city,
                            start_time, end_time, price,
                            max_attendees, created_at, updated_at,
                            is_active, verified
                        ) VALUES (
                            :title, :description, :category, :location,
                            :latitude, :longitude, :address, :city,
                            :start_time, :end_time, :price,
                            :max_attendees, :created_at, :updated_at,
                            :is_active, :verified
                        ) RETURNING id
                    """),
                    {
                        "title": title,
                        "description": description,
                        "category": random.choice(["music", "dance", "food", "tour", "workshop"]),
                        "location": f"{random.choice(['Cultural Center', 'Heritage Site', 'Local Venue'])}",
                        "latitude": 26.9124 + random.uniform(-0.5, 0.5),
                        "longitude": 75.7873 + random.uniform(-0.5, 0.5),
                        "address": f"{random.randint(1, 100)}, {random.choice(['Jaipur', 'Jodhpur', 'Udaipur'])}",
                        "city": random.choice(["Jaipur", "Jodhpur", "Udaipur"]),
                        "start_time": start_time,
                        "end_time": end_time,
                        "price": random.choice([0, 100, 200, 500, 1000]),
                        "max_attendees": random.randint(10, 100),
                        "created_at": datetime.now(),
                        "updated_at": datetime.now(),
                        "is_active": True,
                        "verified": True
                    }
                )
                
                event_id = result.fetchone()[0]
                event_ids.append(event_id)
            
            session.commit()
            logger.info(f"Successfully seeded {len(event_ids)} events")
            return event_ids
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to seed events: {str(e)}")
            raise
        finally:
            session.close()

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Seed Rajasthan Voice Tour Guide Database')
    parser.add_argument('--database-url', required=True, help='Database URL')
    parser.add_argument('--users', type=int, default=50, help='Number of users to seed (default: 50)')
    parser.add_argument('--pois', type=int, default=100, help='Number of POIs to seed (default: 100)')
    parser.add_argument('--reviews', type=int, default=200, help='Number of reviews to seed (default: 200)')
    parser.add_argument('--gems', type=int, default=50, help='Number of gems to seed (default: 50)')
    parser.add_argument('--events', type=int, default=30, help='Number of events to seed (default: 30)')
    parser.add_argument('--all', action='store_true', help='Seed all data types')
    
    args = parser.parse_args()
    
    try:
        seeder = DatabaseSeeder(args.database_url)
        
        logger.info("Starting database seeding process...")
        
        # Seed users first
        user_ids = seeder.seed_users(args.users if args.all or args.users else 0)
        
        # Seed POIs
        poi_ids = seeder.seed_pois(args.pois if args.all or args.pois else 0)
        
        # Seed reviews (requires users and POIs)
        if (args.all or args.reviews) and user_ids and poi_ids:
            seeder.seed_reviews(user_ids, poi_ids, args.reviews)
        
        # Seed gems (requires users)
        if args.all or args.gems:
            seeder.seed_gems(user_ids, args.gems)
        
        # Seed events
        if args.all or args.events:
            seeder.seed_events(args.events)
        
        logger.info("Database seeding completed successfully!")
        
    except Exception as e:
        logger.error(f"Database seeding failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()