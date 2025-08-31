#!/bin/bash
# Database health check script

DB_HOST=${DB_HOST:-"localhost"}
DB_PORT=${DB_PORT:-"5432"}
DB_NAME=${DB_NAME:-"rajasthan_tour"}

echo "Checking database connectivity to $DB_HOST:$DB_PORT"

# Check database connectivity
if pg_isready -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" > /dev/null 2>&1; then
    echo "✓ Database is accessible"
    exit 0
else
    echo "✗ Database connectivity check failed"
    exit 1
fi