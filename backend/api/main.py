"""
Main FastAPI application for job application automation system.
"""

import os
import sys
import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from dotenv import load_dotenv

# Add backend to path for imports
backend_path = str(Path(__file__).parent.parent)
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from api.resume import router as resume_router

# Load environment variables
load_dotenv()

# Configure logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Job Application Automation API",
    description="AI-powered job application automation system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(resume_router)

# Include enhanced router if available
try:
    from api.enhanced_resume import router as enhanced_router
    app.include_router(enhanced_router)
    logger.info("Enhanced AI features loaded successfully")
except ImportError as e:
    logger.warning(f"Enhanced AI features not available: {e}")
except Exception as e:
    logger.error(f"Failed to load enhanced features: {e}")

# Mount static files for frontend and uploads
try:
    app.mount("/static", StaticFiles(directory="../frontend"), name="static")
except RuntimeError:
    pass  # Frontend directory might not exist in dev

try:
    app.mount("/files", StaticFiles(directory="../uploads"), name="files")
except RuntimeError:
    pass  # Uploads directory might not exist initially

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the frontend HTML interface."""
    try:
        with open("../frontend/index.html", "r") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Frontend not found</h1>", status_code=404)

@app.get("/api")
async def api_status():
    """API health check endpoint."""
    return {
        "message": "Job Application Automation API is running",
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Detailed health check."""
    # Check if OpenAI API key is configured
    openai_configured = bool(os.getenv("OPENAI_API_KEY"))

    return {
        "status": "healthy",
        "services": {
            "openai": "configured" if openai_configured else "not_configured",
            "database": "connected",  # TODO: Add actual DB check
            "logging": "active"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)