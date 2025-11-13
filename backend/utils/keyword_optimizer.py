"""
Intelligent Keyword Optimization Engine

Generates smart keyword mappings that enhance ATS compatibility while
maintaining authenticity and the exact structure of the resume.

This system analyzes job requirements and creates targeted optimizations
that improve job-resume matching without removing any content.
"""

import re
import logging
from typing import Dict, Any, List, Set, Tuple
from collections import Counter

logger = logging.getLogger(__name__)

class KeywordOptimizer:
    """
    Generates intelligent keyword mappings for resume optimization.

    This class analyzes job requirements and creates mappings that:
    1. Enhance ATS keyword matching
    2. Maintain content authenticity
    3. Preserve exact resume structure
    4. Optimize for specific job requirements
    """

    def __init__(self):
        """Initialize the keyword optimizer."""
        # All keyword mappings are now generated dynamically from job descriptions
        # NO generic mappings - everything is job-specific
        logger.info("KeywordOptimizer initialized - using job-specific extraction only")

    def generate_keyword_mappings(
        self,
        job_description: str,
        job_requirements: List[str],
        company_info: Dict[str, Any],
        master_resume_content: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Generate intelligent keyword mappings for job-specific optimization.

        Args:
            job_description: Full job posting text
            job_requirements: Extracted job requirements
            company_info: Company research data
            master_resume_content: Current resume content

        Returns:
            Dictionary mapping original keywords to optimized versions
        """
        try:
            logger.info("Generating job-specific keyword mappings (NO generic expansions)")

            # Extract keywords from job posting ONLY
            job_keywords = self._extract_job_keywords(job_description, job_requirements)

            # Analyze company culture and tech stack
            company_keywords = self._extract_company_keywords(company_info)

            # Generate targeted mappings ONLY from job description
            mappings = {}

            # ONLY job-specific enhancements (NO generic mappings)
            job_specific_mappings = self._generate_job_specific_mappings(
                job_keywords, master_resume_content
            )
            mappings.update(job_specific_mappings)

            # Add company-specific optimizations (if company info available)
            company_specific_mappings = self._generate_company_specific_mappings(
                company_keywords, master_resume_content
            )
            mappings.update(company_specific_mappings)

            # Filter mappings to avoid conflicts and ensure quality
            filtered_mappings = self._filter_and_validate_mappings(mappings, master_resume_content)

            logger.info(f"Generated {len(filtered_mappings)} job-specific keyword mappings")
            return filtered_mappings

        except Exception as e:
            logger.error(f"Failed to generate keyword mappings: {e}")
            return {}  # Return empty dict instead of generic mappings

    def _extract_job_keywords(self, job_description: str, requirements: List[str]) -> Set[str]:
        """Extract important keywords from job posting."""
        keywords = set()

        # Combine job description and requirements
        full_text = job_description + " " + " ".join(requirements)
        full_text = full_text.lower()

        # Technical keywords to look for
        tech_patterns = [
            r'\b(python|javascript|react|node|java|c\+\+|rust|go|swift)\b',
            r'\b(aws|azure|gcp|docker|kubernetes|terraform)\b',
            r'\b(machine learning|ai|artificial intelligence|deep learning)\b',
            r'\b(sql|nosql|postgresql|mongodb|redis)\b',
            r'\b(git|github|gitlab|ci/cd|devops)\b',
            r'\b(frontend|backend|full.?stack|mobile)\b',
            r'\b(agile|scrum|kanban|jira)\b',
            r'\b(api|rest|graphql|microservices)\b'
        ]

        for pattern in tech_patterns:
            matches = re.findall(pattern, full_text)
            keywords.update(matches)

        # Extract skills mentioned in requirements
        for req in requirements:
            # Look for skill patterns
            skill_matches = re.findall(r'\b[A-Z][a-zA-Z+#.]*\b', req)
            keywords.update([skill.lower() for skill in skill_matches if len(skill) > 2])

        return keywords

    def _extract_company_keywords(self, company_info: Dict[str, Any]) -> Set[str]:
        """Extract relevant keywords from company research."""
        keywords = set()

        if not company_info:
            return keywords

        # Extract from company description
        description = company_info.get("description", "")
        if description:
            # Look for technology mentions
            tech_words = re.findall(r'\b(AI|ML|IoT|SaaS|cloud|mobile|web|data|analytics)\b', description, re.IGNORECASE)
            keywords.update([word.lower() for word in tech_words])

        # Extract from tech stack
        tech_stack = company_info.get("tech_stack", [])
        if isinstance(tech_stack, list):
            keywords.update([tech.lower() for tech in tech_stack])

        # Extract from company values/culture
        culture = company_info.get("culture", "")
        if culture:
            value_words = re.findall(r'\b(innovation|collaboration|leadership|excellence|quality)\b', culture, re.IGNORECASE)
            keywords.update([word.lower() for word in value_words])

        return keywords

    def _generate_job_specific_mappings(
        self,
        job_keywords: Set[str],
        resume_content: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Generate mappings specific to the job requirements.

        Uses GPT-4o to extract EXACT phrases from job descriptions for keyword mirroring.
        This implements research-based resume optimization with exact language matching.
        """
        mappings = {}

        # Job-specific keyword matching - using EXACT phrases from job description
        # Target 2-3% keyword density (10-15 keywords per 500 words)
        for keyword in list(job_keywords)[:15]:  # Limit to 15 for optimal density
            keyword_lower = keyword.lower()

            # Check if keyword appears in resume (case-insensitive)
            resume_text = self._get_resume_text(resume_content).lower()

            if keyword_lower in resume_text:
                # Only create mapping if keyword is already present
                # This ensures we're enhancing existing content, not adding false claims
                mappings[keyword] = keyword  # Use exact job language

        logger.info(f"Generated {len(mappings)} job-specific keyword mappings using EXACT phrases")
        return mappings

    def _generate_company_specific_mappings(
        self,
        company_keywords: Set[str],
        resume_content: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Generate mappings specific to the company culture and tech stack.

        Uses EXACT phrases from company research to mirror company language.
        """
        mappings = {}

        # Company-specific keyword matching - using EXACT company language
        # Only add if keywords already present in resume (no false claims)
        resume_text = self._get_resume_text(resume_content).lower()

        for keyword in list(company_keywords)[:5]:  # Limit to 5 company-specific keywords
            keyword_lower = keyword.lower()

            if keyword_lower in resume_text:
                # Mirror company's exact terminology
                mappings[keyword] = keyword

        logger.info(f"Generated {len(mappings)} company-specific keyword mappings using EXACT language")
        return mappings

    def _filter_and_validate_mappings(
        self,
        mappings: Dict[str, str],
        resume_content: Dict[str, Any]
    ) -> Dict[str, str]:
        """Filter and validate mappings to avoid conflicts and ensure quality."""
        filtered_mappings = {}

        for original, replacement in mappings.items():
            # Skip if replacement is too similar to original
            if original.lower() == replacement.lower():
                continue

            # Skip if replacement is too long (might break formatting)
            if len(replacement) > len(original) * 3:
                continue

            # Skip if original doesn't appear in resume (no point in mapping)
            resume_text = self._get_resume_text(resume_content)
            if original.lower() not in resume_text.lower():
                continue

            # Skip if replacement contains special characters that might break LaTeX
            if any(char in replacement for char in ['#', '%', '&', '_', '{', '}', '$']):
                # Escape LaTeX special characters
                replacement = self._escape_latex_chars(replacement)

            filtered_mappings[original] = replacement

        return filtered_mappings

    def _get_resume_text(self, resume_content: Dict[str, Any]) -> str:
        """Extract all text content from resume for analysis."""
        text_parts = []

        # Add objective
        text_parts.append(resume_content.get("objective", ""))

        # Add technical skills
        skills = resume_content.get("technical_skills", {})
        for skill_category in skills.values():
            text_parts.append(skill_category)

        # Add project descriptions
        for project_section in ["featured_projects", "additional_projects"]:
            projects = resume_content.get(project_section, [])
            for project in projects:
                text_parts.extend(project.get("bullets", []))

        # Add work experience
        experiences = resume_content.get("work_experience", [])
        for experience in experiences:
            text_parts.extend(experience.get("bullets", []))

        return " ".join(text_parts)

    def _escape_latex_chars(self, text: str) -> str:
        """Escape special LaTeX characters."""
        latex_special_chars = {
            '#': '\\#',
            '%': '\\%',
            '&': '\\&',
            '_': '\\_',
            '{': '\\{',
            '}': '\\}',
            '$': '\\$'
        }

        for char, escaped in latex_special_chars.items():
            text = text.replace(char, escaped)

        return text

    def calculate_optimization_score(
        self,
        original_content: Dict[str, Any],
        optimized_content: Dict[str, Any],
        job_keywords: Set[str]
    ) -> Dict[str, float]:
        """Calculate how well the optimization improved keyword matching."""
        original_text = self._get_resume_text(original_content).lower()
        optimized_text = self._get_resume_text(optimized_content).lower()

        original_matches = sum(1 for keyword in job_keywords if keyword.lower() in original_text)
        optimized_matches = sum(1 for keyword in job_keywords if keyword.lower() in optimized_text)

        total_keywords = len(job_keywords)

        return {
            "original_score": original_matches / total_keywords if total_keywords > 0 else 0,
            "optimized_score": optimized_matches / total_keywords if total_keywords > 0 else 0,
            "improvement": (optimized_matches - original_matches) / total_keywords if total_keywords > 0 else 0,
            "keywords_added": optimized_matches - original_matches
        }