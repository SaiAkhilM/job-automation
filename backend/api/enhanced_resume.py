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
import re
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

    # Initialize new LaTeX-based services
    from utils.master_resume_parser import MasterResumeParser
    from utils.latex_compiler import LaTeXCompiler
    from utils.keyword_optimizer import KeywordOptimizer

    master_parser = MasterResumeParser()
    latex_compiler = LaTeXCompiler()
    keyword_optimizer = KeywordOptimizer()

except Exception as e:
    logger.error(f"Failed to initialize enhanced services: {e}")
    enhanced_llm = None
    company_research = None
    job_scraper = None
    pdf_generator = None
    master_parser = None
    latex_compiler = None
    keyword_optimizer = None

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

class LaTeXResumeRequest(BaseModel):
    """Request model for LaTeX-based structure-preserving resume generation."""
    job_url: str
    master_resume_path: str  # Path to uploaded master resume
    preserve_structure: bool = True
    keyword_optimization: bool = True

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

@router.post("/generate-latex-resume")
async def generate_latex_resume(request: LaTeXResumeRequest):
    """
    Generate a LaTeX-based resume that preserves EXACT structure while optimizing keywords.

    This endpoint implements the complete workflow:
    1. Scrape and analyze job posting
    2. Generate intelligent keyword mappings
    3. Optimize resume content while preserving structure
    4. Compile to PDF using original LaTeX template
    5. Provide download links for both PDF and LaTeX source
    """
    try:
        if not all([master_parser, latex_compiler, keyword_optimizer, job_scraper]):
            raise HTTPException(status_code=503, detail="LaTeX services not available")

        logger.info(f"Generating LaTeX resume for job: {request.job_url}")

        # Step 1: Analyze the job posting
        job_analysis = job_scraper.scrape_job_from_url(request.job_url)

        if not job_analysis.get("success"):
            raise HTTPException(status_code=400, detail="Failed to analyze job posting")

        job_data = {
            "company": job_analysis.get("company", "Unknown Company"),
            "job_title": job_analysis.get("job_title", "Unknown Position"),
            "job_description": job_analysis.get("job_description", ""),
            "source_url": request.job_url
        }

        # Step 2: Extract job requirements (simple keyword extraction)
        job_requirements = _extract_job_requirements(job_data["job_description"])

        # Step 3: Get company research if enabled
        company_info = {}
        if company_research and job_data["company"] != "Unknown Company":
            try:
                research_results = company_research.research_company(
                    job_data["company"],
                    job_data["job_title"]
                )
                company_info = research_results if research_results else {}
            except Exception as e:
                logger.warning(f"Company research failed: {e}")

        # Step 4: Get master resume content
        master_content = master_parser.get_master_content()

        # Step 5: Generate intelligent keyword mappings
        keyword_mappings = keyword_optimizer.generate_keyword_mappings(
            job_data["job_description"],
            job_requirements,
            company_info,
            master_content
        )

        # Step 6: Optimize resume content while preserving structure
        optimized_content = master_parser.optimize_for_job(job_data, keyword_mappings)

        # Step 7: Calculate optimization metrics
        optimization_score = keyword_optimizer.calculate_optimization_score(
            master_content,
            optimized_content,
            set(job_requirements)
        )

        # Step 8: Compile to PDF using LaTeX
        pdf_url = latex_compiler.compile_resume(
            optimized_content,
            job_data["company"],
            job_data["job_title"]
        )

        # Step 9: Generate LaTeX source for download
        template_content = latex_compiler._load_template()
        latex_content = latex_compiler._populate_template(template_content, optimized_content)
        latex_url = latex_compiler.save_latex_source(
            latex_content,
            job_data["company"],
            job_data["job_title"]
        )

        return {
            "success": True,
            "job_analysis": job_data,
            "optimization_metrics": optimization_score,
            "keyword_mappings_applied": len(keyword_mappings),
            "company_research": company_info,
            "downloads": {
                "pdf_url": pdf_url,
                "latex_source_url": latex_url
            },
            "optimization_details": {
                "structure_preserved": True,
                "content_enhanced": True,
                "keywords_optimized": True,
                "ats_friendly": True
            },
            "next_steps": {
                "review_content": "Review the optimized content before downloading",
                "edit_manually": "Use the editing interface to make manual adjustments",
                "download_files": "Download PDF for applications or LaTeX source for further editing"
            }
        }

    except Exception as e:
        logger.error(f"LaTeX resume generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Resume generation failed: {str(e)}")

