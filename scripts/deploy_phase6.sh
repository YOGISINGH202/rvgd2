#!/bin/bash

echo "🚀 Deploying Phase 6: Social Feed & Leaderboard..."

# Navigate to backend directory
cd backend

# Run database migrations
echo "📊 Running database migrations..."
alembic upgrade head

# Seed sample data
echo "🌱 Seeding sample social data..."
python ../scripts/seed_social_data.py

# Restart services
echo "🔄 Restarting services..."
cd ../infra
docker-compose down
docker-compose up -d

echo "✅ Phase 6 deployment completed successfully!"
echo "📱 Mobile app available at http://localhost:19000"
echo "🌐 API available at http://localhost:8000"
echo "📊 Test social features at http://localhost:8000/docs"
