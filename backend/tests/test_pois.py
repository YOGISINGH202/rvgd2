import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.main import app
from backend.config.database import Base, get_db

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_pois.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_get_nearby_pois():
    # Test without authentication first
    response = client.get("/api/v1/pois/nearby?lat=26.9124&lng=75.7873&radius=1000")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_submit_poi():
    # Test POI submission (this would typically require authentication)
    poi_data = {
        "name": "Test POI",
        "description": "A test point of interest",
        "latitude": 26.9124,
        "longitude": 75.7873,
        "category": "historical",
        "address": "Test Address, Jaipur"
    }
    
    response = client.post("/api/v1/pois/submit-poi", json=poi_data)
    # This might return 401 if authentication is required
    assert response.status_code in [201, 401, 422]