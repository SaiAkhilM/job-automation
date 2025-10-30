"""
LaTeX to HTML Resume Renderer

Converts resume content from LaTeX structure to HTML that visually matches
the compiled PDF appearance. Enables visual editing in a Google Docs-style interface.
"""

import logging
from typing import Dict, Any, List
from html import escape

logger = logging.getLogger(__name__)

class LaTeXToHTMLRenderer:
    """
    Renders resume content as HTML that looks identical to LaTeX PDF output.
    """

    def __init__(self):
        """Initialize the HTML renderer."""
        self.css_styles = self._get_css_styles()

    def _clean_latex(self, text: str) -> str:
        """
        Strip LaTeX syntax from text and convert to plain text.

        Args:
            text: Text potentially containing LaTeX syntax

        Returns:
            Clean plain text without LaTeX commands
        """
        if not text:
            return ""

        import re

        # Replace LaTeX commands with their plain text equivalents
        # Dollar sign bullets
        text = re.sub(r'\$\\bullet\$', '•', text)

        # Tilde (approximately)
        text = re.sub(r'\$\\sim\$', '~', text)

        # Bold text - extract content from \textbf{...}
        text = re.sub(r'\\textbf\{([^}]+)\}', r'\1', text)

        # Italic text - extract content from \textit{...}
        text = re.sub(r'\\textit\{([^}]+)\}', r'\1', text)

        # Escaped ampersands
        text = text.replace('\\&', '&')

        # Remove any remaining dollar signs (math mode)
        text = text.replace('$', '')

        # Remove any remaining backslashes (except in URLs)
        # Be careful not to break URLs
        text = re.sub(r'\\(?![a-zA-Z])', '', text)  # Remove standalone backslashes
        text = re.sub(r'\\([^a-zA-Z])', r'\1', text)  # Remove backslash before non-letters

        # Clean up any remaining LaTeX commands we might have missed
        text = re.sub(r'\\[a-zA-Z]+\{([^}]+)\}', r'\1', text)  # Generic command removal
        text = re.sub(r'\\[a-zA-Z]+', '', text)  # Remove commands without braces

        return text.strip()

    def _highlight_if_changed(self, new_text: str, original_text: str) -> str:
        """
        Wrap text in highlighting span if it differs from original.

        Args:
            new_text: The new/tailored text
            original_text: The original text to compare against

        Returns:
            HTML with highlighting if changed, otherwise plain text
        """
        if not self.highlight_changes:
            return new_text

        # Clean both texts for comparison
        new_clean = self._clean_latex(new_text).strip()
        orig_clean = self._clean_latex(original_text).strip()

        # If different, wrap in highlight span
        if new_clean != orig_clean and new_clean and orig_clean:
            return f'<span class="highlight-change">{new_text}</span>'

        return new_text

    def _render_position_badges(self, section: str, item_id: str) -> str:
        """
        Render position badges showing order changes.

        Args:
            section: Section name (featured_projects, work_experience, additional_projects)
            item_id: Unique identifier for the item

        Returns:
            HTML for position badges
        """
        if not self.position_map or section not in self.position_map:
            return ""

        position_info = self.position_map.get(section, {}).get(item_id)
        if not position_info:
            return ""

        before_pos = position_info.get("before")
        after_pos = position_info.get("after")

        if self.is_tailored:
            # Tailored version: show before (orange) and after (green) badges
            return f'''<div class="position-badges">
                <span class="position-badge badge-before" title="Original position">#{before_pos}</span>
                <span class="position-badge badge-after" title="Current position">#{after_pos}</span>
            </div>'''
        else:
            # Original version: show single badge
            return f'''<div class="position-badges">
                <span class="position-badge badge-single">#{before_pos}</span>
            </div>'''

    def render_resume_to_html(self, content: Dict[str, Any], editable: bool = False, original_content: Dict[str, Any] = None, position_map: Dict[str, Dict[str, Dict[str, int]]] = None) -> str:
        """
        Convert resume content dictionary to HTML.

        Args:
            content: Resume content dictionary (from master_resume_parser)
            editable: If True, makes content editable via contenteditable
            original_content: Optional original content to compare against for highlighting changes
            position_map: Optional position mapping for showing order changes

        Returns:
            Complete HTML document as string
        """
        try:
            # Store original content and position map for comparison
            self.original_content = original_content
            self.highlight_changes = original_content is not None
            self.position_map = position_map or {}
            self.is_tailored = editable  # Tailored version shows before/after badges

            html_parts = []

            # Add HTML header with styling
            html_parts.append(self._get_html_header())

            # Add page container
            contenteditable_attr = ' contenteditable="true"' if editable else ''
            html_parts.append(f'<div class="resume-page"{contenteditable_attr}>')

            # Render each section
            html_parts.append(self._render_header(content.get("personal_info", {})))
            html_parts.append(self._render_objective(content.get("objective", "")))
            html_parts.append(self._render_technical_skills(content.get("technical_skills", {})))
            html_parts.append(self._render_featured_projects(content.get("featured_projects", [])))
            html_parts.append(self._render_work_experience(content.get("work_experience", [])))
            html_parts.append(self._render_additional_projects(content.get("additional_projects", [])))
            html_parts.append(self._render_education(content.get("education", [])))

            # Close page container
            html_parts.append('</div>')

            # Add HTML footer
            html_parts.append(self._get_html_footer())

            # Reset state
            self.original_content = None
            self.highlight_changes = False

            return "\n".join(html_parts)

        except Exception as e:
            logger.error(f"Failed to render resume to HTML: {e}")
            raise

    def _get_html_header(self) -> str:
        """Generate HTML document header with CSS."""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Resume</title>
    <style>
        {self.css_styles}
    </style>
