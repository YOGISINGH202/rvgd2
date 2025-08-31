#!/bin/bash
# scripts/deploy_social.sh

echo "Deploying Social Features..."

# Run database migrations
cd backend
alembic upgrade head

# Initialize badges
python -c "
import sys
sys.path.append('.')
from config.database import SessionLocal
from services.social_service import get_social_service
db = SessionLocal()
service = get_social_service(db)
service.initialize_badges()
db.close()
"

# Seed sample data
python scripts/seed_social_data.py

echo "Social features deployed successfully!"