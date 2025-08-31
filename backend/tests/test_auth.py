import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.main import app
from backend.config.database import Base, get_db
from backend.models.user import User
import os

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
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

def test_signup():
    response = client.post("/api/v1/auth/signup", json={
        "email": "test@example.com",
        "password": "testpassword123",
        "full_name": "Test User"
    })
    assert response.status_code == 201
    assert "id" in response.json()
    assert response.json()["email"] == "test@example.com"

def test_login():
    # First create a user
    client.post("/api/v1/auth/signup", json={
        "email": "login_test@example.com",
        "password": "loginpassword123",
        "full_name": "Login Test User"
    })
    
    # Then test login
    response = client.post("/api/v1/auth/login", data={
        "username": "login_test@example.com",
        "password": "loginpassword123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "token_type" in response.json()

def test_protected_route():
    # Create user and get token
    signup_response = client.post("/api/v1/auth/signup", json={
        "email": "protected_test@example.com",
        "password": "protectedpassword123",
        "full_name": "Protected Test User"
    })
    
    login_response = client.post("/api/v1/auth/login", data={
        "username": "protected_test@example.com",
        "password": "protectedpassword123"
    })
    
    token = login_response.json()["access_token"]
    
    # Test protected route
    response = client.get("/api/v1/users/profile", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200