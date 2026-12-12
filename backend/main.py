"""
SentinelAI - Main FastAPI Application Entrypoint
Autonomous Predictive Cyber Defense and Threat Mitigation Platform Using Machine Learning
"""

import sys
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from backend.app.config import settings
from backend.app.database import init_db, SessionLocal
from backend.services.auth_service import seed_default_admin
from backend.routes.auth_routes import router as auth_router
from backend.routes.prediction_routes import router as prediction_router
from backend.routes.mitigation_routes import router as mitigation_router
from backend.routes.model_routes import router as model_router
from backend.routes.telemetry_routes import router as telemetry_router

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("SentinelAI")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Database schema and default seeds
    logger.info("Initializing SentinelAI Database and Services...")
    init_db()
    db = SessionLocal()
    try:
        seed_default_admin(db)
        logger.info("Default administrator account verified (admin / Admin@1234).")
    finally:
        db.close()
    logger.info("SentinelAI Backend Service ready.")
    yield
    logger.info("Shutting down SentinelAI Backend Service.")

from fastapi.responses import RedirectResponse

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Autonomous Predictive Cyber Defense and Threat Mitigation Platform Using Machine Learning",
    version=settings.VERSION,
    docs_url="/swagger",
    redoc_url=None,
    lifespan=lifespan
)

@app.get("/docs", include_in_schema=False)
def custom_docs_redirect():
    """Redirects default Swagger /docs to the custom SentinelAI interactive Cyber-SOC API Explorer."""
    return RedirectResponse(url="/#apidocs")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(auth_router, prefix=settings.API_PREFIX)
app.include_router(prediction_router, prefix=settings.API_PREFIX)
app.include_router(mitigation_router, prefix=settings.API_PREFIX)
app.include_router(model_router, prefix=settings.API_PREFIX)
app.include_router(telemetry_router, prefix=settings.API_PREFIX)

@app.get(f"{settings.API_PREFIX}/health")
def health_check():
    return {
        "status": "HEALTHY",
        "service": "SentinelAI API Gateway",
        "version": settings.VERSION
    }

# Mount static frontend production build if available
import os
from fastapi.staticfiles import StaticFiles
dist_dir = os.path.join(settings.BASE_DIR, "frontend", "dist")
if os.path.exists(dist_dir):
    app.mount("/", StaticFiles(directory=dist_dir, html=True), name="frontend")
else:
    @app.get("/")
    def root():
        return {
            "project": "SentinelAI",
            "description": "Autonomous Predictive Cyber Defense and Threat Mitigation Platform",
            "status": "OPERATIONAL",
            "version": settings.VERSION,
            "docs_url": "/docs"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
