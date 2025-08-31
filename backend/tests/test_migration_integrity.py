import pytest
from sqlalchemy import text
from config.database import get_db_session
from models import Base

def test_all_tables_exist():
    """Verify all expected tables exist in database"""
    expected_tables = {
        'users', 'pois', 'gems', 'itineraries', 'itinerary_items',
        'guides', 'bookings', 'messages', 'sos_alerts', 'posts',
        'comments', 'likes', 'follows', 'badges', 'user_badges',
        'leaderboards', 'events', 'notifications', 'payments', 'reviews'
    }
    
    session = get_db_session()
    result = session.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'"))
    actual_tables = {row[0] for row in result.fetchall()}
    
    missing_tables = expected_tables - actual_tables
    assert not missing_tables, f"Missing tables: {missing_tables}"

def test_alembic_version_table():
    """Verify alembic version tracking is working"""
    session = get_db_session()
    result = session.execute(text("SELECT version_num FROM alembic_version LIMIT 1"))
    version = result.fetchone()
    assert version is not None, "Alembic version table not found"
