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

# Mount static files for frontend and uploads using absolute paths
frontend_dir = os.path.abspath("../frontend")
uploads_dir = os.path.abspath("../uploads")
output_dir = os.path.abspath("output")

try:
    if os.path.exists(frontend_dir):
        app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
        logger.info(f"Mounted frontend directory: {frontend_dir}")
    else:
        logger.warning(f"Frontend directory not found: {frontend_dir}")
except RuntimeError as e:
    logger.warning(f"Failed to mount frontend directory: {e}")

try:
    if os.path.exists(uploads_dir):
        app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
        logger.info(f"Mounted uploads directory: {uploads_dir}")
    else:
        os.makedirs(uploads_dir, exist_ok=True)
        app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
        logger.info(f"Created and mounted uploads directory: {uploads_dir}")
except RuntimeError as e:
    logger.warning(f"Failed to mount uploads directory: {e}")

try:
    if os.path.exists(output_dir):
        app.mount("/files", StaticFiles(directory=output_dir), name="files")
        logger.info(f"Mounted output directory: {output_dir}")
    else:
        os.makedirs(output_dir, exist_ok=True)
        app.mount("/files", StaticFiles(directory=output_dir), name="files")
        logger.info(f"Created and mounted output directory: {output_dir}")
except RuntimeError as e:
    logger.warning(f"Failed to mount output directory: {e}")

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the frontend HTML interface."""
    try:
        with open("../frontend/index.html", "r") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Frontend not found</h1>", status_code=404)

@app.get("/editor.html", response_class=HTMLResponse)
async def editor():
    """Serve the editor HTML interface."""
    try:
        with open("../frontend/editor.html", "r") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Editor not found</h1>", status_code=404)

@app.get("/visual-editor.html", response_class=HTMLResponse)
async def visual_editor():
    """Serve the visual editor HTML interface."""
    try:
        with open("../frontend/visual-editor.html", "r") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Visual Editor not found</h1>", status_code=404)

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