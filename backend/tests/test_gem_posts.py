# backend/tests/test_gem_posts.py
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from ..main import app
from ..models.gem_post import GemPost
import pytest

client = TestClient(app)

def test_create_gem_post():
    # First create a gem
    gem_response = client.post(
        "/gems",
        data={
            "title": "Test Gem for Post",
            "description": "A gem for testing posts",
            "user_id": 1,
            "latitude": "26.9124",
            "longitude": "75.7873"
        }
    )
    gem_id = gem_response.json()["id"]
    
    # Then create a post for that gem
    response = client.post(
        "/gem-posts",
        data={
            "gem_id": gem_id,
            "user_id": 1,
            "caption": "This is a test post"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["caption"] == "This is a test post"
    assert data["votes"] == 0

def test_get_posts_for_gem():
    # Create a gem
    gem_response = client.post(
        "/gems",
        data={
            "title": "Another Test Gem",
            "description": "Another gem for testing",
            "user_id": 1,
            "latitude": "26.9124",
            "longitude": "75.7873"
        }
    )
    gem_id = gem_response.json()["id"]
    
    # Create multiple posts
    for i in range(3):
        client.post(
            "/gem-posts",
            data={
                "gem_id": gem_id,
                "user_id": 1,
                "caption": f"Test post {i+1}"
            }
        )
    
    # Get posts for the gem
    response = client.get(f"/gem-posts/gem/{gem_id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3

def test_vote_gem_post():
    # Create a gem and post
    gem_response = client.post(
        "/gems",
        data={
            "title": "Voting Test Gem",
            "description": "Gem for voting test",
            "user_id": 1,
            "latitude": "26.9124",
            "longitude": "75.7873"
        }
    )
    gem_id = gem_response.json()["id"]
    
    post_response = client.post(
        "/gem-posts",
        data={
            "gem_id": gem_id,
            "user_id": 1,
            "caption": "Post for voting test"
        }
    )
    post_id = post_response.json()["id"]
    
    # Vote for the post
    vote_response = client.patch(f"/gem-posts/{post_id}/vote")
    assert vote_response.status_code == 200
    data = vote_response.json()
    assert data["votes"] == 1
