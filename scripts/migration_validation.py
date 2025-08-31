#!/usr/bin/env python3
"""
Migration Validation Script - Ensures database schema integrity
"""
import os
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

def validate_migration_integrity():
    """Validate that all models are properly tracked"""
    try:
        from migrations.env import target_metadata
        from models import Base
        
        # Compare metadata
        model_tables = set(Base.metadata.tables.keys())
        migration_tables = set(target_metadata.tables.keys())
        
        missing_in_migration = model_tables - migration_tables
        extra_in_migration = migration_tables - model_tables
        
        if missing_in_migration:
            print(f"❌ Missing tables in migration: {missing_in_migration}")
            return False
            
        if extra_in_migration:
            print(f"⚠️ Extra tables in migration: {extra_in_migration}")
            
        print("✅ All models properly tracked in migration system")
        return True
        
    except Exception as e:
        print(f"❌ Migration validation failed: {e}")
        return False

if __name__ == "__main__":
    if validate_migration_integrity():
        print("✅ Migration system is healthy")
        sys.exit(0)
    else:
        print("❌ Migration system requires attention")
        sys.exit(1)
