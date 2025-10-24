"""
PDF generation utility for creating professional resumes.
Uses ReportLab for clean, ATS-friendly PDF generation.
"""

import os
import logging
from datetime import datetime
from typing import Dict, List, Any
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER

logger = logging.getLogger(__name__)

class PDFGenerator:
    """
    Generates professional PDF resumes from structured data.
    """

    def __init__(self):
        """Initialize PDF generator with styles."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

        # Ensure output directory exists - use absolute path
        self.output_dir = os.path.abspath("output/resumes")
        os.makedirs(self.output_dir, exist_ok=True)

    def _setup_custom_styles(self):
        """Set up custom paragraph styles for resume."""
        # Header style
        self.styles.add(ParagraphStyle(
            name='ResumeHeader',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=6,
            alignment=TA_CENTER,
            textColor=colors.black
        ))

        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceBefore=12,
            spaceAfter=6,
            textColor=colors.black,
            borderWidth=1,
            borderColor=colors.black,
            borderPadding=3
        ))

        # Job title style
        self.styles.add(ParagraphStyle(
            name='JobTitle',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceBefore=6,
            spaceAfter=2,
            leftIndent=0,
            fontName='Helvetica-Bold'
        ))

        # Company and duration style
        self.styles.add(ParagraphStyle(
            name='CompanyDuration',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceBefore=0,
            spaceAfter=4,
            leftIndent=0,
            textColor=colors.grey
        ))

        # Body text style
        self.styles.add(ParagraphStyle(
            name='ResumeBody',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceBefore=2,
            spaceAfter=6,
            leftIndent=0,
            leading=12
        ))

    def generate_resume_pdf(
        self,
        tailored_content: Dict[str, Any],
        personal_info: Dict[str, str],
        company: str,
        position: str
    ) -> str:
        """
        Generate a professional PDF resume.

        Args:
            tailored_content: Tailored resume content from LLM
            personal_info: Personal information (name, email, phone, etc.)
            company: Target company name
            position: Target position title

        Returns:
            Path to generated PDF file
        """
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{company}_{position}_{timestamp}.pdf".replace(" ", "_")
            filepath = os.path.join(self.output_dir, filename)

            # Create document
            doc = SimpleDocTemplate(
                filepath,
                pagesize=letter,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=0.5*inch,
                bottomMargin=0.5*inch
            )

            # Build story (content elements)
            story = []

            # Add header
            story.extend(self._build_header(personal_info))

            # Add professional summary
            if tailored_content.get('summary'):
                story.extend(self._build_summary_section(tailored_content['summary']))

            # Add experience section
            if tailored_content.get('experiences'):
                story.extend(self._build_experience_section(tailored_content['experiences']))

            # Add projects section
            if tailored_content.get('projects'):
                story.extend(self._build_projects_section(tailored_content['projects']))

            # Add education section (if provided)
            if personal_info.get('education'):
                story.extend(self._build_education_section(personal_info['education']))

            # Add skills section
            if tailored_content.get('skills'):
                story.extend(self._build_skills_section(tailored_content['skills']))

            # Build PDF
            doc.build(story)

            logger.info(f"Resume PDF generated: {filepath}")

            # Return path that matches the /files mount point
            # The /files mount serves the output directory, so we need the path relative to that
            relative_to_output = os.path.relpath(filepath, self.output_dir)
            url_path = f"/files/resumes/{relative_to_output}"
            return url_path

        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            raise

    def _build_header(self, personal_info: Dict[str, str]) -> List:
        """Build the header section with personal information."""
        story = []

        # Name
        name = personal_info.get('name', 'Your Name')
        story.append(Paragraph(name, self.styles['ResumeHeader']))

        # Contact information
        contact_parts = []
        if personal_info.get('email'):
            contact_parts.append(personal_info['email'])
        if personal_info.get('phone'):
            contact_parts.append(personal_info['phone'])
        if personal_info.get('location'):
            contact_parts.append(personal_info['location'])
        if personal_info.get('linkedin'):
            contact_parts.append(personal_info['linkedin'])

        if contact_parts:
            contact_line = " | ".join(contact_parts)
            story.append(Paragraph(contact_line, self.styles['Normal']))

        story.append(Spacer(1, 0.2*inch))
        return story

    def _build_summary_section(self, summary: str) -> List:
        """Build the professional summary section."""
        story = []
        story.append(Paragraph("PROFESSIONAL SUMMARY", self.styles['SectionHeader']))
        story.append(Paragraph(summary, self.styles['ResumeBody']))
        story.append(Spacer(1, 0.1*inch))
        return story

    def _build_experience_section(self, experiences: List[Dict]) -> List:
        """Build the experience section."""
        story = []
        story.append(Paragraph("EXPERIENCE", self.styles['SectionHeader']))

        for exp in experiences:
            # Skip experiences with low relevance scores
            if exp.get('relevance_score', 1.0) < 0.3:
                continue

            # Job title
            title = exp.get('title', 'Job Title')
            story.append(Paragraph(title, self.styles['JobTitle']))

            # Company and duration
            company = exp.get('company', 'Company')
            duration = exp.get('duration', 'Duration')
            company_line = f"{company} | {duration}"
            story.append(Paragraph(company_line, self.styles['CompanyDuration']))

            # Description
            description = exp.get('description', '')
            if description:
                # Split into bullet points if needed
                if isinstance(description, list):
                    for bullet in description:
                        story.append(Paragraph(f"• {bullet}", self.styles['ResumeBody']))
                else:
                    # Convert to bullet points if it's a paragraph
                    bullets = self._convert_to_bullets(description)
                    for bullet in bullets:
                        story.append(Paragraph(f"• {bullet}", self.styles['ResumeBody']))

            story.append(Spacer(1, 0.1*inch))

        return story

    def _build_projects_section(self, projects: List[Dict]) -> List:
        """Build the projects section."""
        story = []
        story.append(Paragraph("PROJECTS", self.styles['SectionHeader']))

        for project in projects:
            # Skip projects with low relevance scores
            if project.get('relevance_score', 1.0) < 0.3:
                continue

            # Project name
            name = project.get('name', 'Project Name')
            story.append(Paragraph(name, self.styles['JobTitle']))

            # Technologies
            technologies = project.get('technologies', [])
            if technologies:
                tech_line = f"Technologies: {', '.join(technologies)}"
                story.append(Paragraph(tech_line, self.styles['CompanyDuration']))

            # Description
            description = project.get('description', '')
            if description:
                bullets = self._convert_to_bullets(description)
                for bullet in bullets:
                    story.append(Paragraph(f"• {bullet}", self.styles['ResumeBody']))

            story.append(Spacer(1, 0.1*inch))

        return story

    def _build_education_section(self, education: List[Dict]) -> List:
        """Build the education section."""
        story = []
        story.append(Paragraph("EDUCATION", self.styles['SectionHeader']))

        for edu in education:
            # Degree and school
            degree = edu.get('degree', 'Degree')
            school = edu.get('school', 'School')
            graduation = edu.get('graduation', '')

            education_line = f"{degree}, {school}"
            if graduation:
                education_line += f" | {graduation}"

            story.append(Paragraph(education_line, self.styles['ResumeBody']))

            # GPA if provided and good
            gpa = edu.get('gpa')
            if gpa and float(gpa) >= 3.5:
                story.append(Paragraph(f"GPA: {gpa}", self.styles['CompanyDuration']))

        story.append(Spacer(1, 0.1*inch))
        return story

    def _build_skills_section(self, skills: Dict[str, List[str]]) -> List:
        """Build the skills section."""
        story = []
        story.append(Paragraph("TECHNICAL SKILLS", self.styles['SectionHeader']))

        # Technical skills
        technical = skills.get('technical', [])
        if technical:
            skills_text = ", ".join(technical)
            story.append(Paragraph(f"<b>Technical:</b> {skills_text}", self.styles['ResumeBody']))

        # Additional relevant keywords
        keywords = skills.get('relevant_keywords', [])
        if keywords:
            keywords_text = ", ".join(keywords)
            story.append(Paragraph(f"<b>Relevant:</b> {keywords_text}", self.styles['ResumeBody']))

        return story

    def _convert_to_bullets(self, text: str) -> List[str]:
        """Convert paragraph text to bullet points."""
        # Simple conversion - split by periods and clean up
        sentences = [s.strip() for s in text.split('.') if s.strip()]

        # If we have multiple sentences, use them as bullets
        if len(sentences) > 1:
            return sentences[:3]  # Limit to 3 bullets for space
        else:
            # If it's one long sentence, return as is
            return [text]

    def get_resume_size_estimate(self, content: Dict[str, Any]) -> float:
        """
        Estimate the size of the resume in pages.

        Args:
            content: Resume content dictionary

        Returns:
            Estimated number of pages
        """
        # Rough estimation based on content
        lines = 0

        # Header: ~3 lines
        lines += 3

        # Summary: ~2-3 lines
        if content.get('summary'):
            lines += 3

        # Experience: ~4 lines per job
        experiences = content.get('experiences', [])
        relevant_exp = [e for e in experiences if e.get('relevance_score', 1.0) >= 0.3]
        lines += len(relevant_exp) * 4

        # Projects: ~3 lines per project
        projects = content.get('projects', [])
        relevant_proj = [p for p in projects if p.get('relevance_score', 1.0) >= 0.3]
        lines += len(relevant_proj) * 3

        # Education: ~2 lines
        lines += 2

        # Skills: ~2 lines
        lines += 2

        # Estimate ~50 lines per page with proper spacing
        estimated_pages = lines / 50.0

        return estimated_pages