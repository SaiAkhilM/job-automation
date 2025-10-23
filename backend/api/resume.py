"""
FastAPI routes for resume tailoring functionality.
"""

import os
import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import shutil
from pathlib import Path

import sys
import os
from pathlib import Path

# Add backend to path for imports
backend_path = str(Path(__file__).parent.parent)
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from agents.resume_tailoring import ResumeTailoringAgent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resume", tags=["resume"])

# Initialize the resume tailoring agent
resume_agent = ResumeTailoringAgent()

# Pydantic models for request/response
class JobDetails(BaseModel):
    job_title: str
    company: str
    job_description: str

class PersonalInfo(BaseModel):
    name: str
    email: str
    phone: str
    location: str
    linkedin: Optional[str] = None

class TailorResumeRequest(BaseModel):
    job_details: JobDetails
    personal_info: PersonalInfo

class TailorResumeResponse(BaseModel):
    success: bool
    pdf_path: Optional[str] = None
    overall_relevance: Optional[float] = None
    stats: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

@router.post("/upload", summary="Upload master resume")
async def upload_master_resume(file: UploadFile = File(...)):
    """
    Upload and store the master resume PDF.
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")

        # Create upload directory
        upload_dir = Path("uploads/resumes")
        upload_dir.mkdir(parents=True, exist_ok=True)

        # Save file
        file_path = upload_dir / "master_resume.pdf"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"Master resume uploaded: {file_path}")

        return {
            "success": True,
            "message": "Master resume uploaded successfully",
            "file_path": str(file_path),
            "filename": file.filename
        }

    except Exception as e:
        logger.error(f"Error uploading resume: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tailor", response_model=TailorResumeResponse, summary="Tailor resume for job")
async def tailor_resume(request: TailorResumeRequest):
    """
    Tailor the master resume for a specific job posting.
    """
    try:
        # Check if master resume exists
        master_resume_path = "uploads/resumes/master_resume.pdf"
        if not os.path.exists(master_resume_path):
            raise HTTPException(
                status_code=400,
                detail="Master resume not found. Please upload your resume first."
            )

        # Tailor the resume
        result = await resume_agent.tailor_resume(
            master_resume_path=master_resume_path,
            job_description=request.job_details.job_description,
            job_title=request.job_details.job_title,
            company=request.job_details.company,
            personal_info=request.personal_info.dict()
        )

        if result["success"]:
            return TailorResumeResponse(
                success=True,
                pdf_path=result["pdf_path"],
                overall_relevance=result["overall_relevance"],
                stats=result["stats"]
            )
        else:
            return TailorResumeResponse(
                success=False,
                error=result["error"]
            )

    except Exception as e:
        logger.error(f"Error tailoring resume: {e}")
        return TailorResumeResponse(
            success=False,
            error=str(e)
        )

@router.post("/test", summary="Test resume tailoring with sample data")
async def test_resume_tailoring():
    """
    Test the resume tailoring functionality with sample data.
    Useful for development and testing.
    """
    try:
        result = await resume_agent.test_with_sample_data()

        return {
            "success": result["success"],
            "message": "Resume tailoring test completed",
            "pdf_path": result.get("pdf_path"),
            "error": result.get("error")
        }

    except Exception as e:
        logger.error(f"Error in resume tailoring test: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health", summary="Health check for resume service")
async def resume_service_health():
    """
    Check the health of the resume tailoring service.
    """
    try:
        # Basic health checks
        health_status = {
            "service": "resume_tailoring",
            "status": "healthy",
            "checks": {
                "llm_service": False,
                "pdf_generator": False,
                "output_directory": False
            }
        }

        # Check LLM service
        try:
            from ..utils.llm_service import LLMService
            llm = LLMService()
            health_status["checks"]["llm_service"] = True
        except Exception as e:
            health_status["checks"]["llm_service"] = f"Error: {e}"

        # Check PDF generator
        try:
            from ..utils.pdf_generator import PDFGenerator
            pdf_gen = PDFGenerator()
            health_status["checks"]["pdf_generator"] = True
        except Exception as e:
            health_status["checks"]["pdf_generator"] = f"Error: {e}"

        # Check output directory
        output_dir = Path("output/resumes")
        health_status["checks"]["output_directory"] = output_dir.exists()

        # Overall status
        all_healthy = all(
            check is True for check in health_status["checks"].values()
        )
        health_status["status"] = "healthy" if all_healthy else "degraded"

        return health_status

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "service": "resume_tailoring",
            "status": "unhealthy",
            "error": str(e)
        }