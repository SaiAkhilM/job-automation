"""
Enhanced Resume API with advanced AI capabilities
Integrates OpenAI Assistants, ScrapingBee AI, and Nia research
"""

import sys
import os
from pathlib import Path

# Add backend directory to path for imports
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

import logging
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import json

from utils.enhanced_llm_service import EnhancedLLMService
from utils.company_research_service import CompanyResearchService
from utils.job_scraper import JobScraper
from utils.pdf_generator import PDFGenerator

logger = logging.getLogger(__name__)

# Initialize services
try:
    enhanced_llm = EnhancedLLMService()
    company_research = CompanyResearchService()
    job_scraper = JobScraper()
    pdf_generator = PDFGenerator()
except Exception as e:
    logger.error(f"Failed to initialize enhanced services: {e}")
    enhanced_llm = None
    company_research = None
    job_scraper = None
    pdf_generator = None

router = APIRouter(prefix="/enhanced", tags=["Enhanced Resume API"])

class EnhancedJobAnalysisRequest(BaseModel):
    """Request model for enhanced job analysis."""
    url: str
    research_company: bool = True
    analyze_with_assistant: bool = True

class SmartResumeRequest(BaseModel):
    """Request model for smart resume generation."""
    job_url: str
    personal_info: Dict[str, str]
    target_salary: Optional[str] = None
    research_depth: str = "standard"  # basic, standard, comprehensive

class JobMatchingRequest(BaseModel):
    """Request model for job matching analysis."""
    resume_content: str
    job_descriptions: List[str]
    company_names: List[str]

@router.post("/analyze-job-smart")
async def analyze_job_smart(request: EnhancedJobAnalysisRequest):
    """
    Enhanced job analysis with AI extraction, assistant analysis, and company research.
    """
    try:
        if not all([enhanced_llm, company_research, job_scraper]):
            raise HTTPException(status_code=503, detail="Enhanced services not available")

        results = {
            "url": request.url,
            "scraping_results": {},
            "assistant_analysis": {},
            "company_research": {},
            "recommendations": {}
        }

        # Step 1: Enhanced job scraping with AI extraction
        logger.info(f"Scraping job from URL with AI extraction: {request.url}")
        scraping_results = job_scraper.scrape_job_from_url(request.url)
        results["scraping_results"] = scraping_results

        if not scraping_results.get("success"):
            return {
                "success": False,
                "error": "Failed to scrape job posting",
                "details": scraping_results
            }

        # Step 2: Assistant-powered job analysis
        if request.analyze_with_assistant:
            logger.info("Analyzing job with OpenAI Assistant")
            assistant_analysis = enhanced_llm.analyze_job_with_assistant(scraping_results)
            results["assistant_analysis"] = assistant_analysis

        # Step 3: Company research using Nia
        if request.research_company:
            company_name = scraping_results.get("company", "Unknown")
            job_title = scraping_results.get("job_title", "Unknown")

            if company_name != "Unknown":
                logger.info(f"Researching company: {company_name}")
                research_results = company_research.research_company(company_name, job_title)
                results["company_research"] = research_results

        # Step 4: Generate AI-powered recommendations
        recommendations = _generate_smart_recommendations(results)
        results["recommendations"] = recommendations

        return {
            "success": True,
            "data": results,
            "extraction_method": scraping_results.get("extraction_method", "unknown")
        }

    except Exception as e:
        logger.error(f"Enhanced job analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/generate-smart-resume")
async def generate_smart_resume(request: SmartResumeRequest):
    """
    Generate an AI-optimized resume with company research and semantic matching.
    """
    try:
        if not all([enhanced_llm, company_research, job_scraper, pdf_generator]):
            raise HTTPException(status_code=503, detail="Enhanced services not available")

        # Step 1: Analyze the job posting
        job_analysis_request = EnhancedJobAnalysisRequest(
            url=request.job_url,
            research_company=(request.research_depth in ["standard", "comprehensive"]),
            analyze_with_assistant=True
        )

        job_analysis = await analyze_job_smart(job_analysis_request)

        if not job_analysis.get("success"):
            raise HTTPException(status_code=400, detail="Failed to analyze job posting")

        job_data = job_analysis["data"]["scraping_results"]

        # Step 2: Load master resume (placeholder - would load from uploaded file)
        master_resume_content = _load_master_resume()

        # Step 3: Calculate semantic similarity
        job_description = job_data.get("job_description", "")
        base_similarity = enhanced_llm.calculate_semantic_similarity(
            master_resume_content,
            job_description
        )

        # Step 4: Optimize resume using AI assistant
        optimization_results = enhanced_llm.optimize_resume_for_job(
            master_resume_content,
            job_data
        )

        # Step 5: Generate enhanced resume content
        enhanced_resume_data = _create_enhanced_resume_data(
            request.personal_info,
            job_data,
            optimization_results,
            job_analysis["data"].get("company_research", {}),
            request.target_salary
        )

        # Step 6: Generate PDF
        pdf_path = pdf_generator.generate_resume_pdf(enhanced_resume_data)

        # Step 7: Calculate improvement metrics
        optimized_resume_text = _resume_data_to_text(enhanced_resume_data)
        optimized_similarity = enhanced_llm.calculate_semantic_similarity(
            optimized_resume_text,
            job_description
        )

        return {
            "success": True,
            "pdf_path": pdf_path,
            "metrics": {
                "base_similarity": base_similarity,
                "optimized_similarity": optimized_similarity,
                "improvement": optimized_similarity - base_similarity
            },
            "optimization_insights": optimization_results.get("optimization_suggestions", ""),
            "company_insights": job_analysis["data"].get("company_research", {}),
            "extraction_method": job_analysis.get("extraction_method", "unknown")
        }

    except Exception as e:
        logger.error(f"Smart resume generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Resume generation failed: {str(e)}")