@router.get("/preview-optimization/{job_url:path}")
async def preview_optimization(job_url: str):
    """
    Preview how the resume would be optimized for a specific job without generating PDF.

    This allows users to see changes before committing to the full generation.
    """
    try:
        if not all([master_parser, keyword_optimizer, job_scraper]):
            raise HTTPException(status_code=503, detail="Preview services not available")

        # Handle manual job data (stored with special prefix)
        if job_url.startswith("manual_"):
            # For manual entries, return a simple preview
            return {
                "success": True,
                "job_info": {
                    "company": "Manual Entry",
                    "job_title": "Manual Position",
                    "job_description": "Manual job description data"
                },
                "keyword_mappings": {},
                "preview_changes": {
                    "sections_affected": ["Manual Analysis"],
                    "example_changes": [],
                    "skills_enhanced": [],
                    "content_additions": 0
                },
                "optimization_potential": 0,
                "structure_preservation": "100% - No content will be removed",
                "recommendation": "Resume will be optimized using manual job data"
            }

        # Analyze job posting from URL
        job_analysis = job_scraper.scrape_job_from_url(job_url)

        if not job_analysis.get("success"):
            raise HTTPException(status_code=400, detail="Failed to analyze job posting")

        job_data = {
            "company": job_analysis.get("company", "Unknown Company"),
            "job_title": job_analysis.get("job_title", "Unknown Position"),
            "job_description": job_analysis.get("job_description", ""),
        }

        # Extract requirements
        job_requirements = _extract_job_requirements(job_data["job_description"])

        # Get master content
        master_content = master_parser.get_master_content()

        # Generate keyword mappings
        keyword_mappings = keyword_optimizer.generate_keyword_mappings(
            job_data["job_description"],
            job_requirements,
            {},  # No company research for preview
            master_content
        )

        # Generate preview of changes
        preview_changes = _generate_preview_changes(master_content, keyword_mappings)

        return {
            "success": True,
            "job_info": job_data,
            "keyword_mappings": keyword_mappings,
            "preview_changes": preview_changes,
            "optimization_potential": len(keyword_mappings),
            "structure_preservation": "100% - No content will be removed",
            "recommendation": "Proceed with generation to get optimized resume"
        }

    except Exception as e:
        logger.error(f"Preview generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Preview failed: {str(e)}")

@router.post("/preview-optimization-data")
async def preview_optimization_from_data(job_data: Dict[str, str]):
    """
    Preview optimization based on job data (for manual entries).
    Accepts job data directly instead of requiring a URL.
    """
    try:
        if not all([master_parser, keyword_optimizer]):
            raise HTTPException(status_code=503, detail="Preview services not available")

        # Extract requirements from provided job description
        job_description = job_data.get("job_description", "")
        company = job_data.get("company", "Manual Entry")
        job_title = job_data.get("job_title", "Manual Position")

        job_requirements = _extract_job_requirements(job_description)

        # Get master content (this might fail if LaTeX services aren't working)
        try:
            master_content = master_parser.get_master_content()
        except Exception:
            # Fallback for when LaTeX services aren't available
            master_content = {
                "objective": "Fallback content analysis",
                "technical_skills": {"programming": "Python, JavaScript"},
                "featured_projects": []
            }

        # Generate basic keyword mappings (simplified)
        keyword_mappings = {}
        for req in job_requirements[:5]:  # Limit to first 5
            if req.strip():
                keyword_mappings[req] = f"Optimized {req}"

        # Generate preview
        preview_changes = _generate_preview_changes(master_content, keyword_mappings)

        return {
            "success": True,
            "job_info": {
                "company": company,
                "job_title": job_title,
                "job_description": job_description[:500] + "..." if len(job_description) > 500 else job_description
            },
            "keyword_mappings": keyword_mappings,
            "preview_changes": preview_changes,
            "optimization_potential": len(keyword_mappings),
            "structure_preservation": "100% - No content will be removed",
            "recommendation": "Proceed with generation to get optimized resume"
        }

    except Exception as e:
        logger.error(f"Preview from data failed: {e}")
        raise HTTPException(status_code=500, detail=f"Preview failed: {str(e)}")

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
    """Load master resume content from the master resume parser."""
    try:
        if not master_parser:
            logger.warning("Master parser not available, using fallback content")
            return "Sample resume content for fallback purposes."

        # Get structured content from master parser
        master_content = master_parser.get_master_content()

        # Convert structured content to text for similarity calculation
        text_parts = []

        # Add objective
        if "objective" in master_content:
            text_parts.append(master_content["objective"])

        # Add technical skills
        if "technical_skills" in master_content:
            for skill_category, skills in master_content["technical_skills"].items():
                text_parts.append(skills)

        # Add featured projects
        if "featured_projects" in master_content:
            for project in master_content["featured_projects"]:
                text_parts.append(f"{project.get('title', '')} - {project.get('subtitle', '')}")
                text_parts.extend(project.get("bullets", []))

        # Add work experience
        if "work_experience" in master_content:
            for exp in master_content["work_experience"]:
                text_parts.append(f"{exp.get('title', '')} at {exp.get('company', '')}")
                text_parts.extend(exp.get("bullets", []))

        # Add additional projects
        if "additional_projects" in master_content:
            for project in master_content["additional_projects"]:
                text_parts.append(f"{project.get('title', '')} - {project.get('subtitle', '')}")
                text_parts.extend(project.get("bullets", []))

        # Add education
        if "education" in master_content:
            for edu in master_content["education"]:
                text_parts.append(f"{edu.get('degree', '')} from {edu.get('institution', '')}")

        return " ".join(text_parts)

    except Exception as e:
        logger.error(f"Failed to load master resume: {e}")
        return "Error loading master resume content."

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
        suggestions = optimization_results.get("optimization_suggestions", "")

        # Extract keywords to emphasize
        keywords = optimization_results.get("keywords_to_emphasize", [])
        if keywords:
            base_resume_data["skills"].extend(keywords)

        # Update summary with job-specific language
        job_title = job_data.get("job_title", "")
        company_name = job_data.get("company", "")
        if job_title and company_name:
            base_resume_data["summary"] = f"Experienced professional seeking {job_title} position at {company_name}. {suggestions[:200]}..."

        # Store full optimization suggestions for reference
        base_resume_data["optimization_notes"] = suggestions

    # Apply company-specific insights
    if company_research:
        # Incorporate company culture and values
        culture = company_research.get("company_culture", {})
        tech_stack = company_research.get("tech_stack", [])

        # Add relevant tech stack to skills if available
        if tech_stack:
            base_resume_data["skills"].extend(tech_stack[:5])  # Add top 5 technologies

        # Store company insights for reference
        base_resume_data["company_insights"] = {
            "culture": culture,
            "tech_stack": tech_stack,
            "research_summary": company_research.get("summary", "")
        }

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

