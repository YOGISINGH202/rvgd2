from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.v1 import api_router
from .config.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Rajasthan Voice Tour Guide API",
    description="API for Rajasthan Voice Tour Guide mobile and web applications",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all API routers
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Welcome to Rajasthan Voice Tour Guide API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "rajasthan-tour-guide-api"}