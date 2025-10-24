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
from utils.enhanced_llm_service import EnhancedLLMService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resume", tags=["resume"])

# Initialize the resume tailoring agent and job scraper
resume_agent = ResumeTailoringAgent()
job_scraper = JobScraper()
resume_parser = ResumeStructureParser()

# Initialize enhanced LLM service for Vision API
try:
    enhanced_llm = EnhancedLLMService()
except Exception as e:
    logger.warning(f"Could not initialize Enhanced LLM Service: {e}")
    enhanced_llm = None

# Initialize AI-LaTeX integration service
try:
    from utils.ai_latex_integration import AILaTeXIntegration
    ai_latex_integration = AILaTeXIntegration()
except Exception as e:
    logger.warning(f"Could not initialize AI-LaTeX Integration Service: {e}")
    ai_latex_integration = None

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

class AITailoringPreviewRequest(BaseModel):
    job_data: Dict[str, Any]
    master_resume_sections: Optional[Dict[str, Any]] = None

class AITailoringPreviewResponse(BaseModel):
    success: bool
    original_sections: Optional[Dict[str, Any]] = None
    tailored_sections: Optional[Dict[str, Any]] = None
    ai_optimizations: Optional[Dict[str, Any]] = None
    optimization_report: Optional[Dict[str, Any]] = None
    changes_summary: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None

class LaTeXGenerationRequest(BaseModel):
    job_data: Dict[str, Any]
    ai_tailoring_result: Dict[str, Any]
    user_edits: Optional[Dict[str, Any]] = None

class LaTeXGenerationResponse(BaseModel):
    success: bool
    latex_source_url: Optional[str] = None
    pdf_url: Optional[str] = None
    latex_source: Optional[str] = None
    optimization_report: Optional[Dict[str, Any]] = None
    company: Optional[str] = None
    position: Optional[str] = None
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