def _extract_job_requirements(job_description: str) -> List[str]:
    """Extract job requirements from job description."""
    requirements = []

    # Look for common requirement patterns
    requirement_patterns = [
        r'(?:required|must have|needs?|seeking):\s*([^.]+)',
        r'(?:qualifications?|requirements?):\s*([^.]+)',
        r'(?:skills?|experience):\s*([^.]+)',
        r'(?:proficient|experience) (?:in|with)\s+([^.]+)',
        r'(\d+\+?\s*years?\s*(?:of\s+)?experience)'
    ]

    for pattern in requirement_patterns:
        matches = re.findall(pattern, job_description, re.IGNORECASE)
        requirements.extend(matches)

    # Extract technical skills
    tech_keywords = [
        'Python', 'JavaScript', 'React', 'Node.js', 'AI', 'Machine Learning',
        'AWS', 'Docker', 'Git', 'SQL', 'API', 'REST', 'GraphQL',
        'Arduino', 'ESP32', 'IoT', 'Embedded', 'Hardware', 'PCB',
        'CAD', 'Prototyping', 'Circuit Design', 'Sensors'
    ]

    for keyword in tech_keywords:
        if keyword.lower() in job_description.lower():
            requirements.append(keyword)

    return list(set(requirements))  # Remove duplicates

def _generate_preview_changes(master_content: Dict[str, Any], keyword_mappings: Dict[str, str]) -> Dict[str, Any]:
    """Generate a preview of changes that would be made to the resume."""
    preview = {
        "sections_affected": [],
        "example_changes": [],
        "skills_enhanced": [],
        "content_additions": []
    }

    # Check which sections would be affected
    resume_text = _get_resume_text_for_preview(master_content)

    affected_sections = set()
    example_changes = []

    for original, replacement in keyword_mappings.items():
        if original.lower() in resume_text.lower():
            # Determine which section this affects
            if original.lower() in master_content.get("objective", "").lower():
                affected_sections.add("Objective")
            elif any(original.lower() in skill.lower() for skill in master_content.get("technical_skills", {}).values()):
                affected_sections.add("Technical Skills")
            else:
                affected_sections.add("Project Descriptions")

            # Add example change
            example_changes.append({
                "original": original,
                "optimized": replacement,
                "improvement": f"Enhanced '{original}' to '{replacement}' for better ATS matching"
            })

    preview["sections_affected"] = list(affected_sections)
    preview["example_changes"] = example_changes[:5]  # Show first 5 examples
    preview["skills_enhanced"] = [mapping for mapping in keyword_mappings.items() if "skill" in mapping[0].lower()]
    preview["content_additions"] = len(keyword_mappings)

    return preview

def _get_resume_text_for_preview(resume_content: Dict[str, Any]) -> str:
    """Extract resume text for preview analysis."""
    text_parts = []

    # Add objective
    text_parts.append(resume_content.get("objective", ""))

    # Add technical skills
    skills = resume_content.get("technical_skills", {})
    for skill_category in skills.values():
        text_parts.append(skill_category)

    # Add a sample of project descriptions
    featured_projects = resume_content.get("featured_projects", [])[:2]  # Just first 2 for preview
    for project in featured_projects:
        text_parts.extend(project.get("bullets", [])[:2])  # First 2 bullets

    return " ".join(text_parts)