#!/bin/bash

# Database Backup Script for Rajasthan Voice Tour Guide
# This script creates backups of the PostgreSQL database

set -e  # Exit on any error

# Configuration
BACKUP_DIR="/backups/rajasthan_tour"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="rajasthan_tour_backup_$DATE.sql"
COMPRESSED_FILE="$BACKUP_FILE.gz"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Create backup directory if it doesn't exist
create_backup_dir() {
    if [ ! -d "$BACKUP_DIR" ]; then
        print_status "Creating backup directory: $BACKUP_DIR"
        mkdir -p "$BACKUP_DIR"
    fi
}

# Validate database connection
validate_connection() {
    print_status "Validating database connection..."
    
    # Check if required environment variables are set
    if [ -z "$DB_HOST" ] || [ -z "$DB_PORT" ] || [ -z "$DB_NAME" ] || [ -z "$DB_USER" ]; then
        print_error "Database environment variables not set"
        print_error "Required: DB_HOST, DB_PORT, DB_NAME, DB_USER"
        exit 1
    fi
    
    # Test connection
    if ! pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" &> /dev/null; then
        print_error "Cannot connect to database"
        exit 1
    fi
    
    print_status "Database connection validated"
}

# Create database backup
create_backup() {
    print_status "Creating database backup..."
    
    # Create backup using pg_dump
    pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
        --verbose --clean --no-owner --no-privileges \
        --file="$BACKUP_DIR/$BACKUP_FILE"
    
    if [ $? -eq 0 ]; then
        print_status "Database backup created: $BACKUP_DIR/$BACKUP_FILE"
    else
        print_error "Failed to create database backup"
        exit 1
    fi
}

# Compress backup file
compress_backup() {
    print_status "Compressing backup file..."
    
    gzip "$BACKUP_DIR/$BACKUP_FILE"
    
    if [ $? -eq 0 ]; then
        print_status "Backup compressed: $BACKUP_DIR/$COMPRESSED_FILE"
    else
        print_error "Failed to compress backup"
        exit 1
    fi
}

# Remove old backups (keep last 7 days)
cleanup_old_backups() {
    print_status "Cleaning up old backups..."
    
    # Remove backups older than 7 days
    find "$BACKUP_DIR" -name "rajasthan_tour_backup_*.sql.gz" -mtime +7 -delete
    
    print_status "Old backups cleaned up"
}

# Verify backup integrity
verify_backup() {
    print_status "Verifying backup integrity..."
    
    # Try to restore to a temporary database to verify
    # This is a simplified check - in production you might want more thorough verification
    
    if [ -f "$BACKUP_DIR/$COMPRESSED_FILE" ]; then
        print_status "Backup file exists and is accessible"
    else
        print_error "Backup file verification failed"
        exit 1
    fi
}

# Upload to cloud storage (optional)
upload_to_cloud() {
    if [ "$UPLOAD_TO_CLOUD" = "true" ]; then
        print_status "Uploading backup to cloud storage..."
        
        # Example for AWS S3 (requires awscli)
        if command -v aws &> /dev/null; then
            aws s3 cp "$BACKUP_DIR/$COMPRESSED_FILE" "s3://$S3_BUCKET/backups/$COMPRESSED_FILE"
            print_status "Backup uploaded to S3"
        else
            print_warning "AWS CLI not found, skipping cloud upload"
        fi
    fi
}

# Main function
main() {
    print_status "Starting database backup process..."
    
    # Create backup directory
    create_backup_dir
    
    # Validate connection
    validate_connection
    
    # Create backup
    create_backup
    
    # Compress backup
    compress_backup
    
    # Cleanup old backups
    cleanup_old_backups
    
    # Verify backup
    verify_backup
    
    # Upload to cloud (if configured)
    upload_to_cloud
    
    print_status "Database backup completed successfully!"
    print_status "Backup file: $BACKUP_DIR/$COMPRESSED_FILE"
    print_status "Backup timestamp: $DATE"
}

# Run main function
main "$@"