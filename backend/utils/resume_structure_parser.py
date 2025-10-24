"""
Resume Structure Parser

Extracts the exact structure from a master resume to ensure IDENTICAL
formatting and organization is preserved during keyword optimization.

This implements the user's core requirement: maintain IDENTICAL structure
while only replacing keywords and descriptions.
"""

import os
import re
import logging
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import PyPDF2

logger = logging.getLogger(__name__)

class ResumeStructureParser:
    """
    Parses master resume structure to enable identical structure preservation.

    This class extracts the exact organization, formatting, and content structure
    from a master resume so that the LaTeX generator can recreate it identically
    while only optimizing keywords for ATS systems.
    """

    def __init__(self):
        """Initialize the resume structure parser."""
        self.section_patterns = {
            'summary': r'(summary|profile|objective|about)',
            'experience': r'(experience|work|employment|professional)',
            'projects': r'(projects|portfolio|work samples)',
            'skills': r'(skills|technical|technologies|competencies)',
            'education': r'(education|academic|degrees|schooling)',
            'certifications': r'(certifications|certificates|credentials)',
            'awards': r'(awards|honors|achievements|recognition)'
        }

    def parse_resume_structure(self, resume_file_path: str) -> Dict[str, Any]:
        """
        Parse a resume file and extract its complete structure.

        Args:
            resume_file_path: Path to the master resume file

        Returns:
            Dictionary containing the complete resume structure that can be
            used to generate an identical copy with keyword optimization
        """
        try:
            logger.info(f"Parsing resume structure from: {resume_file_path}")

            if not os.path.exists(resume_file_path):
                raise FileNotFoundError(f"Resume file not found: {resume_file_path}")

            # Extract text content
            resume_text = self._extract_text_from_file(resume_file_path)

            # Parse structure
            structure = self._parse_text_structure(resume_text)

            logger.info(f"Successfully parsed resume structure with {len(structure.get('sections', []))} sections")
            return structure

        except Exception as e:
            logger.error(f"Failed to parse resume structure: {e}")
            raise

    def _extract_text_from_file(self, file_path: str) -> str:
        """Extract text content from resume file."""
        file_extension = Path(file_path).suffix.lower()

        if file_extension == '.pdf':
            return self._extract_from_pdf(file_path)
        elif file_extension in ['.txt', '.md']:
            return self._extract_from_text(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")

    def _extract_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file."""
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {e}")
            raise

    def _extract_from_text(self, text_path: str) -> str:
        """Extract text from text file."""
        try:
            with open(text_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Failed to extract text from file: {e}")
            raise

    def _parse_text_structure(self, text: str) -> Dict[str, Any]:
        """
        Parse the text content to extract resume structure.

        This function identifies sections, their order, content, and formatting
        to enable identical reproduction.
        """
        # Clean and normalize text
        cleaned_text = self._clean_text(text)
        lines = cleaned_text.split('\n')

        # Extract personal information (header)
        personal_info = self._extract_personal_info(lines)

        # Identify and parse sections
        sections = self._identify_sections(lines)

        # Parse each section's content
        parsed_sections = []
        for section in sections:
            parsed_section = self._parse_section_content(section, lines)
            parsed_sections.append(parsed_section)

        return {
            "personal_info": personal_info,
            "sections": parsed_sections,
            "original_text": text,
            "structure_metadata": {
                "total_sections": len(parsed_sections),
                "section_order": [s.get("type", "unknown") for s in parsed_sections],
                "formatting_style": "professional",
                "preserve_exact_structure": True
            }
        }

    def _clean_text(self, text: str) -> str:
        """Clean text while preserving structure indicators."""
        # Remove excessive whitespace while preserving line breaks
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()

    def _extract_personal_info(self, lines: List[str]) -> Dict[str, str]:
        """Extract personal information from the header of the resume."""
        personal_info = {
            "name": "",
            "email": "",
            "phone": "",
            "location": "",
            "linkedin": "",
            "portfolio": ""
        }

        # Typically personal info is in the first few lines
        header_lines = lines[:10]

        for line in header_lines:
            line = line.strip()
            if not line:
                continue

            # Extract email
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', line)
            if email_match:
                personal_info["email"] = email_match.group()

            # Extract phone
            phone_match = re.search(r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})', line)
            if phone_match:
                personal_info["phone"] = phone_match.group()

            # Extract LinkedIn
            if 'linkedin' in line.lower() or 'in/' in line:
                personal_info["linkedin"] = line

            # Extract portfolio/website
            if 'portfolio' in line.lower() or 'github' in line.lower() or 'website' in line.lower():
                personal_info["portfolio"] = line

            # First substantial line is likely the name
            if not personal_info["name"] and len(line) > 3 and not any(char in line for char in '@.'):
                # Check if it looks like a name (proper capitalization, reasonable length)
                if re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+', line):
                    personal_info["name"] = line

        return personal_info

    def _identify_sections(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Identify resume sections and their boundaries."""
        sections = []
        current_section = None

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            # Check if this line is a section header
            section_type = self._identify_section_type(line)
            if section_type:
                # Save previous section if exists
                if current_section:
                    current_section["end_line"] = i - 1
                    sections.append(current_section)

                # Start new section
                current_section = {
                    "type": section_type,
                    "title": line,
                    "start_line": i,
                    "end_line": None
                }

        # Add the last section
        if current_section:
            current_section["end_line"] = len(lines) - 1
            sections.append(current_section)

        return sections

    def _identify_section_type(self, line: str) -> Optional[str]:
        """Identify if a line is a section header and what type."""
        line_lower = line.lower()

        # Remove common formatting characters
        clean_line = re.sub(r'[^a-zA-Z\s]', '', line_lower).strip()

        for section_type, pattern in self.section_patterns.items():
            if re.search(pattern, clean_line):
                return section_type

        # Check for common section header formatting
        if len(line) < 50 and (line.isupper() or line.istitle()):
            # Might be a custom section
            return "custom"

        return None

    def _parse_section_content(self, section: Dict[str, Any], lines: List[str]) -> Dict[str, Any]:
        """Parse the content within a section."""
        section_lines = lines[section["start_line"]:section["end_line"] + 1]
        section_type = section["type"]

        parsed_section = {
            "type": section_type,
            "title": section["title"],
            "content": []
        }

        if section_type == "experience":
            parsed_section["content"] = self._parse_experience_content(section_lines)
        elif section_type == "projects":
            parsed_section["content"] = self._parse_projects_content(section_lines)
        elif section_type == "skills":
            parsed_section["content"] = self._parse_skills_content(section_lines)
        elif section_type == "education":
            parsed_section["content"] = self._parse_education_content(section_lines)
        elif section_type == "summary":
            parsed_section["content"] = self._parse_summary_content(section_lines)
        else:
            # Generic section parsing
            parsed_section["content"] = self._parse_generic_content(section_lines)

        return parsed_section

    def _parse_experience_content(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Parse experience section content."""
        experiences = []
        current_exp = None

        for line in lines[1:]:  # Skip section header
            line = line.strip()
            if not line:
                continue

            # Check if this is a new job entry (company/title line)
            if self._is_job_header(line):
                if current_exp:
                    experiences.append(current_exp)

                current_exp = self._parse_job_header(line)
                current_exp["bullets"] = []
            elif current_exp and line.startswith('•') or line.startswith('-'):
                # This is a bullet point
                bullet = line.lstrip('•-').strip()
                current_exp["bullets"].append(bullet)
            elif current_exp and not self._is_job_header(line):
                # Additional info for current job
                if "description" not in current_exp:
                    current_exp["description"] = line
                else:
                    current_exp["description"] += " " + line

        if current_exp:
            experiences.append(current_exp)

        return experiences

    def _parse_projects_content(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Parse projects section content."""
        projects = []
        current_project = None

        for line in lines[1:]:  # Skip section header
            line = line.strip()
            if not line:
                continue

            # Check if this is a new project entry
            if self._is_project_header(line):
                if current_project:
                    projects.append(current_project)

                current_project = {
                    "name": line,
                    "technologies": "",
                    "description": ""
                }
            elif current_project:
                # Add to project description
                if not current_project["description"]:
                    current_project["description"] = line
                else:
                    current_project["description"] += " " + line

        if current_project:
            projects.append(current_project)

        return projects

    def _parse_skills_content(self, lines: List[str]) -> List[str]:
        """Parse skills section content."""
        skills = []
        for line in lines[1:]:  # Skip section header
            line = line.strip()
            if not line:
                continue

            # Split by common separators
            line_skills = re.split(r'[,|•\-]', line)
            for skill in line_skills:
                skill = skill.strip()
                if skill and len(skill) > 1:
                    skills.append(skill)

        return skills

    def _parse_education_content(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Parse education section content."""
        education = []
        current_edu = None

        for line in lines[1:]:  # Skip section header
            line = line.strip()
            if not line:
                continue

            # Simple education parsing
            if not current_edu:
                current_edu = {
                    "degree": line,
                    "school": "",
                    "graduation": "",
                    "details": ""
                }
            else:
                if not current_edu["school"]:
                    current_edu["school"] = line
                else:
                    current_edu["details"] += " " + line

        if current_edu:
            education.append(current_edu)

        return education

    def _parse_summary_content(self, lines: List[str]) -> str:
        """Parse summary section content."""
        summary_lines = []
        for line in lines[1:]:  # Skip section header
            line = line.strip()
            if line:
                summary_lines.append(line)

        return " ".join(summary_lines)

    def _parse_generic_content(self, lines: List[str]) -> List[str]:
        """Parse generic section content."""
        content = []
        for line in lines[1:]:  # Skip section header
            line = line.strip()
            if line:
                content.append(line)

        return content

    def _is_job_header(self, line: str) -> bool:
        """Check if a line is a job header (title, company, dates)."""
        # Look for patterns indicating job headers
        patterns = [
            r'[A-Z][a-z]+ [A-Z][a-z]+ \| [A-Z]',  # Title | Company
            r'[A-Z][a-z]+ at [A-Z]',  # Title at Company
            r'[A-Z][a-z]+ - [A-Z]',  # Title - Company
            r'\d{4}\s*-\s*\d{4}',  # Years
            r'[A-Z][a-z]+ \d{4}'  # Month Year
        ]

        for pattern in patterns:
            if re.search(pattern, line):
                return True

        return False

    def _is_project_header(self, line: str) -> bool:
        """Check if a line is a project header."""
        # Project headers are typically short, descriptive lines
        return len(line) < 80 and not line.startswith('•') and not line.startswith('-')

    def _parse_job_header(self, line: str) -> Dict[str, str]:
        """Parse job header line to extract title, company, duration, etc."""
        job_info = {
            "title": "",
            "company": "",
            "duration": "",
            "location": ""
        }

        # Try to parse different formats
        if ' | ' in line:
            parts = line.split(' | ')
            job_info["title"] = parts[0].strip()
            if len(parts) > 1:
                job_info["company"] = parts[1].strip()
        elif ' at ' in line:
            parts = line.split(' at ')
            job_info["title"] = parts[0].strip()
            if len(parts) > 1:
                job_info["company"] = parts[1].strip()
        elif ' - ' in line:
            parts = line.split(' - ')
            job_info["title"] = parts[0].strip()
            if len(parts) > 1:
                job_info["company"] = parts[1].strip()
        else:
            job_info["title"] = line

        return job_info