@router.post("/match-jobs")
async def match_jobs_semantically(request: JobMatchingRequest):
    """
    Find the best job matches using semantic similarity and AI analysis.
    """
    try:
        if not enhanced_llm:
            raise HTTPException(status_code=503, detail="Enhanced LLM service not available")

        matches = []

        for i, (job_desc, company) in enumerate(zip(request.job_descriptions, request.company_names)):
            # Calculate semantic similarity
            similarity = enhanced_llm.calculate_semantic_similarity(
                request.resume_content,
                job_desc
            )

            # Create job data for analysis
            job_data = {
                "job_description": job_desc,
                "company": company,
                "job_title": "Position"  # Could be extracted from description
            }

            # Get AI analysis
            analysis = enhanced_llm.analyze_job_with_assistant(job_data)

            matches.append({
                "index": i,
                "company": company,
                "similarity_score": similarity,
                "match_percentage": round(similarity * 100, 1),
                "ai_analysis": analysis.get("analysis", ""),
                "recommendation": _get_match_recommendation(similarity)
            })

        # Sort by similarity score
        matches.sort(key=lambda x: x["similarity_score"], reverse=True)

        return {
            "success": True,
            "total_jobs": len(matches),
            "best_match": matches[0] if matches else None,
            "all_matches": matches,
            "summary": {
                "excellent_matches": len([m for m in matches if m["similarity_score"] > 0.8]),
                "good_matches": len([m for m in matches if 0.6 < m["similarity_score"] <= 0.8]),
                "moderate_matches": len([m for m in matches if 0.4 < m["similarity_score"] <= 0.6]),
                "poor_matches": len([m for m in matches if m["similarity_score"] <= 0.4])
            }
        }

    except Exception as e:
        logger.error(f"Job matching failed: {e}")
        raise HTTPException(status_code=500, detail=f"Job matching failed: {str(e)}")

@router.get("/research-company/{company_name}")
async def research_company_endpoint(company_name: str, job_title: Optional[str] = None):
    """
    Get comprehensive company research using Nia capabilities.
    """
    try:
        if not company_research:
            raise HTTPException(status_code=503, detail="Company research service not available")

        research_results = company_research.research_company(company_name, job_title)

        return {
            "success": True,
            "company": company_name,
            "job_title": job_title,
            "research": research_results
        }

    except Exception as e:
        logger.error(f"Company research failed: {e}")
        raise HTTPException(status_code=500, detail=f"Research failed: {str(e)}")

# Helper functions

def _generate_smart_recommendations(analysis_results: Dict[str, Any]) -> Dict[str, Any]:
    """Generate AI-powered recommendations based on analysis."""
    recommendations = {
        "application_strategy": [],
        "resume_optimization": [],
        "interview_preparation": [],
        "skills_to_emphasize": []
    }

    # Extract recommendations from different analysis sources
    if "assistant_analysis" in analysis_results:
        # Parse assistant analysis for recommendations
        pass

    if "company_research" in analysis_results:
        company_strategy = analysis_results["company_research"].get("application_strategy", {})
        recommendations.update(company_strategy)

    return recommendations

def _load_master_resume() -> str:
    """Load master resume content (placeholder)."""
    # This would load from the uploaded master resume file
    return """
    Sample resume content that would be loaded from the user's master resume file.
    This includes skills, experience, education, and projects.
    """

def _create_enhanced_resume_data(
    personal_info: Dict[str, str],
    job_data: Dict[str, Any],
    optimization_results: Dict[str, Any],
    company_research: Dict[str, Any],
    target_salary: Optional[str]
) -> Dict[str, Any]:
    """Create enhanced resume data with AI optimizations."""

    base_resume_data = {
        "personal_info": personal_info,
        "summary": "AI-optimized professional summary",
        "experience": [],
        "skills": [],
        "projects": [],
        "education": []
    }

    # Apply AI optimizations
    if optimization_results.get("success"):
        # Parse optimization suggestions and apply them
        pass

    # Apply company-specific insights
    if company_research:
        # Incorporate company culture and values
        pass

    return base_resume_data

def _resume_data_to_text(resume_data: Dict[str, Any]) -> str:
    """Convert resume data to text for similarity calculation."""
    text_parts = []

    if "summary" in resume_data:
        text_parts.append(resume_data["summary"])

    if "experience" in resume_data:
        for exp in resume_data["experience"]:
            text_parts.append(str(exp))

    if "skills" in resume_data:
        text_parts.extend(resume_data["skills"])

    return " ".join(text_parts)

def _get_match_recommendation(similarity_score: float) -> str:
    """Get recommendation based on similarity score."""
    if similarity_score > 0.8:
        return "Excellent match - Highly recommended to apply"
    elif similarity_score > 0.6:
        return "Good match - Recommended with some resume optimization"
    elif similarity_score > 0.4:
        return "Moderate match - Consider applying with significant customization"
    else:
        return "Poor match - May not be suitable for your background"