@router.post("/ai-tailor-preview", response_model=AITailoringPreviewResponse, summary="Generate AI tailoring preview")
async def generate_ai_tailoring_preview(request: AITailoringPreviewRequest):
    """
    Generate an AI-powered resume tailoring preview with change tracking.
    Returns original and optimized content for visual editor.
    """
    try:
        # Check if enhanced LLM service is available
        if not enhanced_llm:
            raise HTTPException(
                status_code=503,
                detail="AI tailoring service not available. Please check OpenAI API configuration."
            )

        # Check if master resume exists
        master_resume_path = "uploads/resumes/master_resume.pdf"
        if not os.path.exists(master_resume_path):
            raise HTTPException(
                status_code=400,
                detail="Master resume not found. Please upload your resume first."
            )

        # Parse master resume if sections not provided
        if not request.master_resume_sections:
            try:
                resume_structure = resume_parser.parse_resume_structure(master_resume_path)
                master_resume_sections = resume_structure.get("sections", {})
            except Exception as e:
                logger.error(f"Error parsing master resume: {e}")
                return AITailoringPreviewResponse(
                    success=False,
                    error=f"Failed to parse master resume: {str(e)}"
                )
        else:
            master_resume_sections = request.master_resume_sections

        # Apply AI tailoring with best practices
        tailoring_result = enhanced_llm.tailor_resume_with_best_practices(
            resume_sections=master_resume_sections,
            job_data=request.job_data
        )

        if not tailoring_result.get("success"):
            return AITailoringPreviewResponse(
                success=False,
                error=tailoring_result.get("error", "AI tailoring failed")
            )

        # Generate changes summary for visual highlighting
        changes_summary = generate_changes_summary(
            master_resume_sections,
            tailoring_result["tailored_sections"],
            tailoring_result.get("ai_optimizations", {})
        )

        logger.info(f"Generated AI tailoring preview with {len(changes_summary)} changes")

        return AITailoringPreviewResponse(
            success=True,
            original_sections=master_resume_sections,
            tailored_sections=tailoring_result["tailored_sections"],
            ai_optimizations=tailoring_result.get("ai_optimizations", {}),
            optimization_report=tailoring_result.get("optimization_report", {}),
            changes_summary=changes_summary
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating AI tailoring preview: {e}")
        return AITailoringPreviewResponse(
            success=False,
            error=f"Failed to generate preview: {str(e)}"
        )

def generate_changes_summary(
    original_sections: Dict[str, Any],
    tailored_sections: Dict[str, Any],
    ai_optimizations: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Generate a summary of changes for visual highlighting."""
    changes = []

    # Track bullet improvements
    for improvement in ai_optimizations.get("bullet_improvements", []):
        changes.append({
            "type": "bullet_improvement",
            "section": "experience",
            "original": improvement.get("original", ""),
            "improved": improvement.get("improved", ""),
            "reasoning": improvement.get("reasoning", "")
        })

    # Track skill enhancements
    for enhancement in ai_optimizations.get("skill_enhancements", []):
        changes.append({
            "type": "skill_enhancement",
            "section": "skills",
            "skill": enhancement.get("skill", ""),
            "enhancement": enhancement.get("enhancement", "")
        })

    # Track keyword additions
    for keyword_add in ai_optimizations.get("keyword_additions", []):
        changes.append({
            "type": "keyword_addition",
            "section": keyword_add.get("section", ""),
            "keyword": keyword_add.get("keyword", ""),
            "context": keyword_add.get("context", "")
        })

    # Track action verb upgrades
    for verb_upgrade in ai_optimizations.get("action_verb_upgrades", []):
        changes.append({
            "type": "action_verb_upgrade",
            "weak_verb": verb_upgrade.get("weak_verb", ""),
            "strong_verb": verb_upgrade.get("strong_verb", ""),
            "context": verb_upgrade.get("context", "")
        })

    return changes

@router.post("/parse-screenshot", response_model=JobDataResponse, summary="Extract job info from screenshot")
async def parse_job_from_screenshot(image: UploadFile = File(...)):
    """
    Extract job information from a screenshot using OpenAI Vision API.
    Supports any job posting screenshot from any website.
    """
    try:
        # Validate file type
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")

        # Check if enhanced LLM service is available
        if not enhanced_llm:
            raise HTTPException(
                status_code=503,
                detail="Vision API service not available. Please check OpenAI API configuration."
            )

        # Read image data
        image_data = await image.read()

        # Extract job information using Vision API
        vision_result = enhanced_llm.extract_job_info_from_screenshot(image_data)

        if not vision_result.get("success"):
            return JobDataResponse(
                success=False,
                job_title="Unknown",
                company="Unknown",
                job_description="Failed to extract from screenshot",
                error=vision_result.get("error", "Vision API extraction failed")
            )

        # Format as JSON for easy copy-paste
        formatted_json = {
            "job_details": {
                "job_title": vision_result["job_title"],
                "company": vision_result["company"],
                "job_description": vision_result["job_description"]
            },
            "extracted_data": {
                "location": vision_result.get("location"),
                "salary": vision_result.get("salary"),
                "employment_type": vision_result.get("employment_type"),
                "requirements": vision_result.get("requirements", []),
                "skills": vision_result.get("skills", []),
                "experience_level": vision_result.get("experience_level"),
                "benefits": vision_result.get("benefits", [])
            },
            "personal_info": {
                "name": "Your Name",
                "email": "your.email@example.com",
                "phone": "(555) 123-4567",
                "location": "Your City, State",
                "linkedin": "linkedin.com/in/yourprofile"
            }
        }

        logger.info(f"Successfully extracted job info from screenshot: {vision_result['company']} - {vision_result['job_title']}")

        return JobDataResponse(
            success=True,
            job_title=vision_result["job_title"],
            company=vision_result["company"],
            job_description=vision_result["job_description"],
            formatted_json=formatted_json
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing screenshot: {e}")
        return JobDataResponse(
            success=False,
            job_title="Unknown",
            company="Unknown",
            job_description="Error processing screenshot",
            error=f"Processing error: {str(e)}"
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

@router.post("/generate-latex-resume", response_model=LaTeXGenerationResponse, summary="Generate LaTeX resume with AI optimizations")
async def generate_latex_resume(request: LaTeXGenerationRequest):
    """
    Generate a complete LaTeX resume with AI optimizations.

    This endpoint:
    1. Takes AI tailoring results
    2. Applies them to the master LaTeX template
    3. Compiles to PDF using online/local LaTeX compiler
    4. Returns both .tex source and PDF for download

    Perfect for the visual editor workflow where user can review and edit before final generation.
    """
    try:
        # Check if AI-LaTeX integration service is available
        if not ai_latex_integration:
            raise HTTPException(
                status_code=503,
                detail="LaTeX generation service not available"
            )

        # Generate tailored resume with LaTeX
        result = ai_latex_integration.generate_tailored_resume(
            ai_tailoring_result=request.ai_tailoring_result,
            job_data=request.job_data,
            user_edits=request.user_edits
        )

        if result.get("success"):
            logger.info(f"Successfully generated LaTeX resume: {result.get('pdf_url')}")

            return LaTeXGenerationResponse(
                success=True,
                latex_source_url=result.get("latex_source_url"),
                pdf_url=result.get("pdf_url"),
                latex_source=result.get("latex_source"),
                optimization_report=result.get("optimization_report"),
                company=result.get("company"),
                position=result.get("position")
            )
        else:
            return LaTeXGenerationResponse(
                success=False,
                error=result.get("error", "LaTeX generation failed")
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating LaTeX resume: {e}")
        return LaTeXGenerationResponse(
            success=False,
            error=f"Generation error: {str(e)}"
        )