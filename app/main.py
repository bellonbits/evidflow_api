from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import create_db_and_tables
from app.routers import auth, beneficiaries, services, analytics, reports, ingestion
from app.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_db_and_tables()
    print("Database tables created")
    yield
    # Shutdown
    print("Application shutting down")

app = FastAPI(
    title="Evid Flow API",
    description="API for Evid Flow - M&E Data Management System",
    version="1.0.0",
    lifespan=lifespan,
    debug=settings.DEBUG
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(beneficiaries.router, prefix="/api", tags=["Beneficiaries"])
app.include_router(services.router, prefix="/api", tags=["Services"])
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])
app.include_router(reports.router, prefix="/api", tags=["Reports"])
app.include_router(ingestion.router, prefix="/api", tags=["Data Ingestion"])

@app.get("/")
async def root():
    return {"message": "Evid Flow API", "version": "1.0.0", "environment": settings.ENVIRONMENT}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "environment": settings.ENVIRONMENT}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )