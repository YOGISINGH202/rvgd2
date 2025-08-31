# backend/tests/test_gems.py
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from ..main import app
from ..models.gem import Gem
from ..config.database import get_db
import pytest

client = TestClient(app)

# Override database dependency for testing
@pytest.fixture
def db_session():
    # This would be a mock database session in real tests
    pass

def test_create_gem():
    response = client.post(
        "/gems",
        data={
            "title": "Test Gem",
            "description": "A beautiful hidden spot",
            "user_id": 1
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Gem"
    assert data["votes"] == 0
    assert data["status"] == "pending"

def test_get_gems():
    response = client.get("/gems")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_vote_gem():
    # First create a gem
    create_response = client.post(
        "/gems",
        data={
            "title": "Voting Test Gem",
            "description": "A gem for voting test",
            "user_id": 1
        }
    )
    gem_id = create_response.json()["id"]
    
    # Then vote for it
    vote_response = client.patch(f"/gems/{gem_id}/vote")
    assert vote_response.status_code == 200
    data = vote_response.json()
    assert data["new_votes"] == 1

def test_get_top_gems():
    response = client.get("/gems/top")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Check that gems are ordered by votes (descending)
    votes = [gem["votes"] for gem in data]
    assert votes == sorted(votes, reverse=True)
