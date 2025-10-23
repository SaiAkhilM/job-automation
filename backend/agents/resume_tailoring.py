"""
Resume Tailoring Agent - Core component for customizing resumes for specific job postings.

This agent:
1. Parses master resume content
2. Analyzes job descriptions for key requirements
3. Uses LLM to tailor content for relevance
4. Generates professional PDF output
5. Ensures resume fits on one page while maximizing impact
"""

import os
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import PyPDF2
from io import BytesIO

import sys
import os
from pathlib import Path

# Add backend to path for imports
backend_path = str(Path(__file__).parent.parent)
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from utils.llm_service import LLMService
from utils.pdf_generator import PDFGenerator

logger = logging.getLogger(__name__)

class ResumeTailoringAgent:
    """
    Agent responsible for tailoring resumes to specific job postings.
    """

    def __init__(self):
        """Initialize the resume tailoring agent."""
        self.llm_service = LLMService()
        self.pdf_generator = PDFGenerator()

        # Configuration
        self.relevance_threshold = float(os.getenv("RESUME_TAILORING_THRESHOLD", "0.3"))
        self.target_pages = 1.0

        logger.info(f"Resume tailoring agent initialized with threshold: {self.relevance_threshold}")

    async def tailor_resume(
        self,
        master_resume_path: str,
        job_description: str,
        job_title: str,
        company: str,
        personal_info: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Main method to tailor a resume for a specific job.

        Args:
            master_resume_path: Path to the master resume PDF
            job_description: Job posting description
            job_title: Target job title
            company: Target company name
            personal_info: Personal information for the header

        Returns:
            Dictionary containing tailored resume data and file path
        """
        try:
            logger.info(f"Starting resume tailoring for {company} - {job_title}")

            # Step 1: Parse the master resume
            master_content = await self._parse_master_resume(master_resume_path)

            # Step 2: Analyze job relevance
            overall_relevance = self.llm_service.analyze_job_relevance(
                self._extract_text_from_content(master_content),
                job_description
            )

            logger.info(f"Overall job relevance score: {overall_relevance:.2f}")

            # Step 3: Tailor content using LLM
            tailored_content = await self.llm_service.tailor_resume_content(
                master_content,
                job_description,
                job_title,
                company
            )

            # Step 4: Validate content length
            tailored_content = self._ensure_appropriate_length(tailored_content)

            # Step 5: Generate PDF
            pdf_path = self.pdf_generator.generate_resume_pdf(
                tailored_content,
                personal_info,
                company,
                job_title
            )

            # Step 6: Prepare result
            result = {
                "success": True,
                "pdf_path": pdf_path,
                "overall_relevance": overall_relevance,
                "tailored_content": tailored_content,
                "company": company,
                "job_title": job_title,
                "generated_at": datetime.now().isoformat(),
                "stats": {
                    "experiences_included": len([e for e in tailored_content.get('experiences', [])
                                               if e.get('relevance_score', 1.0) >= self.relevance_threshold]),
                    "projects_included": len([p for p in tailored_content.get('projects', [])
                                            if p.get('relevance_score', 1.0) >= self.relevance_threshold]),
                    "estimated_pages": self.pdf_generator.get_resume_size_estimate(tailored_content)
                }
            }

            logger.info(f"Resume tailoring completed successfully for {company}")
            return result

        except Exception as e:
            logger.error(f"Error tailoring resume: {e}")
            return {
                "success": False,
                "error": str(e),
                "company": company,
                "job_title": job_title
            }

    async def _parse_master_resume(self, pdf_path: str) -> Dict[str, Any]:
        """
        Parse the master resume PDF into structured data.

        Args:
            pdf_path: Path to the master resume PDF file

        Returns:
            Structured resume data
        """
        try:
            # For now, we'll use a simplified approach
            # In production, you'd want more sophisticated PDF parsing
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()

            # Parse text into sections (simplified approach)
            # In production, use more sophisticated parsing or require structured input
            sections = self._parse_resume_text(text)

            logger.info("Master resume parsed successfully")
            return sections

        except Exception as e:
            logger.error(f"Error parsing master resume: {e}")
            # Return a default structure if parsing fails
            return self._get_default_resume_structure()

    def _parse_resume_text(self, text: str) -> Dict[str, Any]:
        """
        Parse resume text into structured sections.

        This is a simplified parser. In production, you'd want more sophisticated
        parsing or require structured input data.
        """
        # This is a placeholder implementation
        # In practice, you'd implement proper section detection
        return {
            "experiences": [
                {
                    "title": "Software Engineer Intern",
                    "company": "Tech Company",
                    "duration": "Summer 2023",
                    "description": "Developed web applications using React and Node.js. Collaborated with cross-functional teams on agile projects.",
                    "relevance_score": 0.8
                }
            ],
            "projects": [
                {
                    "name": "Personal Portfolio Website",
                    "description": "Built responsive portfolio website using React and deployed on AWS",
                    "technologies": ["React", "JavaScript", "AWS", "CSS"],
                    "relevance_score": 0.7
                }
            ],
            "skills": {
                "technical": ["Python", "JavaScript", "React", "Node.js", "Git", "SQL"],
                "relevant_keywords": []
            },
            "summary": "Motivated computer science student with hands-on experience in full-stack development and strong problem-solving skills."
        }

    def _get_default_resume_structure(self) -> Dict[str, Any]:
        """Get a default resume structure for fallback."""
        return {
            "experiences": [],
            "projects": [],
            "skills": {
                "technical": [],
                "relevant_keywords": []
            },
            "summary": "Please upload your master resume to get started."
        }

    def _extract_text_from_content(self, content: Dict[str, Any]) -> str:
        """Extract plain text from structured resume content."""
        text_parts = []

        # Add summary
        if content.get('summary'):
            text_parts.append(content['summary'])

        # Add experiences
        for exp in content.get('experiences', []):
            text_parts.append(f"{exp.get('title', '')} at {exp.get('company', '')}")
            text_parts.append(exp.get('description', ''))

        # Add projects
        for project in content.get('projects', []):
            text_parts.append(project.get('name', ''))
            text_parts.append(project.get('description', ''))

        # Add skills
        skills = content.get('skills', {})
        if skills.get('technical'):
            text_parts.append(" ".join(skills['technical']))

        return " ".join(text_parts)

    def _ensure_appropriate_length(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ensure the tailored content will fit appropriately on target page count.

        Args:
            content: Tailored resume content

        Returns:
            Content adjusted for appropriate length
        """
        # Estimate current size
        estimated_pages = self.pdf_generator.get_resume_size_estimate(content)

        logger.info(f"Estimated resume size: {estimated_pages:.2f} pages")

        # If too long, remove lowest-scoring items
        if estimated_pages > self.target_pages:
            logger.info("Resume too long, removing lowest-scoring content")

            # Sort experiences by relevance and keep top ones
            experiences = content.get('experiences', [])
            experiences.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

            # Keep experiences that fit within target length
            target_exp_count = max(2, int(len(experiences) * 0.7))  # Keep at least 2, or 70%
            content['experiences'] = experiences[:target_exp_count]

            # Do the same for projects
            projects = content.get('projects', [])
            projects.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

            target_proj_count = max(1, int(len(projects) * 0.8))  # Keep at least 1, or 80%
            content['projects'] = projects[:target_proj_count]

        return content

    def get_tailoring_stats(self, tailored_content: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate statistics about the tailoring process.

        Args:
            tailored_content: The tailored resume content

        Returns:
            Statistics about the tailoring
        """
        experiences = tailored_content.get('experiences', [])
        projects = tailored_content.get('projects', [])

        included_exp = [e for e in experiences if e.get('relevance_score', 1.0) >= self.relevance_threshold]
        included_proj = [p for p in projects if p.get('relevance_score', 1.0) >= self.relevance_threshold]

        return {
            "total_experiences": len(experiences),
            "included_experiences": len(included_exp),
            "total_projects": len(projects),
            "included_projects": len(included_proj),
            "avg_experience_relevance": sum(e.get('relevance_score', 0) for e in included_exp) / max(len(included_exp), 1),
            "avg_project_relevance": sum(p.get('relevance_score', 0) for p in included_proj) / max(len(included_proj), 1),
            "estimated_pages": self.pdf_generator.get_resume_size_estimate(tailored_content)
        }

    async def test_with_sample_data(self) -> Dict[str, Any]:
        """
        Test the resume tailoring with sample data.
        Useful for development and testing.
        """
        sample_job_description = """
        We are looking for a Software Engineer Intern to join our team.

        Requirements:
        - Experience with Python, JavaScript, or similar programming languages
        - Familiarity with web development frameworks (React, Angular, or Vue)
        - Understanding of version control systems (Git)
        - Strong problem-solving skills
        - Excellent communication skills

        Preferred:
        - Experience with cloud platforms (AWS, Azure, GCP)
        - Knowledge of databases and SQL
        - Previous internship experience
        - Computer Science degree or related field
        """

        sample_personal_info = {
            "name": "John Doe",
            "email": "john.doe@email.com",
            "phone": "(555) 123-4567",
            "location": "San Francisco, CA",
            "linkedin": "linkedin.com/in/johndoe"
        }

        # Use default resume structure for testing
        master_content = self._get_default_resume_structure()

        logger.info("Testing resume tailoring with sample data")

        try:
            # Tailor content
            tailored_content = await self.llm_service.tailor_resume_content(
                master_content,
                sample_job_description,
                "Software Engineer Intern",
                "Sample Company"
            )

            # Generate PDF
            pdf_path = self.pdf_generator.generate_resume_pdf(
                tailored_content,
                sample_personal_info,
                "Sample_Company",
                "Software_Engineer_Intern"
            )

            return {
                "success": True,
                "pdf_path": pdf_path,
                "tailored_content": tailored_content,
                "test_completed": True
            }

        except Exception as e:
            logger.error(f"Test failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "test_completed": False
            }