import subprocess
import sys
import time
import os

def check_postgresql_installed():
    """Check if PostgreSQL is installed and running"""
    try:
        result = subprocess.run(['pg_isready'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def setup_database():
    print("Setting up Rajasthan Voice Tour Guide Database...")
    
    # Check if PostgreSQL is installed
    if not check_postgresql_installed():
        print("PostgreSQL is not installed or not running!")
        print("\nPlease install PostgreSQL first:")
        print("Windows: Download from https://www.postgresql.org/download/windows/")
        print("macOS: brew install postgresql && brew services start postgresql")
        print("Ubuntu: sudo apt install postgresql && sudo systemctl start postgresql")
        return False
    
    print("PostgreSQL is running!")
    
    # Database connection string
    db_url = "postgresql://postgres:postgres@localhost:5432/rajasthan_tour"
    
    # Test connection
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="localhost",
            port="5432",
            database="postgres",  # Connect to default database first
            user="postgres",
            password="postgres"   # Change this to your actual password
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Create database
        try:
            cursor.execute("CREATE DATABASE rajasthan_tour;")
            print("Database 'rajasthan_tour' created successfully!")
        except psycopg2.errors.DuplicateDatabase:
            print("Database 'rajasthan_tour' already exists!")
        
        # Connect to the new database
        conn.close()
        conn = psycopg2.connect(
            host="localhost",
            port="5432",
            database="rajasthan_tour",
            user="postgres",
            password="postgres"   # Change this to your actual password
        )
        cursor = conn.cursor()
        
        # Create a simple test table to verify
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_connection (
                id SERIAL PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        cursor.execute("INSERT INTO test_connection DEFAULT VALUES;")
        conn.commit()
        
        print("Database connection verified!")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"Database connection failed: {e}")
        print("\nPlease make sure:")
        print("1. PostgreSQL is running on port 5432")
        print("2. Your PostgreSQL password is correct")
        print("3. You can connect using: psql -U postgres")
        return False

if __name__ == "__main__":
    if setup_database():
        print("\nDatabase setup completed successfully!")
        print("\nNext steps:")
        print("1. cd backend")
        print("2. alembic upgrade head")
        print("3. python ../scripts/seed_social_data.py")
    else:
        print("\nDatabase setup failed. Please check the errors above.")
        sys.exit(1)