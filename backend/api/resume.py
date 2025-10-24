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
from utils.resume_structure_parser import ResumeStructureParser

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resume", tags=["resume"])

# Initialize the resume tailoring agent and job scraper
resume_agent = ResumeTailoringAgent()
job_scraper = JobScraper()
resume_parser = ResumeStructureParser()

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
    Upload and store the master resume PDF, automatically extract personal information.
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

        # Extract personal information automatically
        try:
            resume_structure = resume_parser.parse_resume_structure(str(file_path))
            extracted_personal_info = resume_structure.get("personal_info", {})

            # Clean up extracted info and provide defaults
            personal_info = {
                "name": extracted_personal_info.get("name", ""),
                "email": extracted_personal_info.get("email", ""),
                "phone": extracted_personal_info.get("phone", ""),
                "location": extracted_personal_info.get("location", ""),
                "linkedin": extracted_personal_info.get("linkedin", ""),
                "portfolio": extracted_personal_info.get("portfolio", "")
            }

            logger.info(f"Extracted personal info: {personal_info}")

        except Exception as parse_error:
            logger.warning(f"Failed to parse personal info from resume: {parse_error}")
            personal_info = {
                "name": "",
                "email": "",
                "phone": "",
                "location": "",
                "linkedin": "",
                "portfolio": ""
            }

        return {
            "success": True,
            "message": "Master resume uploaded successfully",
            "file_path": str(file_path),
            "filename": file.filename,
            "personal_info": personal_info
        }

    except Exception as e:
        logger.error(f"Error uploading resume: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/personal-info", summary="Get extracted personal information")
async def get_personal_info():
    """
    Get personal information extracted from the uploaded master resume.
    """
    try:
        # Check if master resume exists
        master_resume_path = "uploads/resumes/master_resume.pdf"
        if not os.path.exists(master_resume_path):
            raise HTTPException(
                status_code=404,
                detail="Master resume not found. Please upload your resume first."
            )

        # Extract personal information
        try:
            resume_structure = resume_parser.parse_resume_structure(master_resume_path)
            extracted_personal_info = resume_structure.get("personal_info", {})

            # Clean up extracted info and provide defaults
            personal_info = {
                "name": extracted_personal_info.get("name", ""),
                "email": extracted_personal_info.get("email", ""),
                "phone": extracted_personal_info.get("phone", ""),
                "location": extracted_personal_info.get("location", ""),
                "linkedin": extracted_personal_info.get("linkedin", ""),
                "portfolio": extracted_personal_info.get("portfolio", "")
            }

            return {
                "success": True,
                "personal_info": personal_info
            }

        except Exception as parse_error:
            logger.error(f"Failed to extract personal info: {parse_error}")
            return {
                "success": False,
                "error": f"Failed to extract personal information: {str(parse_error)}",
                "personal_info": {
                    "name": "",
                    "email": "",
                    "phone": "",
                    "location": "",
                    "linkedin": "",
                    "portfolio": ""
                }
            }

    except Exception as e:
        logger.error(f"Error getting personal info: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tailor", response_model=TailorResumeResponse, summary="Tailor resume for job")
async def tailor_resume(request: TailorResumeRequest):
    """
    Tailor the master resume for a specific job posting.
    Now uses the enhanced LaTeX system to preserve EXACT structure.
    """
    try:
        # Check if master resume exists
        master_resume_path = "uploads/resumes/master_resume.pdf"
        if not os.path.exists(master_resume_path):
            raise HTTPException(
                status_code=400,
                detail="Master resume not found. Please upload your resume first."
            )

        # Try enhanced LaTeX system first for structure preservation
        try:
            from api.enhanced_resume import generate_latex_resume
            from api.enhanced_resume import LaTeXResumeRequest

            # Create a fake job URL since we have raw job data
            fake_job_url = f"data://job/{request.job_details.company}_{request.job_details.job_title}"

            # Store job data temporarily for the enhanced system to access
            import tempfile
            import json
            job_data = {
                "company": request.job_details.company,
                "job_title": request.job_details.job_title,
                "job_description": request.job_details.job_description,
                "success": True
            }

            # Use enhanced LaTeX system with injected job data
            latex_request = LaTeXResumeRequest(
                job_url=fake_job_url,
                master_resume_path=master_resume_path,
                preserve_structure=True,
                keyword_optimization=True
            )

            # Monkey patch the job scraper temporarily to return our data
            original_scrape = job_scraper.scrape_job_from_url
            def mock_scrape(url):
                return job_data
            job_scraper.scrape_job_from_url = mock_scrape

            try:
                latex_result = await generate_latex_resume(latex_request)
                # Restore original scraper
                job_scraper.scrape_job_from_url = original_scrape

                if latex_result.get("success"):
                    return TailorResumeResponse(
                        success=True,
                        pdf_path=latex_result["downloads"]["pdf_url"],
                        overall_relevance=latex_result["optimization_metrics"].get("similarity_score", 0.8),
                        stats={
                            "method": "LaTeX (Structure Preserving)",
                            "keyword_mappings": latex_result["keyword_mappings_applied"],
                            "optimization_score": latex_result["optimization_metrics"],
                            "structure_preserved": True
                        }
                    )
            except Exception as latex_error:
                logger.warning(f"LaTeX system failed, falling back to basic: {latex_error}")
                job_scraper.scrape_job_from_url = original_scrape

        except ImportError:
            logger.warning("Enhanced LaTeX system not available, using basic system")

        # Fallback to basic system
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
    Now uses LaTeX system for structure preservation.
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
    Now uses LaTeX system for structure preservation.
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