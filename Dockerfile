# Multi-stage build for optimal image size
FROM python:3.11-slim as python-base

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Backend stage
FROM python-base AS backend-builder

WORKDIR /app

# Copy requirements first for better caching
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./backend/
COPY .env.example .env

# Frontend Web stage
FROM node:18-alpine as web-builder

WORKDIR /app

# Copy web package files
COPY frontend/web/package*.json ./
RUN npm install --only=production && npm cache clean --force

# Copy web source
COPY frontend/web/ .
RUN npm run build

# Production stage
FROM python-base AS production

# Create non-root user
RUN addgroup --system fastapi && adduser --system --ingroup fastapi fastapi

WORKDIR /app

# Copy installed packages from backend builder
COPY --from=backend-builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=backend-builder /app/backend ./backend
COPY --from=backend-builder /app/.env .env

# Copy built web assets
COPY --from=web-builder /app/build ./frontend/web/dist

# Change ownership and set user
RUN chown -R fastapi:fastapi /app /usr/local/lib/python3.11/site-packages
USER fastapi

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run the application
CMD ["python", "-m", "backend.main"]