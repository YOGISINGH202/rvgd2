# backend/tests/test_social.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..main import app
from ..models.database import Base
from ..config.database import get_db

# Setup test database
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

def test_create_post():
    response = client.post(
        "/social/posts",
        data={"user_id": 1, "content": "Test post"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "Test post"
    assert data["user_id"] == 1

def test_get_posts():
    response = client.get("/social/posts")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_like_post():
    # First create a post
    post_response = client.post(
        "/social/posts",
        data={"user_id": 1, "content": "Test post for liking"}
    )
    post_id = post_response.json()["id"]
    
    # Then like it
    like_response = client.post(f"/social/posts/{post_id}/like", json={"user_id": 2})
    assert like_response.status_code == 200
    
    # Check post likes count increased
    get_response = client.get("/social/posts")
    posts = get_response.json()
    liked_post = next(p for p in posts if p["id"] == post_id)
    assert liked_post["likes_count"] == 1

def test_get_leaderboard():
    response = client.get("/social/leaderboard")
    assert response.status_code == 200
    assert isinstance(response.json(), list)