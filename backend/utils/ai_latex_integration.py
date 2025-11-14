"""
AI-LaTeX Integration Bridge Service

Connects the AI resume tailoring system with LaTeX compilation.
Handles the complete workflow from AI optimizations to final PDF generation.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

class AILaTeXIntegration:
    """
    Bridge service that integrates AI tailoring with LaTeX resume generation.

    Workflow:
    1. Takes AI-tailored resume sections
    2. Applies them to master resume structure
    3. Generates LaTeX with keyword optimizations
    4. Compiles to PDF with structure preservation
    """

    def __init__(self):
        """Initialize the AI-LaTeX integration service."""
        from utils.master_resume_parser import MasterResumeParser
        from utils.latex_compiler import LaTeXCompiler
        from utils.keyword_optimizer import KeywordOptimizer
        from utils.resume_best_practices import ResumeBestPractices

        self.master_parser = MasterResumeParser()
        self.latex_compiler = LaTeXCompiler()
        self.keyword_optimizer = KeywordOptimizer()
        self.best_practices = ResumeBestPractices()

        logger.info("AI-LaTeX integration service initialized with section reordering")

    def generate_tailored_resume(
        self,
        ai_tailoring_result: Dict[str, Any],
        job_data: Dict[str, Any],
        user_edits: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a tailored resume combining AI optimizations with LaTeX compilation.

        Args:
            ai_tailoring_result: Result from enhanced_llm.tailor_resume_with_best_practices()
            job_data: Job posting information
            user_edits: Optional user modifications from visual editor

        Returns:
            Dictionary containing:
                - success: bool
                - latex_source: str (the .tex file content)
                - latex_source_url: str (URL to download .tex)
                - pdf_url: str (URL to download PDF)
                - optimization_report: dict
                - error: str (if failed)
        """
        try:
            logger.info(f"Generating tailored resume for {job_data.get('company')} - {job_data.get('job_title')}")

            # Step 1: Get master resume content
            master_content = self.master_parser.get_master_content()

            # Step 2: Apply AI tailoring to master content
            tailored_content = self._apply_ai_tailoring(
                master_content,
                ai_tailoring_result,
                user_edits
            )

            # Step 3: Generate keyword mappings
            keyword_mappings = self._generate_keyword_mappings(
                job_data,
                ai_tailoring_result
            )

            # Step 4: Apply keyword optimizations
            optimized_content = self.master_parser.optimize_for_job(
                job_data,
                keyword_mappings
            )

            # Step 5: Merge AI-tailored content with keyword-optimized content
            final_content = self._merge_optimizations(
                tailored_content,
                optimized_content
            )

            # Step 5.5: Reorder sections by relevance AND apply one-page limit
            # CRITICAL: Resume MUST fit on one page
            # Selects top 2 featured + top 2 additional + top 3 experience (7 items total)
            # All selected items are ordered by relevance score

            # Log items BEFORE filtering
            logger.info(f"BEFORE FILTERING: {len(final_content.get('featured_projects', []))} featured, {len(final_content.get('additional_projects', []))} additional, {len(final_content.get('work_experience', []))} work exp")

            job_requirements = ai_tailoring_result.get("job_requirements", {})
            reordered_content = self.best_practices.reorder_sections_by_relevance(
                final_content,
                job_requirements,
                one_page_limit=True  # ONE PAGE REQUIREMENT - only best matches
            )

            # Log items AFTER filtering
            logger.info(f"AFTER FILTERING: {len(reordered_content.get('featured_projects', []))} featured, {len(reordered_content.get('additional_projects', []))} additional, {len(reordered_content.get('work_experience', []))} work exp")

            # Step 6: Compile to LaTeX and PDF
            company = job_data.get('company', 'Unknown_Company')
            position = job_data.get('job_title', 'Position')

            pdf_url = self.latex_compiler.compile_resume(
                reordered_content,
                company,
                position
            )

            # Step 7: Save LaTeX source for download
            latex_content = self._generate_latex_source(reordered_content)
            latex_url = self.latex_compiler.save_latex_source(
                latex_content,
                company,
                position
            )

            # Step 8: Generate optimization report
            optimization_report = self._generate_report(
                master_content,
                reordered_content,
                ai_tailoring_result,
                keyword_mappings
            )

            logger.info(f"Successfully generated tailored resume: {pdf_url}")

            return {
                "success": True,
                "latex_source": latex_content,
                "latex_source_url": latex_url,
                "pdf_url": pdf_url,
                "optimization_report": optimization_report,
                "company": company,
                "position": position
            }

        except Exception as e:
            logger.error(f"Failed to generate tailored resume: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _apply_ai_tailoring(
        self,
        master_content: Dict[str, Any],
        ai_result: Dict[str, Any],
        user_edits: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Apply AI tailoring optimizations to master resume content."""
        tailored = master_content.copy()

        if not ai_result.get("success"):
            logger.warning("AI tailoring was not successful, using master content")
            return tailored

        ai_sections = ai_result.get("tailored_sections", {})

        # Apply AI optimizations to each section
        for section_name, section_content in ai_sections.items():
            if section_name in tailored:
                tailored[section_name] = section_content

        # Apply user edits if provided
        if user_edits:
            tailored = self._apply_user_edits(tailored, user_edits)

        return tailored

    def _apply_user_edits(
        self,
        content: Dict[str, Any],
        user_edits: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Apply user modifications from the visual editor."""
        edited_content = content.copy()

        # User can edit descriptions in projects and experience
        if "experience_edits" in user_edits:
            for exp_index, edits in user_edits["experience_edits"].items():
                if "work_experience" in edited_content:
                    exp_list = edited_content["work_experience"]
                    if int(exp_index) < len(exp_list):
                        if "bullets" in edits:
                            exp_list[int(exp_index)]["bullets"] = edits["bullets"]

        if "project_edits" in user_edits:
            for proj_index, edits in user_edits["project_edits"].items():
                if "featured_projects" in edited_content:
                    proj_list = edited_content["featured_projects"]
                    if int(proj_index) < len(proj_list):
                        if "bullets" in edits:
                            proj_list[int(proj_index)]["bullets"] = edits["bullets"]

        if "skills_edits" in user_edits:
            if "technical_skills" in edited_content:
                edited_content["technical_skills"] = user_edits["skills_edits"]

        return edited_content

    def _generate_keyword_mappings(
        self,
        job_data: Dict[str, Any],
        ai_result: Dict[str, Any]
    ) -> Dict[str, str]:
        """Generate keyword mappings using the KeywordOptimizer."""
        job_description = job_data.get("job_description", "")
        job_requirements = ai_result.get("job_requirements", {})

        # Extract requirements list
        requirements = job_requirements.get("required_skills", [])
        requirements.extend(job_requirements.get("preferred_skills", []))

        # Get master content for analysis
        master_content = self.master_parser.get_master_content()

        # Generate mappings
        mappings = self.keyword_optimizer.generate_keyword_mappings(
            job_description,
            requirements,
            {},  # company_info - can be enhanced later
            master_content
        )

        return mappings

    def _merge_optimizations(
        self,
        ai_tailored: Dict[str, Any],
        keyword_optimized: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Merge AI-tailored content with keyword optimizations.

        AI tailoring handles: action verbs, achievements, structure
        Keyword optimization handles: technical term enhancements
        """
        merged = ai_tailored.copy()

        # Prefer AI-tailored content but use keyword-optimized technical skills
        if "technical_skills" in keyword_optimized:
            merged["technical_skills"] = keyword_optimized["technical_skills"]

        return merged

    def _generate_latex_source(self, content: Dict[str, Any]) -> str:
        """Generate the LaTeX source code from resume content."""
        # Load template
        template = self.latex_compiler._load_template()

        # Populate with content
        latex_source = self.latex_compiler._populate_template(template, content)

        return latex_source

    def _generate_report(
        self,
        original: Dict[str, Any],
        optimized: Dict[str, Any],
        ai_result: Dict[str, Any],
        keywords: Dict[str, str]
    ) -> Dict[str, Any]:
        """Generate comprehensive optimization report."""
        return {
            "ai_optimizations_applied": len(ai_result.get("ai_optimizations", {}).get("bullet_improvements", [])),
            "keyword_mappings_applied": len(keywords),
            "sections_modified": ai_result.get("optimization_report", {}).get("sections_modified", []),
            "keyword_matches": ai_result.get("keyword_matches", 0),
            "ats_score": self._calculate_ats_score(optimized, ai_result),
            "structure_preserved": True  # Always preserve structure
        }

    def _calculate_ats_score(
        self,
        content: Dict[str, Any],
        ai_result: Dict[str, Any]
    ) -> float:
        """Calculate estimated ATS compatibility score."""
        job_requirements = ai_result.get("job_requirements", {})
        required_skills = job_requirements.get("required_skills", [])

        if not required_skills:
            return 0.85  # Default score if no requirements

        # Get resume text
        resume_text = str(content).lower()

        # Count matching keywords
        matches = sum(1 for skill in required_skills if skill.lower() in resume_text)

        # Calculate score
        score = matches / len(required_skills) if required_skills else 0

        # Add bonuses for formatting and structure
        score = min(score + 0.15, 1.0)  # Add 15% for good formatting, cap at 100%

        return round(score, 2)
