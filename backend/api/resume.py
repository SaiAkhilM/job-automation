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
from utils.job_scraper import JobScraper

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resume", tags=["resume"])

# Initialize the resume tailoring agent and job scraper
resume_agent = ResumeTailoringAgent()
job_scraper = JobScraper()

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

# New convenient models
class JobUrlRequest(BaseModel):
    url: str
    personal_info: Optional[PersonalInfo] = None

class JobTextRequest(BaseModel):
    job_text: str
    company: Optional[str] = None
    job_title: Optional[str] = None
    personal_info: Optional[PersonalInfo] = None

class JobDataResponse(BaseModel):
    success: bool
    job_title: str
    company: str
    job_description: str
    formatted_json: Optional[Dict[str, Any]] = None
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

# New convenience endpoints for easy job processing

@router.post("/parse-url", response_model=JobDataResponse, summary="Parse job from URL")
async def parse_job_from_url(request: JobUrlRequest):
    """
    Parse job information from a URL (LinkedIn, Indeed, Glassdoor, etc.).
    Returns structured job data that can be used for tailoring.
    """
    try:
        # Scrape job information from URL
        job_data = job_scraper.scrape_job_from_url(request.url)

        if not job_data.get("success", False):
            return JobDataResponse(
                success=False,
                job_title="Unknown",
                company="Unknown",
                job_description="Failed to scrape URL",
                error=job_data.get("error", "Scraping failed")
            )

        # Format as JSON for easy copy-paste
        formatted_json = {
            "job_details": {
                "job_title": job_data["job_title"],
                "company": job_data["company"],
                "job_description": job_data["job_description"]
            },
            "personal_info": request.personal_info.dict() if request.personal_info else {
                "name": "Your Name",
                "email": "your.email@example.com",
                "phone": "(555) 123-4567",
                "location": "Your City, State",
                "linkedin": "linkedin.com/in/yourprofile"
            }
        }

        return JobDataResponse(
            success=True,
            job_title=job_data["job_title"],
            company=job_data["company"],
            job_description=job_data["job_description"],
            formatted_json=formatted_json
        )

    except Exception as e:
        logger.error(f"Error parsing job URL: {e}")
        return JobDataResponse(
            success=False,
            job_title="Unknown",
            company="Unknown",
            job_description="Error parsing URL",
            error=str(e)
        )

@router.post("/parse-text", response_model=JobDataResponse, summary="Parse job from text description")
async def parse_job_from_text(request: JobTextRequest):
    """
    Parse job information from raw text description.
    Automatically extracts company and job title if not provided.
    """
    try:
        # Parse job description text
        job_data = job_scraper.parse_job_description_text(
            request.job_text,
            request.company or "",
            request.job_title or ""
        )

        # Format as JSON for easy copy-paste
        formatted_json = {
            "job_details": {
                "job_title": job_data["job_title"],
                "company": job_data["company"],
                "job_description": job_data["job_description"]
            },
            "personal_info": request.personal_info.dict() if request.personal_info else {
                "name": "Your Name",
                "email": "your.email@example.com",
                "phone": "(555) 123-4567",
                "location": "Your City, State",
                "linkedin": "linkedin.com/in/yourprofile"
            }
        }

        return JobDataResponse(
            success=True,
            job_title=job_data["job_title"],
            company=job_data["company"],
            job_description=job_data["job_description"],
            formatted_json=formatted_json
        )

    except Exception as e:
        logger.error(f"Error parsing job text: {e}")
        return JobDataResponse(
            success=False,
            job_title="Unknown",
            company="Unknown",
            job_description=request.job_text,
            error=str(e)
        )

@router.post("/quick-tailor-url", response_model=TailorResumeResponse, summary="One-click tailor from URL")
async def quick_tailor_from_url(request: JobUrlRequest):
    """
    One-click resume tailoring from a job URL.
    Scrapes the job and tailors your resume automatically.
    """
    try:
        # Check if master resume exists
        master_resume_path = "uploads/resumes/master_resume.pdf"
        if not os.path.exists(master_resume_path):
            raise HTTPException(
                status_code=400,
                detail="Master resume not found. Please upload your resume first."
            )

        # Scrape job information
        job_data = job_scraper.scrape_job_from_url(request.url)

        if not job_data.get("success", False):
            return TailorResumeResponse(
                success=False,
                error=f"Failed to scrape job URL: {job_data.get('error', 'Unknown error')}"
            )

        # Get personal info or use defaults
        personal_info = request.personal_info.dict() if request.personal_info else {
            "name": "Applicant",
            "email": "applicant@email.com",
            "phone": "(555) 123-4567",
            "location": "City, State"
        }

        # Tailor the resume
        result = await resume_agent.tailor_resume(
            master_resume_path=master_resume_path,
            job_description=job_data["job_description"],
            job_title=job_data["job_title"],
            company=job_data["company"],
            personal_info=personal_info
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
        logger.error(f"Error in quick tailor from URL: {e}")
        return TailorResumeResponse(
            success=False,
            error=str(e)
        )

@router.post("/quick-tailor-text", response_model=TailorResumeResponse, summary="One-click tailor from text")
async def quick_tailor_from_text(request: JobTextRequest):
    """
    One-click resume tailoring from job description text.
    Parses the text and tailors your resume automatically.
    """
    try:
        # Check if master resume exists
        master_resume_path = "uploads/resumes/master_resume.pdf"
        if not os.path.exists(master_resume_path):
            raise HTTPException(
                status_code=400,
                detail="Master resume not found. Please upload your resume first."
            )

        # Parse job description
        job_data = job_scraper.parse_job_description_text(
            request.job_text,
            request.company or "",
            request.job_title or ""
        )

        # Get personal info or use defaults
        personal_info = request.personal_info.dict() if request.personal_info else {
            "name": "Applicant",
            "email": "applicant@email.com",
            "phone": "(555) 123-4567",
            "location": "City, State"
        }

        # Tailor the resume
        result = await resume_agent.tailor_resume(
            master_resume_path=master_resume_path,
            job_description=job_data["job_description"],
            job_title=job_data["job_title"],
            company=job_data["company"],
            personal_info=personal_info
        )

        if result["success"]:
            return TailorResumeResponse(
                success=True,
                pdf_path=result["pdf_path"],
                overall_relevance=result["stats"]
            )
        else:
            return TailorResumeResponse(
                success=False,
                error=result["error"]
            )

    except Exception as e:
        logger.error(f"Error in quick tailor from text: {e}")
        return TailorResumeResponse(
            success=False,
            error=str(e)
        )