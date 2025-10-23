"""
LLM service for job application automation.
Handles OpenAI integration with proper error handling and security.
"""

import os
import logging
import json
from typing import Dict, List, Optional, Any
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class LLMService:
    """
    Service for interacting with Large Language Models (OpenAI GPT).
    """

    def __init__(self):
        """Initialize the LLM service with API key from environment."""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")

        # Initialize OpenAI client with proper configuration
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-5-mini"  # Optimized for reasoning and structured tasks

        logger.info("LLM service initialized successfully")

    async def tailor_resume_content(
        self,
        resume_sections: Dict[str, Any],
        job_description: str,
        job_title: str,
        company: str
    ) -> Dict[str, Any]:
        """
        Tailor resume content for a specific job posting.

        Args:
            resume_sections: Parsed resume sections
            job_description: Target job description
            job_title: Target job title
            company: Target company name

        Returns:
            Tailored resume content with relevance scores
        """
        try:
            prompt = self._build_tailoring_prompt(
                resume_sections, job_description, job_title, company
            )

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert resume tailoring assistant. Your job is to optimize resumes for specific job postings while maintaining truthfulness."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent output
                max_tokens=2000
            )

            tailored_content = response.choices[0].message.content

            # Parse the response and structure it
            return self._parse_tailored_response(tailored_content)

        except Exception as e:
            logger.error(f"Error tailoring resume content: {e}")
            # Return original content as fallback
            return resume_sections

    def _build_tailoring_prompt(
        self,
        resume_sections: Dict[str, Any],
        job_description: str,
        job_title: str,
        company: str
    ) -> str:
        """Build the prompt for resume tailoring."""

        return f"""
        Please tailor this resume for the following job:

        COMPANY: {company}
        JOB TITLE: {job_title}

        JOB DESCRIPTION:
        {job_description}

        CURRENT RESUME SECTIONS:
        {self._format_resume_sections(resume_sections)}

        INSTRUCTIONS:
        1. Analyze which experiences/projects are most relevant (score 0.0-1.0)
        2. Remove or deprioritize experiences with relevance < 0.3
        3. Rewrite descriptions to emphasize skills mentioned in job posting
        4. Keep all information truthful - only emphasize, don't fabricate
        5. Ensure the resume fits on 1 page when printed
        6. Maintain professional formatting and structure

        Please respond in this exact JSON format:
        {{
            "experiences": [
                {{
                    "title": "Job Title",
                    "company": "Company Name",
                    "duration": "Start - End",
                    "description": "Tailored description emphasizing relevant skills",
                    "relevance_score": 0.8
                }}
            ],
            "projects": [
                {{
                    "name": "Project Name",
                    "description": "Tailored project description",
                    "technologies": ["tech1", "tech2"],
                    "relevance_score": 0.9
                }}
            ],
            "skills": {{
                "technical": ["skill1", "skill2"],
                "relevant_keywords": ["keyword1", "keyword2"]
            }},
            "summary": "Tailored professional summary",
            "tailoring_notes": "Brief explanation of changes made"
        }}
        """

    def _format_resume_sections(self, sections: Dict[str, Any]) -> str:
        """Format resume sections for the prompt."""
        formatted = ""
        for section_name, content in sections.items():
            formatted += f"\n{section_name.upper()}:\n{content}\n"
        return formatted

    def _parse_tailored_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response into structured data."""
        try:
            import json
            # Try to extract JSON from the response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1

            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                logger.warning("Could not parse JSON from LLM response")
                return {"error": "Could not parse response"}

        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            return {"error": "Invalid JSON response"}

    async def generate_cover_letter(
        self,
        job_description: str,
        job_title: str,
        company: str,
        resume_summary: str
    ) -> str:
        """
        Generate a tailored cover letter.

        Args:
            job_description: Target job description
            job_title: Target job title
            company: Target company name
            resume_summary: Summary of candidate's background

        Returns:
            Generated cover letter text
        """
        try:
            prompt = f"""
            Write a professional cover letter for this job application:

            COMPANY: {company}
            JOB TITLE: {job_title}

            JOB DESCRIPTION:
            {job_description}

            CANDIDATE BACKGROUND:
            {resume_summary}

            REQUIREMENTS:
            - Professional and engaging tone
            - 3-4 paragraphs maximum
            - Highlight relevant experience and skills
            - Show enthusiasm for the role and company
            - Keep under 300 words
            - No generic templates - make it specific to this role
            """

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional career counselor specializing in writing compelling cover letters."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4,
                max_tokens=400
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Error generating cover letter: {e}")
            return "Error generating cover letter. Please create manually."

    def analyze_job_relevance(
        self,
        resume_text: str,
        job_description: str
    ) -> float:
        """
        Analyze how relevant a job is to the candidate's background.

        Args:
            resume_text: Candidate's resume text
            job_description: Job posting description

        Returns:
            Relevance score from 0.0 to 1.0
        """
        try:
            prompt = f"""
            Analyze how well this candidate's background matches this job posting.

            CANDIDATE RESUME:
            {resume_text}

            JOB DESCRIPTION:
            {job_description}

            Rate the match on a scale of 0.0 to 1.0 where:
            - 1.0 = Perfect match, candidate exceeds requirements
            - 0.7-0.9 = Strong match, candidate meets most requirements
            - 0.4-0.6 = Moderate match, some relevant experience
            - 0.0-0.3 = Poor match, major gaps in requirements

            Consider:
            - Required vs preferred skills
            - Experience level requirements
            - Industry/domain fit
            - Education requirements

            Respond with just the numeric score (e.g., 0.75)
            """

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=10
            )

            score_text = response.choices[0].message.content.strip()
            try:
                return float(score_text)
            except ValueError:
                logger.warning(f"Could not parse relevance score: {score_text}")
                return 0.5  # Default moderate score

        except Exception as e:
            logger.error(f"Error analyzing job relevance: {e}")
            return 0.5  # Default moderate score