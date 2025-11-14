"""
LaTeX Resume Compiler

Compiles optimized resume content using the exact LaTeX template structure
while preserving all formatting, spacing, and styling.

This ensures the output PDF matches the original master resume exactly.
"""

import os
import re
import logging
import tempfile
import subprocess
import requests
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

class LaTeXCompiler:
    """
    Compiles resume content into professional PDFs using the exact LaTeX template.
    Preserves all original formatting while allowing content optimization.
    """

    def __init__(self):
        """Initialize the LaTeX compiler."""
        self.template_path = Path(__file__).parent.parent / "templates" / "master_resume_template.tex"
        self.output_dir = os.path.abspath("output/resumes")
        os.makedirs(self.output_dir, exist_ok=True)

        # Online LaTeX compilation API endpoint
        self.online_api_url = "https://latexonline.cc/compile"
        self.use_online_api = os.getenv("USE_ONLINE_LATEX", "true").lower() == "true"

    def compile_resume(
        self,
        optimized_content: Dict[str, Any],
        company: str,
        position: str
    ) -> str:
        """
        Compile the optimized resume content into a PDF using the LaTeX template.

        Args:
            optimized_content: Resume content optimized for the job
            company: Target company name
            position: Target position title

        Returns:
            URL path to the generated PDF
        """
        try:
            logger.info(f"Compiling LaTeX resume for {company} - {position}")

            # Load the template
            template_content = self._load_template()

            # Replace placeholders with optimized content
            latex_content = self._populate_template(template_content, optimized_content)

            # Try online compilation first (if enabled)
            if self.use_online_api:
                logger.info("Attempting online LaTeX compilation")
                pdf_path = self._compile_online(latex_content, company, position)

                if pdf_path:
                    logger.info(f"Online LaTeX compilation successful: {pdf_path}")
                    return pdf_path
                else:
                    logger.warning("Online compilation failed, trying local compilation")

            # Fallback to local compilation
            pdf_path = self._compile_latex_to_pdf(latex_content, company, position)

            logger.info(f"LaTeX resume compiled successfully: {pdf_path}")
            return pdf_path

        except Exception as e:
            logger.error(f"Failed to compile LaTeX resume: {e}")
            # Final fallback to ReportLab if all LaTeX methods fail
            return self._fallback_to_reportlab(company, position)

    def _load_template(self) -> str:
        """Load the LaTeX template file."""
        try:
            with open(self.template_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"LaTeX template not found: {self.template_path}")

    def _populate_template(self, template: str, content: Dict[str, Any]) -> str:
        """Populate the LaTeX template with optimized content."""
        # Log what we're populating
        logger.info(f"POPULATING TEMPLATE: {len(content.get('featured_projects', []))} featured, {len(content.get('additional_projects', []))} additional, {len(content.get('work_experience', []))} work exp")

        populated = template

        # Replace personal information (flexible for dynamic content)
        personal_info = content.get("personal_info", {})
        populated = populated.replace("{{NAME}}", personal_info.get("name", ""))
        populated = populated.replace("{{LOCATION}}", personal_info.get("location", ""))
        populated = populated.replace("{{PHONE}}", personal_info.get("phone", ""))
        populated = populated.replace("{{EMAIL}}", personal_info.get("email", ""))
        populated = populated.replace("{{WEBSITE}}", personal_info.get("website", "https://yourwebsite.com"))
        populated = populated.replace("{{WEBSITE_DISPLAY}}", personal_info.get("website_display", "yourwebsite.com"))
        populated = populated.replace("{{LINKEDIN}}", personal_info.get("linkedin", "https://linkedin.com/in/yourprofile"))
        populated = populated.replace("{{LINKEDIN_DISPLAY}}", personal_info.get("linkedin_display", "linkedin.com/in/yourprofile"))

        # Replace objective
        populated = populated.replace("{{OBJECTIVE}}", content.get("objective", ""))

        # Replace technical skills (flexible for different skill categories)
        skills = content.get("technical_skills", {})
        populated = populated.replace("{{HARDWARE_SKILLS}}", skills.get("hardware_skills", ""))
        populated = populated.replace("{{SOFTWARE_SKILLS}}", skills.get("software_skills", ""))
        populated = populated.replace("{{AI_SKILLS}}", skills.get("ai_skills", ""))
        populated = populated.replace("{{DESIGN_SKILLS}}", skills.get("design_skills", ""))

        # Replace featured projects
        featured_projects_latex = self._format_projects(content.get("featured_projects", []))
        populated = populated.replace("{{FEATURED_PROJECTS}}", featured_projects_latex)

        # Replace work experience
        work_experience_latex = self._format_work_experience(content.get("work_experience", []))
        populated = populated.replace("{{WORK_EXPERIENCE}}", work_experience_latex)

        # Replace additional projects
        additional_projects_latex = self._format_projects(content.get("additional_projects", []))
        populated = populated.replace("{{ADDITIONAL_PROJECTS}}", additional_projects_latex)

        # Replace education
        education_latex = self._format_education(content.get("education", []))
        populated = populated.replace("{{EDUCATION}}", education_latex)

        return populated

    def _format_projects(self, projects: List[Dict[str, Any]]) -> str:
        """Format projects section in LaTeX."""
        latex_parts = []

        for project in projects:
            title = project["title"]
            subtitle = project["subtitle"]
            achievement = project["achievement"]
            dates = project["dates"]

            # Build project heading
            if achievement:
                heading = f"\\textbf{{{title}}} $|$ \\emph{{{subtitle} $|$ {achievement}}}"
            else:
                heading = f"\\textbf{{{title}}} $|$ \\emph{{{subtitle}}}"

            latex_parts.append(f"      \\resumeProjectHeading")
            latex_parts.append(f"          {{{heading}}}{{{dates}}}")
            latex_parts.append(f"          \\resumeItemListStart")

            # Add bullets
            for bullet in project["bullets"]:
                latex_parts.append(f"            \\resumeItem{{{bullet}}}")

            latex_parts.append(f"          \\resumeItemListEnd")
            latex_parts.append("")  # Empty line between projects

        return "\n".join(latex_parts)

    def _format_work_experience(self, experiences: List[Dict[str, Any]]) -> str:
        """Format work experience section in LaTeX."""
        latex_parts = []

        for experience in experiences:
            title = experience["title"]
            dates = experience["dates"]
            company = experience["company"]
            location = experience["location"]

            latex_parts.append(f"    \\resumeSubheading")
            latex_parts.append(f"      {{{title}}}{{{dates}}}")
            latex_parts.append(f"      {{{company}}}{{{location}}}")
            latex_parts.append(f"      \\resumeItemListStart")

            # Add bullets
            for bullet in experience["bullets"]:
                latex_parts.append(f"        \\resumeItem{{{bullet}}}")

            latex_parts.append(f"      \\resumeItemListEnd")
            latex_parts.append("")  # Empty line between experiences

        return "\n".join(latex_parts)

    def _format_education(self, education_list: List[Dict[str, Any]]) -> str:
        """Format education section in LaTeX."""
        latex_parts = []

        for education in education_list:
            institution = education["institution"]
            location = education["location"]
            degree = education["degree"]
            dates = education["dates"]
            details = education.get("details", [])

            latex_parts.append(f"    \\resumeSubheading")
            latex_parts.append(f"      {{{institution}}}{{{location}}}")
            latex_parts.append(f"      {{{degree}}}{{{dates}}}")

            if details:
                latex_parts.append(f"      \\resumeItemListStart")
                for detail in details:
                    latex_parts.append(f"        \\resumeItem{{{detail}}}")
                latex_parts.append(f"      \\resumeItemListEnd")

            latex_parts.append("")  # Empty line between education entries

        return "\n".join(latex_parts)

    def _compile_online(self, latex_content: str, company: str, position: str) -> Optional[str]:
        """
        Compile LaTeX to PDF using online LaTeX.Online API.

        Args:
            latex_content: The complete LaTeX document
            company: Company name for filename
            position: Position for filename

        Returns:
            URL path to the generated PDF, or None if compilation fails
        """
        try:
            logger.info(f"Compiling LaTeX online for {company} - {position}")

            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_company = re.sub(r'[^\w\s-]', '', company).strip().replace(' ', '_')
            safe_position = re.sub(r'[^\w\s-]', '', position).strip().replace(' ', '_')
            filename = f"{safe_company}_{safe_position}_{timestamp}"

            # Prepare files for upload
            files = {
                'file': (f'{filename}.tex', latex_content.encode('utf-8'), 'text/plain')
            }

            # Send compilation request
            response = requests.post(
                self.online_api_url,
                files=files,
                timeout=30
            )

            if response.status_code == 200:
                # Save PDF to output directory
                pdf_path = os.path.join(self.output_dir, f"{filename}.pdf")

                with open(pdf_path, 'wb') as f:
                    f.write(response.content)

                logger.info(f"Online LaTeX compilation successful: {pdf_path}")

                # Return URL path for download
                relative_to_output = os.path.relpath(pdf_path, self.output_dir)
                url_path = f"/files/resumes/{relative_to_output}"
                return url_path
            else:
                logger.error(f"Online LaTeX compilation failed with status {response.status_code}")
                return None

        except requests.exceptions.Timeout:
            logger.error("Online LaTeX compilation timed out")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Online LaTeX compilation request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Online LaTeX compilation error: {e}")
            return None

    def _compile_latex_to_pdf(self, latex_content: str, company: str, position: str) -> str:
        """Compile LaTeX content to PDF."""
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_company = re.sub(r'[^\w\s-]', '', company).strip().replace(' ', '_')
            safe_position = re.sub(r'[^\w\s-]', '', position).strip().replace(' ', '_')
            filename = f"{safe_company}_{safe_position}_{timestamp}"

            # Create temporary directory for LaTeX compilation
            with tempfile.TemporaryDirectory() as temp_dir:
                latex_file = os.path.join(temp_dir, f"{filename}.tex")

                # Write LaTeX content to file
                with open(latex_file, 'w', encoding='utf-8') as f:
                    f.write(latex_content)

                # Check if pdflatex is available
                try:
                    subprocess.run(['which', 'pdflatex'], check=True, capture_output=True)
                except subprocess.CalledProcessError:
                    logger.warning("pdflatex not found, falling back to ReportLab")
                    return self._fallback_to_reportlab(company, position)

                # Compile LaTeX to PDF (run twice for proper references)
                for i in range(2):
                    result = subprocess.run([
                        'pdflatex',
                        '-interaction=nonstopmode',
                        '-output-directory', temp_dir,
                        latex_file
                    ], capture_output=True, text=True)

                    if result.returncode != 0:
                        logger.error(f"LaTeX compilation failed (attempt {i+1}): {result.stderr}")
                        if i == 1:  # If second attempt fails
                            return self._fallback_to_reportlab(company, position)

                # Move PDF to output directory
                temp_pdf = os.path.join(temp_dir, f"{filename}.pdf")
                final_pdf = os.path.join(self.output_dir, f"{filename}.pdf")

                if os.path.exists(temp_pdf):
                    import shutil
                    shutil.move(temp_pdf, final_pdf)

                    # Return URL path for download
                    relative_to_output = os.path.relpath(final_pdf, self.output_dir)
                    url_path = f"/files/resumes/{relative_to_output}"
                    return url_path
                else:
                    logger.error("PDF file was not generated")
                    return self._fallback_to_reportlab(company, position)

        except Exception as e:
            logger.error(f"LaTeX compilation error: {e}")
            return self._fallback_to_reportlab(company, position)

    def _fallback_to_reportlab(self, company: str, position: str) -> str:
        """Fallback to ReportLab if LaTeX compilation fails."""
        logger.info("Using ReportLab fallback for PDF generation")

        # Import the existing PDF generator
        from .pdf_generator import PDFGenerator

        pdf_gen = PDFGenerator()

        # Create fallback content
        fallback_content = {
            "summary": "LaTeX compilation not available - using fallback PDF generation",
            "experience": [],
            "skills": ["LaTeX compilation requires pdflatex installation"],
            "education": []
        }

        personal_info = {
            "name": "Resume Generated (Fallback)",
            "email": "latex-fallback@example.com",
            "phone": "LaTeX Not Available",
            "location": "Install pdflatex for LaTeX support"
        }

        return pdf_gen.generate_resume_pdf(fallback_content, personal_info, company, position)

    def save_latex_source(self, latex_content: str, company: str, position: str) -> str:
        """Save the LaTeX source file for user download."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_company = re.sub(r'[^\w\s-]', '', company).strip().replace(' ', '_')
            safe_position = re.sub(r'[^\w\s-]', '', position).strip().replace(' ', '_')
            filename = f"{safe_company}_{safe_position}_{timestamp}.tex"

            latex_path = os.path.join(self.output_dir, filename)

            with open(latex_path, 'w', encoding='utf-8') as f:
                f.write(latex_content)

            # Return URL path for download
            relative_to_output = os.path.relpath(latex_path, self.output_dir)
            url_path = f"/files/resumes/{relative_to_output}"
            return url_path

        except Exception as e:
            logger.error(f"Failed to save LaTeX source: {e}")
            return ""