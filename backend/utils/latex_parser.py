"""
LaTeX Resume Parser

Parses LaTeX resume files (.tex) to extract structured content while
preserving exact formatting and LaTeX commands.

This allows the system to work with ANY resume that has LaTeX source,
not just hardcoded templates.
"""

import os
import re
import logging
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

class LaTeXParser:
    """
    Parses LaTeX resume files to extract structured content.

    Supports common resume templates like:
    - Overleaf templates
    - ModernCV
    - Custom templates with standard sections
    """

    def __init__(self):
        """Initialize the LaTeX parser."""
        # Common section headers in LaTeX resumes
        self.section_patterns = [
            (r'\\section\{([^}]+)\}', 'section'),
            (r'\\subsection\{([^}]+)\}', 'subsection'),
            (r'\\section\*\{([^}]+)\}', 'section_unnumbered'),
        ]

        # Personal info patterns
        self.personal_info_patterns = {
            'name': [
                r'\\name\{([^}]+)\}',
                r'\\textbf\{\\Huge\\scshape\s+([^}]+)\}',
                r'\\textbf\{\\Huge\s+([^}]+)\}',
            ],
            'email': [
                r'\\href\{mailto:([^}]+)\}',
                r'mailto:([^}\s]+)',
                r'\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})\b',
            ],
            'phone': [
                r'\\phone\{([^}]+)\}',
                r'(\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4})',
            ],
            'location': [
                r'\\address\{([^}]+)\}',
                r'\\location\{([^}]+)\}',
            ],
            'linkedin': [
                r'\\href\{(https?://(?:www\.)?linkedin\.com[^}]+)\}',
                r'(linkedin\.com/in/[^\s}]+)',
            ],
            'website': [
                r'\\href\{(https?://[^}]+)\}\{\\underline\{([^}]+)\}\}',
                r'\\url\{([^}]+)\}',
            ],
        }

    def parse_latex_file(self, latex_file_path: str) -> Dict[str, Any]:
        """
        Parse a LaTeX resume file and extract structured content.

        Args:
            latex_file_path: Path to the .tex file

        Returns:
            Dictionary containing structured resume data
        """
        try:
            logger.info(f"Parsing LaTeX file: {latex_file_path}")

            if not os.path.exists(latex_file_path):
                raise FileNotFoundError(f"LaTeX file not found: {latex_file_path}")

            # Read the LaTeX file
            with open(latex_file_path, 'r', encoding='utf-8') as f:
                latex_content = f.read()

            # Extract personal information
            personal_info = self._extract_personal_info(latex_content)

            # Extract document structure
            sections = self._extract_sections(latex_content)

            # Parse each section
            structured_data = {
                "personal_info": personal_info,
                "objective": "",
                "technical_skills": {},
                "featured_projects": [],
                "work_experience": [],
                "additional_projects": [],
                "education": [],
                "raw_latex": latex_content,  # Store original for reference
            }

            # Process sections and populate structured data
            for section in sections:
                section_name = section['name'].lower()
                section_content = section['content']

                if any(keyword in section_name for keyword in ['objective', 'summary', 'profile', 'about']):
                    structured_data["objective"] = self._clean_latex_text(section_content)

                elif any(keyword in section_name for keyword in ['skill', 'technical', 'competenc']):
                    structured_data["technical_skills"] = self._parse_skills_section(section_content)

                elif any(keyword in section_name for keyword in ['project']):
                    projects = self._parse_projects_section(section_content)
                    # Split into featured and additional (first 4 as featured)
                    structured_data["featured_projects"] = projects[:4]
                    structured_data["additional_projects"] = projects[4:]

                elif any(keyword in section_name for keyword in ['experience', 'work', 'employment']):
                    structured_data["work_experience"] = self._parse_experience_section(section_content)

                elif any(keyword in section_name for keyword in ['education', 'academic']):
                    structured_data["education"] = self._parse_education_section(section_content)

            logger.info(f"Successfully parsed LaTeX file with {len(sections)} sections")
            return structured_data

        except Exception as e:
            logger.error(f"Failed to parse LaTeX file: {e}")
            raise

    def _extract_personal_info(self, latex_content: str) -> Dict[str, str]:
        """Extract personal information from LaTeX content."""
        personal_info = {
            "name": "",
            "email": "",
            "phone": "",
            "location": "",
            "linkedin": "",
            "linkedin_display": "",
            "website": "",
            "website_display": "",
        }

        for field, patterns in self.personal_info_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, latex_content, re.MULTILINE | re.IGNORECASE)
                if match:
                    if field == 'website' and len(match.groups()) > 1:
                        personal_info['website'] = match.group(1)
                        personal_info['website_display'] = match.group(2)
                    elif field == 'linkedin':
                        url = match.group(1)
                        personal_info['linkedin'] = url if url.startswith('http') else f'https://{url}'
                        personal_info['linkedin_display'] = re.sub(r'https?://(www\.)?', '', url)
                    else:
                        personal_info[field] = match.group(1).strip()
                    break

        return personal_info

    def _extract_sections(self, latex_content: str) -> List[Dict[str, Any]]:
        """Extract section structure from LaTeX content."""
        sections = []

        # Find all section commands
        for pattern, section_type in self.section_patterns:
            matches = re.finditer(pattern, latex_content)
            for match in matches:
                section_name = match.group(1)
                section_start = match.end()

                # Find where this section ends (next section or end of document)
                next_section = re.search(r'\\section', latex_content[section_start:])
                if next_section:
                    section_end = section_start + next_section.start()
                else:
                    # Look for end of document
                    end_doc = latex_content.find(r'\end{document}', section_start)
                    section_end = end_doc if end_doc != -1 else len(latex_content)

                section_content = latex_content[section_start:section_end].strip()

                sections.append({
                    "name": section_name,
                    "type": section_type,
                    "content": section_content,
                    "start": section_start,
                    "end": section_end,
                })

        # Sort by position in document
        sections.sort(key=lambda x: x['start'])

        return sections

    def _parse_skills_section(self, content: str) -> Dict[str, str]:
        """Parse technical skills section."""
        skills = {}

        # Look for itemize lists or skill categories
        # Pattern 1: \item \textbf{Category}: skills list
        category_pattern = r'\\item\s+\\textbf\{([^}]+)\}\s*:\s*([^\n\\]+)'
        matches = re.finditer(category_pattern, content)

        for match in matches:
            category = match.group(1).strip()
            skills_list = match.group(2).strip()
            # Convert category to key format (e.g., "Hardware & Embedded" -> "hardware_skills")
            key = re.sub(r'[^a-z0-9]+', '_', category.lower()).strip('_') + '_skills'
            skills[key] = skills_list

        # If no categories found, treat as single skills list
        if not skills:
            skills["general_skills"] = self._clean_latex_text(content)

        return skills

    def _parse_projects_section(self, content: str) -> List[Dict[str, Any]]:
        """Parse projects section."""
        projects = []

        # Look for \resumeProjectHeading or similar commands
        project_pattern = r'\\resumeProjectHeading\s*\{([^}]+)\}\{([^}]+)\}'
        project_matches = re.finditer(project_pattern, content)

        for match in project_matches:
            title_line = match.group(1)
            dates = match.group(2).strip()

            # Parse title line (might have multiple parts separated by |)
            title_parts = re.split(r'\s*\$?\|?\$?\s*', title_line)
            title_parts = [self._clean_latex_text(part) for part in title_parts if part.strip()]

            project = {
                "title": title_parts[0] if len(title_parts) > 0 else "",
                "subtitle": title_parts[1] if len(title_parts) > 1 else "",
                "achievement": title_parts[2] if len(title_parts) > 2 else "",
                "dates": self._clean_latex_text(dates),
                "bullets": []
            }

            # Find bullets following this project heading
            bullets_start = match.end()
            bullets_end = content.find(r'\resumeProjectHeading', bullets_start)
            if bullets_end == -1:
                bullets_end = len(content)

            bullets_content = content[bullets_start:bullets_end]
            project["bullets"] = self._extract_bullets(bullets_content)

            projects.append(project)

        return projects

    def _parse_experience_section(self, content: str) -> List[Dict[str, Any]]:
        """Parse work experience section."""
        experiences = []

        # Look for \resumeSubheading command
        exp_pattern = r'\\resumeSubheading\s*\{([^}]+)\}\{([^}]+)\}\s*\{([^}]+)\}\{([^}]+)\}'
        exp_matches = re.finditer(exp_pattern, content)

        for match in exp_matches:
            experience = {
                "title": self._clean_latex_text(match.group(1)),
                "dates": self._clean_latex_text(match.group(2)),
                "company": self._clean_latex_text(match.group(3)),
                "location": self._clean_latex_text(match.group(4)),
                "bullets": []
            }

            # Find bullets following this experience heading
            bullets_start = match.end()
            bullets_end = content.find(r'\resumeSubheading', bullets_start)
            if bullets_end == -1:
                bullets_end = len(content)

            bullets_content = content[bullets_start:bullets_end]
            experience["bullets"] = self._extract_bullets(bullets_content)

            experiences.append(experience)

        return experiences

    def _parse_education_section(self, content: str) -> List[Dict[str, Any]]:
        """Parse education section."""
        education = []

        # Look for \resumeSubheading or similar patterns
        edu_pattern = r'\\resumeSubheading\s*\{([^}]+)\}\{([^}]+)\}\s*\{([^}]+)\}\{([^}]+)\}'
        edu_matches = re.finditer(edu_pattern, content)

        for match in edu_matches:
            edu_entry = {
                "institution": self._clean_latex_text(match.group(1)),
                "location": self._clean_latex_text(match.group(2)),
                "degree": self._clean_latex_text(match.group(3)),
                "dates": self._clean_latex_text(match.group(4)),
                "details": []
            }

            # Find any additional details (bullets)
            details_start = match.end()
            details_end = content.find(r'\resumeSubheading', details_start)
            if details_end == -1:
                details_end = len(content)

            details_content = content[details_start:details_end]
            edu_entry["details"] = self._extract_bullets(details_content)

            education.append(edu_entry)

        return education

    def _extract_bullets(self, content: str) -> List[str]:
        """Extract bullet points from content."""
        bullets = []

        # Look for \resumeItem commands
        bullet_pattern = r'\\resumeItem\{([^}]+)\}'
        matches = re.finditer(bullet_pattern, content)

        for match in matches:
            bullet_text = match.group(1).strip()
            bullets.append(bullet_text)

        # If no \resumeItem found, look for plain \item
        if not bullets:
            item_pattern = r'\\item\s+([^\n\\]+)'
            matches = re.finditer(item_pattern, content)
            for match in matches:
                bullet_text = match.group(1).strip()
                bullets.append(bullet_text)

        return bullets

    def _clean_latex_text(self, text: str) -> str:
        """
        Clean LaTeX text but preserve LaTeX commands.

        This is important - we want to keep LaTeX formatting commands
        like \\textbf, $\\bullet$, etc. for accurate rendering.
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        # Remove comments
        text = re.sub(r'%.*$', '', text, flags=re.MULTILINE)

        return text
