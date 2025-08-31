#!/bin/bash
# Health check script for Rajasthan Voice Tour Guide

APP_URL=${HEALTH_CHECK_URL:-"http://localhost:8000"}
TIMEOUT=${HEALTH_CHECK_TIMEOUT:-10}

echo "Checking application health at $APP_URL/health"

# Check API health
if curl -f --max-time $TIMEOUT "$APP_URL/health" > /dev/null 2>&1; then
    echo "✓ Application is healthy"
    exit 0
else
    echo "✗ Application health check failed"
    exit 1
fi