</head>
<body>"""

    def _get_html_footer(self) -> str:
        """Generate HTML document footer."""
        return """</body>
</html>"""

    def _get_css_styles(self) -> str:
        """Get CSS styles that match LaTeX PDF appearance."""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            background: #f5f5f5;
            font-family: 'Times New Roman', Times, serif;
            padding: 20px;
        }

        .resume-page {
            width: 8.5in;
            min-height: 11in;
            background: white;
            margin: 0 auto;
            padding: 0.5in 0.75in;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
            font-size: 10.5pt;
            line-height: 1.15;
        }

        .resume-page[contenteditable="true"] {
            outline: 2px solid #4285f4;
            outline-offset: 2px;
        }

        .resume-page[contenteditable="true"]:focus {
            outline: 2px solid #1a73e8;
        }

        /* Header */
        .header {
            text-align: center;
            margin-bottom: 10pt;
        }

        .header h1 {
            font-size: 24pt;
            font-weight: bold;
            margin-bottom: 4pt;
            letter-spacing: 0.5pt;
        }

        .header .contact {
            font-size: 10pt;
            color: #333;
        }

        .header .contact-separator {
            margin: 0 6pt;
        }

        /* Section Headers */
        .section-header {
            font-size: 11pt;
            font-weight: bold;
            text-transform: uppercase;
            border-bottom: 1px solid #000;
            margin-top: 10pt;
            margin-bottom: 6pt;
            padding-bottom: 2pt;
            letter-spacing: 1pt;
        }

        /* Objective */
        .objective {
            margin-bottom: 8pt;
            text-align: justify;
        }

        /* Technical Skills */
        .skills-section {
            margin-bottom: 8pt;
        }

        .skill-category {
            margin-bottom: 3pt;
        }

        .skill-category strong {
            font-weight: bold;
        }

        /* Projects - Layout with badges */
        .project {
            display: flex;
            gap: 8px;
            margin-bottom: 8pt;
            page-break-inside: avoid;
        }

        .project-content {
            flex: 1;
        }

        .project-header {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 3pt;
        }

        .project-title {
            font-weight: bold;
        }

        .project-subtitle {
            font-style: italic;
        }

        .project-dates {
            font-style: italic;
            white-space: nowrap;
        }

        .project ul {
            margin-left: 18pt;
            margin-top: 2pt;
        }

        .project li {
            margin-bottom: 2pt;
            text-align: justify;
        }

        /* Work Experience - Layout with badges */
        .experience {
            display: flex;
            gap: 8px;
            margin-bottom: 8pt;
            page-break-inside: avoid;
        }

        .experience-content {
            flex: 1;
        }

        .experience-header {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 1pt;
        }

        .experience-title {
            font-weight: bold;
        }

        .experience-dates {
            font-style: italic;
            white-space: nowrap;
        }

        .experience-company {
            display: flex;
            justify-content: space-between;
            font-style: italic;
            margin-bottom: 3pt;
        }

        .experience ul {
            margin-left: 18pt;
            margin-top: 2pt;
        }

        .experience li {
            margin-bottom: 2pt;
            text-align: justify;
        }

        /* Education */
        .education {
            margin-bottom: 8pt;
        }

        .education-header {
            display: flex;
            justify-content: space-between;
            font-weight: bold;
            margin-bottom: 1pt;
        }

        .education-degree {
            display: flex;
            justify-content: space-between;
            font-style: italic;
            margin-bottom: 3pt;
        }

        .education ul {
            margin-left: 18pt;
        }

        .education li {
            margin-bottom: 2pt;
        }

        /* Highlighting for changes */
        .highlight-change {
            background-color: #fff3cd;
            padding: 1px 2px;
            border-radius: 2px;
            transition: background-color 0.3s ease;
        }

        .highlight-change:hover {
            background-color: #ffeaa7;
        }

        /* Position badges for order tracking */
        .position-badges {
            display: flex;
            gap: 4px;
            margin-bottom: 4px;
        }

        .position-badge {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-width: 32px;
            height: 22px;
            padding: 2px 6px;
            font-size: 10px;
            font-weight: bold;
            border-radius: 4px;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }

        .badge-single {
            background-color: #e0e0e0;
            color: #333;
            border: 1px solid #bbb;
        }

        .badge-before {
            background-color: #ffa500;
            color: #fff;
            border: 1px solid #e69500;
        }

        .badge-after {
            background-color: #90ee90;
            color: #000;
            border: 1px solid #70ce70;
        }

        /* Print styles */
        @media print {
            .highlight-change {
                background-color: transparent;
            }

            .position-badge {
                border: 1px solid #999 !important;
            }

            .badge-before {
                background-color: #ffcc80 !important;
            }

            .badge-after {
                background-color: #c8e6c9 !important;
            }
            body {
                background: white;
                padding: 0;
            }

            .resume-page {
                width: 100%;
                min-height: 0;
                box-shadow: none;
                page-break-after: always;
            }
        }
        """

    def _render_header(self, personal_info: Dict[str, str]) -> str:
        """Render resume header with contact information."""
        name = escape(self._clean_latex(personal_info.get("name", "")))
        location = escape(self._clean_latex(personal_info.get("location", "")))
        phone = escape(self._clean_latex(personal_info.get("phone", "")))
        email = escape(self._clean_latex(personal_info.get("email", "")))
        website = escape(self._clean_latex(personal_info.get("website_display", "")))
        linkedin = escape(self._clean_latex(personal_info.get("linkedin_display", "")))

        contact_parts = []
        if location:
            contact_parts.append(location)
        if phone:
            contact_parts.append(phone)
        if email:
            contact_parts.append(email)
        if website:
            contact_parts.append(website)
        if linkedin:
            contact_parts.append(linkedin)

        contact_line = '<span class="contact-separator">|</span>'.join(contact_parts)

        return f"""
    <div class="header">
        <h1>{name}</h1>
        <div class="contact">{contact_line}</div>
    </div>"""

    def _render_objective(self, objective: str) -> str:
        """Render objective/summary section."""
        if not objective:
            return ""

        # Get original for comparison if highlighting
        original_objective = ""
        if self.highlight_changes and self.original_content:
            original_objective = self.original_content.get("objective", "")

        # Clean and potentially highlight the text
        cleaned_objective = escape(self._clean_latex(objective))
        if self.highlight_changes and original_objective:
            cleaned_original = escape(self._clean_latex(original_objective))
            if cleaned_objective != cleaned_original:
                cleaned_objective = f'<span class="highlight-change">{cleaned_objective}</span>'

        return f"""
    <div class="section-header">Objective</div>
    <div class="objective">{cleaned_objective}</div>"""

    def _render_technical_skills(self, skills: Dict[str, str]) -> str:
        """Render technical skills section."""
        if not skills:
            return ""

        skills_html = ['<div class="section-header">Technical Skills</div>']
        skills_html.append('<div class="skills-section">')

        skill_categories = [
            ("Hardware & Embedded Systems", skills.get("hardware_skills", "")),
            ("Software Development", skills.get("software_skills", "")),
            ("AI & Machine Learning", skills.get("ai_skills", "")),
            ("Design & Prototyping", skills.get("design_skills", ""))
        ]

        for category, content in skill_categories:
            if content:
                skills_html.append(f'<div class="skill-category"><strong>{escape(category)}:</strong> {escape(self._clean_latex(content))}</div>')

        skills_html.append('</div>')
        return "\n    ".join(skills_html)

    def _render_featured_projects(self, projects: List[Dict[str, Any]]) -> str:
        """Render featured projects section."""
        if not projects:
            return ""

        html = ['<div class="section-header">Featured Projects</div>']

        for project in projects:
            html.append(self._render_project(project, section="featured_projects"))

        return "\n    ".join(html)

    def _render_additional_projects(self, projects: List[Dict[str, Any]]) -> str:
        """Render additional projects section."""
        if not projects:
            return ""

        html = ['<div class="section-header">Additional Projects</div>']

        for project in projects:
            html.append(self._render_project(project, section="additional_projects"))

        return "\n    ".join(html)

    def _render_project(self, project: Dict[str, Any], section: str = "featured_projects") -> str:
        """Render a single project entry with position badges and highlighting."""
        # Get item identifier for position tracking
        item_id = project.get("title", "")

        # Get original project for comparison if highlighting
        original_project = None
        if self.highlight_changes and self.original_content:
            original_projects = self.original_content.get(section, [])
            original_project = next((p for p in original_projects if p.get("title") == item_id), None)

        # Helper to highlight if changed
        def highlight_field(field_name):
            new_val = project.get(field_name, "")
            orig_val = original_project.get(field_name, "") if original_project else ""
            cleaned_new = escape(self._clean_latex(new_val))
            cleaned_orig = escape(self._clean_latex(orig_val))
            if self.highlight_changes and cleaned_new != cleaned_orig and cleaned_new and cleaned_orig:
                return f'<span class="highlight-change">{cleaned_new}</span>'
            return cleaned_new

        # Process fields with highlighting
        title = highlight_field("title")
        subtitle = highlight_field("subtitle")
        achievement = highlight_field("achievement")
        dates = highlight_field("dates")

        # Build title line
        title_parts = [f'<span class="project-title">{title}</span>']
        if subtitle:
            title_parts.append(f'<span class="project-subtitle">{subtitle}</span>')
        if achievement:
            title_parts.append(f'<span class="project-subtitle">{achievement}</span>')

        title_line = ' | '.join(title_parts)

        # Build bullets with highlighting
        bullets = project.get("bullets", [])
        bullets_html = ""
        if bullets:
            bullet_items = []
            orig_bullets = original_project.get("bullets", []) if original_project else []

            for idx, bullet in enumerate(bullets):
                cleaned_new = escape(self._clean_latex(bullet))
                orig_bullet = orig_bullets[idx] if idx < len(orig_bullets) else ""
                cleaned_orig = escape(self._clean_latex(orig_bullet))

                if self.highlight_changes and cleaned_new != cleaned_orig and cleaned_new and cleaned_orig:
                    bullet_items.append(f'<li><span class="highlight-change">{cleaned_new}</span></li>')
                else:
                    bullet_items.append(f'<li>{cleaned_new}</li>')

            bullets_html = f'<ul>{"".join(bullet_items)}</ul>'

        # Get position badges
        position_badges = self._render_position_badges(section, item_id)

        return f"""
    <div class="project">
        {position_badges}
        <div class="project-content">
            <div class="project-header">
                <div>{title_line}</div>
                <div class="project-dates">{dates}</div>
            </div>
            {bullets_html}
        </div>
    </div>"""

    def _render_work_experience(self, experiences: List[Dict[str, Any]]) -> str:
        """Render work experience section with badges and highlighting."""
        if not experiences:
            return ""

        html = ['<div class="section-header">Work Experience</div>']

        for exp in experiences:
            # Get item identifier for position tracking
            item_id = exp.get("title", "")

            # Get original experience for comparison if highlighting
            original_exp = None
            if self.highlight_changes and self.original_content:
                original_exps = self.original_content.get("work_experience", [])
                original_exp = next((e for e in original_exps if e.get("title") == item_id), None)

            # Helper to highlight if changed
            def highlight_field(field_name):
                new_val = exp.get(field_name, "")
                orig_val = original_exp.get(field_name, "") if original_exp else ""
                cleaned_new = escape(self._clean_latex(new_val))
                cleaned_orig = escape(self._clean_latex(orig_val))
                if self.highlight_changes and cleaned_new != cleaned_orig and cleaned_new and cleaned_orig:
                    return f'<span class="highlight-change">{cleaned_new}</span>'
                return cleaned_new

            # Process fields with highlighting
            title = highlight_field("title")
            dates = highlight_field("dates")
            company = highlight_field("company")
            location = highlight_field("location")

            # Build bullets with highlighting
            bullets = exp.get("bullets", [])
            bullets_html = ""
            if bullets:
                bullet_items = []
                orig_bullets = original_exp.get("bullets", []) if original_exp else []

                for idx, bullet in enumerate(bullets):
                    cleaned_new = escape(self._clean_latex(bullet))
                    orig_bullet = orig_bullets[idx] if idx < len(orig_bullets) else ""
                    cleaned_orig = escape(self._clean_latex(orig_bullet))

                    if self.highlight_changes and cleaned_new != cleaned_orig and cleaned_new and cleaned_orig:
                        bullet_items.append(f'<li><span class="highlight-change">{cleaned_new}</span></li>')
                    else:
                        bullet_items.append(f'<li>{cleaned_new}</li>')

                bullets_html = f'<ul>{"".join(bullet_items)}</ul>'

            # Get position badges
            position_badges = self._render_position_badges("work_experience", item_id)

            exp_html = f"""
    <div class="experience">
        {position_badges}
        <div class="experience-content">
            <div class="experience-header">
                <div class="experience-title">{title}</div>
                <div class="experience-dates">{dates}</div>
            </div>
            <div class="experience-company">
                <div>{company}</div>
                <div>{location}</div>
            </div>
            {bullets_html}
        </div>
    </div>"""
            html.append(exp_html)

        return "\n    ".join(html)

    def _render_education(self, education_list: List[Dict[str, Any]]) -> str:
        """Render education section."""
        if not education_list:
            return ""

        html = ['<div class="section-header">Education</div>']

        for edu in education_list:
            institution = escape(self._clean_latex(edu.get("institution", "")))
            location = escape(self._clean_latex(edu.get("location", "")))
            degree = escape(self._clean_latex(edu.get("degree", "")))
            dates = escape(self._clean_latex(edu.get("dates", "")))
            details = edu.get("details", [])

            # Build details bullets
            details_html = ""
            if details:
                detail_items = [f'<li>{escape(self._clean_latex(detail))}</li>' for detail in details]
                details_html = f'<ul>{"".join(detail_items)}</ul>'

            edu_html = f"""
    <div class="education">
        <div class="education-header">
            <div>{institution}</div>
            <div>{location}</div>
        </div>
        <div class="education-degree">
            <div>{degree}</div>
            <div>{dates}</div>
        </div>
        {details_html}
    </div>"""
            html.append(edu_html)

        return "\n    ".join(html)
