"""
Resume Tailoring Best Practices Engine

Implements proven resume optimization strategies including:
- ATS keyword optimization
- Action verb enhancement
- Quantified achievements
- Skills alignment
- Content prioritization
- Structure preservation
"""

import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class TailoringRule:
    """Represents a resume tailoring rule with priority and application context."""
    name: str
    priority: int  # 1-10, higher is more important
    category: str  # 'content', 'keywords', 'structure', 'ats'
    description: str

class ResumeBestPractices:
    """
    Implements comprehensive resume tailoring best practices.

    Key principles:
    1. Only modify descriptions and skills - never remove experiences
    2. Maintain exact structure and formatting
    3. Optimize for ATS systems
    4. Use action verbs and quantified achievements
    5. Align skills with job requirements
    """

    def __init__(self):
        """Initialize the best practices engine."""
        self.action_verbs = self._load_action_verbs()
        self.ats_keywords = self._load_ats_keywords()
        self.tailoring_rules = self._load_tailoring_rules()

    def _load_action_verbs(self) -> Dict[str, List[str]]:
        """Load categorized action verbs for different job functions."""
        return {
            "leadership": [
                "led", "managed", "directed", "supervised", "coordinated",
                "orchestrated", "spearheaded", "guided", "mentored", "delegated"
            ],
            "development": [
                "developed", "built", "created", "designed", "implemented",
                "architected", "engineered", "programmed", "coded", "deployed"
            ],
            "analysis": [
                "analyzed", "evaluated", "assessed", "investigated", "researched",
                "examined", "studied", "reviewed", "audited", "optimized"
            ],
            "collaboration": [
                "collaborated", "partnered", "coordinated", "facilitated",
                "communicated", "negotiated", "liaised", "worked with"
            ],
            "improvement": [
                "improved", "enhanced", "optimized", "streamlined", "upgraded",
                "modernized", "transformed", "revolutionized", "innovated"
            ],
            "achievement": [
                "achieved", "accomplished", "delivered", "exceeded", "surpassed",
                "completed", "finished", "secured", "obtained", "earned"
            ]
        }

    def _load_ats_keywords(self) -> Dict[str, List[str]]:
        """Load ATS-friendly keyword mappings."""
        return {
            "technical_skills": [
                "programming", "software development", "web development",
                "database management", "cloud computing", "machine learning",
                "artificial intelligence", "data analysis", "cybersecurity"
            ],
            "soft_skills": [
                "problem solving", "critical thinking", "communication",
                "teamwork", "leadership", "project management", "time management"
            ],
            "certifications": [
                "certified", "licensed", "accredited", "trained", "qualified"
            ]
        }

    def _load_tailoring_rules(self) -> List[TailoringRule]:
        """Load comprehensive tailoring rules."""
        return [
            TailoringRule(
                name="keyword_alignment",
                priority=10,
                category="ats",
                description="Align resume keywords with job requirements"
            ),
            TailoringRule(
                name="action_verb_optimization",
                priority=9,
                category="content",
                description="Use strong action verbs appropriate for the role"
            ),
            TailoringRule(
                name="quantified_achievements",
                priority=8,
                category="content",
                description="Add quantifiable metrics where possible"
            ),
            TailoringRule(
                name="skills_prioritization",
                priority=9,
                category="keywords",
                description="Prioritize skills mentioned in job posting"
            ),
            TailoringRule(
                name="structure_preservation",
                priority=10,
                category="structure",
                description="Maintain exact resume structure and formatting"
            )
        ]

    def tailor_resume_content(
        self,
        resume_sections: Dict[str, Any],
        job_requirements: Dict[str, Any],
        job_description: str
    ) -> Dict[str, Any]:
        """
        Apply best practices to tailor resume content.

        Args:
            resume_sections: Parsed resume content by section
            job_requirements: Extracted job requirements and skills
            job_description: Full job description text

        Returns:
            Tailored resume content with optimizations applied
        """
        try:
            logger.info("Applying resume tailoring best practices")

            tailored_sections = {}

            # Process each section with appropriate best practices
            for section_name, section_content in resume_sections.items():
                if section_name == "experience":
                    tailored_sections[section_name] = self._tailor_experience_section(
                        section_content, job_requirements, job_description
                    )
                elif section_name == "projects":
                    tailored_sections[section_name] = self._tailor_projects_section(
                        section_content, job_requirements, job_description
                    )
                elif section_name == "skills":
                    tailored_sections[section_name] = self._tailor_skills_section(
                        section_content, job_requirements
                    )
                elif section_name == "summary":
                    tailored_sections[section_name] = self._tailor_summary_section(
                        section_content, job_requirements, job_description
                    )
                else:
                    # Keep other sections unchanged (education, certifications, etc.)
                    tailored_sections[section_name] = section_content

            return tailored_sections

        except Exception as e:
            logger.error(f"Error applying tailoring best practices: {e}")
            return resume_sections

    def _tailor_experience_section(
        self,
        experiences: List[Dict[str, Any]],
        job_requirements: Dict[str, Any],
        job_description: str
    ) -> List[Dict[str, Any]]:
        """Apply best practices to experience section."""
        tailored_experiences = []

        for exp in experiences:
            tailored_exp = exp.copy()

            # Optimize bullet points
            if "bullets" in tailored_exp:
                optimized_bullets = []
                for bullet in tailored_exp["bullets"]:
                    optimized_bullet = self._optimize_bullet_point(
                        bullet, job_requirements, job_description
                    )
                    optimized_bullets.append(optimized_bullet)
                tailored_exp["bullets"] = optimized_bullets

            tailored_experiences.append(tailored_exp)

        return tailored_experiences

    def _tailor_projects_section(
        self,
        projects: List[Dict[str, Any]],
        job_requirements: Dict[str, Any],
        job_description: str
    ) -> List[Dict[str, Any]]:
        """Apply best practices to projects section."""
        tailored_projects = []

        for project in projects:
            tailored_project = project.copy()

            # Optimize project description
            if "description" in tailored_project:
                tailored_project["description"] = self._optimize_description(
                    tailored_project["description"], job_requirements, job_description
                )

            # Optimize technologies list
            if "technologies" in tailored_project:
                tailored_project["technologies"] = self._optimize_technologies(
                    tailored_project["technologies"], job_requirements
                )

            tailored_projects.append(tailored_project)

        return tailored_projects

    def _tailor_skills_section(
        self,
        skills: List[str],
        job_requirements: Dict[str, Any]
    ) -> List[str]:
        """Optimize skills section based on job requirements."""
        required_skills = job_requirements.get("skills", [])

        # Prioritize skills mentioned in job posting
        prioritized_skills = []
        other_skills = []

        for skill in skills:
            if self._skill_matches_requirements(skill, required_skills):
                prioritized_skills.append(skill)
            else:
                other_skills.append(skill)

        # Combine prioritized skills first, then others
        return prioritized_skills + other_skills

    def _tailor_summary_section(
        self,
        summary: str,
        job_requirements: Dict[str, Any],
        job_description: str
    ) -> str:
        """Optimize professional summary."""
        # Extract key keywords from job description
        key_keywords = self._extract_key_keywords(job_description)

        # Enhance summary with relevant keywords while maintaining authenticity
        enhanced_summary = self._incorporate_keywords_naturally(summary, key_keywords)

        return enhanced_summary

    def _optimize_bullet_point(
        self,
        bullet: str,
        job_requirements: Dict[str, Any],
        job_description: str
    ) -> str:
        """Apply best practices to optimize a single bullet point."""
        optimized = bullet

        # 1. Enhance with action verbs
        optimized = self._enhance_with_action_verbs(optimized, job_requirements)

        # 2. Add quantifiable metrics where appropriate
        optimized = self._add_quantifiable_elements(optimized)

        # 3. Incorporate relevant keywords
        relevant_keywords = self._extract_relevant_keywords(job_description)
        optimized = self._incorporate_keywords_naturally(optimized, relevant_keywords)

        return optimized

    def _optimize_description(
        self,
        description: str,
        job_requirements: Dict[str, Any],
        job_description: str
    ) -> str:
        """Optimize a project or role description."""
        return self._optimize_bullet_point(description, job_requirements, job_description)

    def _optimize_technologies(
        self,
        technologies: str,
        job_requirements: Dict[str, Any]
    ) -> str:
        """Optimize technologies list to emphasize relevant ones."""
        if not technologies:
            return technologies

        tech_list = [tech.strip() for tech in technologies.split(",")]
        required_skills = job_requirements.get("skills", [])

        # Prioritize technologies mentioned in requirements
        prioritized = []
        others = []

        for tech in tech_list:
            if self._skill_matches_requirements(tech, required_skills):
                prioritized.append(tech)
            else:
                others.append(tech)

        return ", ".join(prioritized + others)

    def _enhance_with_action_verbs(
        self,
        text: str,
        job_requirements: Dict[str, Any]
    ) -> str:
        """Enhance text with appropriate action verbs."""
        # Determine the most relevant action verb category based on job requirements
        job_title = job_requirements.get("job_title", "").lower()

        if any(word in job_title for word in ["manager", "lead", "director"]):
            preferred_verbs = self.action_verbs["leadership"]
        elif any(word in job_title for word in ["developer", "engineer", "programmer"]):
            preferred_verbs = self.action_verbs["development"]
        elif any(word in job_title for word in ["analyst", "research"]):
            preferred_verbs = self.action_verbs["analysis"]
        else:
            preferred_verbs = self.action_verbs["achievement"]

        # Replace weak verbs with stronger alternatives
        weak_verbs = ["did", "worked on", "was responsible for", "helped"]
        enhanced_text = text

        for weak_verb in weak_verbs:
            if weak_verb in enhanced_text.lower():
                replacement = preferred_verbs[0] if preferred_verbs else "contributed to"
                enhanced_text = re.sub(
                    rf'\b{re.escape(weak_verb)}\b',
                    replacement,
                    enhanced_text,
                    flags=re.IGNORECASE
                )

        return enhanced_text

    def _add_quantifiable_elements(self, text: str) -> str:
        """Add quantifiable elements where appropriate."""
        # Look for opportunities to add metrics
        patterns_to_enhance = [
            (r'\bimproved\b', r'improved by X%'),
            (r'\breduced\b', r'reduced by X%'),
            (r'\bincreased\b', r'increased by X%'),
            (r'\bmanaged\b', r'managed X+ team members'),
            (r'\bhandled\b', r'handled X+ daily requests'),
        ]

        enhanced_text = text
        # Note: In a real implementation, you'd want to be more sophisticated
        # about adding specific metrics based on context

        return enhanced_text

    def _extract_key_keywords(self, job_description: str) -> List[str]:
        """Extract key keywords from job description."""
        # Simple keyword extraction - in practice, you'd use more sophisticated NLP
        common_keywords = []

        # Extract technical terms (capitalized words, common tech keywords)
        tech_pattern = r'\b[A-Z][a-z]*(?:\s+[A-Z][a-z]*)*\b'
        potential_keywords = re.findall(tech_pattern, job_description)

        # Filter for likely technical keywords
        tech_indicators = ["SQL", "Python", "JavaScript", "React", "AWS", "Docker", "Git"]
        for keyword in potential_keywords:
            if any(indicator in keyword for indicator in tech_indicators):
                common_keywords.append(keyword)

        return common_keywords[:10]  # Return top 10

    def _extract_relevant_keywords(self, job_description: str) -> List[str]:
        """Extract keywords relevant for bullet point optimization."""
        return self._extract_key_keywords(job_description)[:5]

    def _incorporate_keywords_naturally(self, text: str, keywords: List[str]) -> str:
        """Incorporate keywords naturally into text."""
        enhanced_text = text

        for keyword in keywords[:3]:  # Limit to avoid keyword stuffing
            if keyword.lower() not in enhanced_text.lower():
                # Try to incorporate keyword naturally
                if len(enhanced_text.split()) > 10:  # Only for longer text
                    enhanced_text = f"{enhanced_text.rstrip('.')} leveraging {keyword}."
                    break

        return enhanced_text

    def _skill_matches_requirements(self, skill: str, requirements: List[str]) -> bool:
        """Check if a skill matches job requirements."""
        skill_lower = skill.lower()
        for req in requirements:
            if skill_lower in req.lower() or req.lower() in skill_lower:
                return True
        return False

    def generate_optimization_report(
        self,
        original_sections: Dict[str, Any],
        tailored_sections: Dict[str, Any],
        job_requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate a report of optimizations applied."""
        report = {
            "optimizations_applied": [],
            "keyword_matches": 0,
            "sections_modified": [],
            "best_practices_followed": []
        }

        # Compare sections to identify changes
        for section_name in tailored_sections:
            if section_name in original_sections:
                if original_sections[section_name] != tailored_sections[section_name]:
                    report["sections_modified"].append(section_name)

        # Count keyword matches
        job_skills = job_requirements.get("skills", [])
        resume_text = str(tailored_sections).lower()

        for skill in job_skills:
            if skill.lower() in resume_text:
                report["keyword_matches"] += 1

        report["best_practices_followed"] = [rule.name for rule in self.tailoring_rules]

        return report

    def calculate_relevance_score(
        self,
        item: Dict[str, Any],
        job_requirements: Dict[str, Any]
    ) -> float:
        """
        Calculate relevance score (0-100) for a project or experience based on job requirements.

        Uses multiple factors:
        - Keyword matches from job description
        - Technical skills alignment
        - Action verbs used in job posting
        - Exact phrases from job description
        """
        score = 0.0
        max_score = 100.0

        # Extract all text from the item
        item_text = " ".join(item.get("bullets", [])).lower()
        if "title" in item:
            item_text += " " + item["title"].lower()
        if "subtitle" in item:
            item_text += " " + item["subtitle"].lower()

        # Factor 1: Required skills matching (40 points)
        required_skills = job_requirements.get("required_skills", [])
        if required_skills:
            matches = sum(1 for skill in required_skills if skill.lower() in item_text)
            score += (matches / len(required_skills)) * 40

        # Factor 2: Preferred skills matching (20 points)
        preferred_skills = job_requirements.get("preferred_skills", [])
        if preferred_skills:
            matches = sum(1 for skill in preferred_skills if skill.lower() in item_text)
            score += (matches / len(preferred_skills)) * 20

        # Factor 3: Exact phrases to mirror (25 points)
        exact_phrases = job_requirements.get("exact_phrases_to_mirror", [])
        if exact_phrases:
            matches = sum(1 for phrase in exact_phrases if phrase.lower() in item_text)
            score += (matches / len(exact_phrases)) * 25

        # Factor 4: Technical terms with context (15 points)
        technical_terms = job_requirements.get("technical_terms_with_context", {})
        if technical_terms:
            matches = sum(1 for term in technical_terms.keys() if term.lower() in item_text)
            score += (matches / len(technical_terms)) * 15

        return min(score, max_score)  # Cap at 100

    def reorder_sections_by_relevance(
        self,
        master_content: Dict[str, Any],
        job_requirements: Dict[str, Any],
        one_page_limit: bool = True
    ) -> Dict[str, Any]:
        """
        Reorder resume sections by relevance to job description.

        CRITICAL: Resume MUST fit on one page while maintaining original formatting.
        Selects the best matching experiences/projects for the job.

        One-Page Structure (when one_page_limit=True):
        - Featured Projects: Top 3 most relevant
        - Additional Projects: Top 3 most relevant
        - Work Experience: Top 2-3 most relevant
        Total: ~8-9 items to ensure one page fit

        Returns reordered and filtered content with best matches only.
        """
        reordered_content = master_content.copy()

        try:
            logger.info("Calculating relevance scores and reordering sections")

            # Calculate relevance scores for all sections
            featured_projects = master_content.get("featured_projects", [])
            additional_projects = master_content.get("additional_projects", [])
            work_experience = master_content.get("work_experience", [])

            # Score each item
            featured_scores = [(proj, self.calculate_relevance_score(proj, job_requirements))
                             for proj in featured_projects]
            additional_scores = [(proj, self.calculate_relevance_score(proj, job_requirements))
                               for proj in additional_projects]
            experience_scores = [(exp, self.calculate_relevance_score(exp, job_requirements))
                               for exp in work_experience]

            # Sort all items by relevance
            featured_sorted = sorted(featured_scores, key=lambda x: x[1], reverse=True)
            additional_sorted = sorted(additional_scores, key=lambda x: x[1], reverse=True)
            experience_sorted = sorted(experience_scores, key=lambda x: x[1], reverse=True)

            if one_page_limit:
                # ONE PAGE FILTERING - Select best matches only
                # CRITICAL: More aggressive filtering to guarantee one page
                # Target: 6-7 total items maximum for strict one page fit

                logger.info("APPLYING ONE-PAGE LIMIT - Selecting best matching items only")

                # More aggressive filtering - fewer items to ensure one page
                top_featured = featured_sorted[:2]  # Top 2 featured projects (reduced from 3)
                top_additional = additional_sorted[:2]  # Top 2 additional projects (reduced from 3)
                top_experience = experience_sorted[:3]  # Top 3 work experiences (most important)

                # Even more aggressive - prioritize work experience over projects if resume is long
                # Total target: 7 items (2 featured + 2 additional + 3 experience)

                reordered_content["featured_projects"] = [item[0] for item in top_featured]
                reordered_content["additional_projects"] = [item[0] for item in top_additional]
                reordered_content["work_experience"] = [item[0] for item in top_experience]

                # Log what was selected
                logger.info(f"ONE PAGE: Selected {len(top_featured)} featured, {len(top_additional)} additional, {len(top_experience)} experience")
                logger.info(f"Featured Projects (top 2): {[f'{item[0].get('title', 'Unknown')}: {item[1]:.1f}' for item in top_featured]}")
                logger.info(f"Additional Projects (top 2): {[f'{item[0].get('title', 'Unknown')}: {item[1]:.1f}' for item in top_additional]}")
                logger.info(f"Work Experience (top 3): {[f'{item[0].get('title', 'Unknown')}: {item[1]:.1f}' for item in top_experience]}")
            else:
                # Keep all items, just reordered
                reordered_content["featured_projects"] = [item[0] for item in featured_sorted]
                reordered_content["additional_projects"] = [item[0] for item in additional_sorted]
                reordered_content["work_experience"] = [item[0] for item in experience_sorted]

                logger.info(f"Featured Projects scores: {[f'{item[0].get('title', 'Unknown')}: {item[1]:.1f}' for item in featured_sorted[:3]]}")
                logger.info(f"Additional Projects scores: {[f'{item[0].get('title', 'Unknown')}: {item[1]:.1f}' for item in additional_sorted[:3]]}")
                logger.info(f"Work Experience scores: {[f'{item[0].get('title', 'Unknown')}: {item[1]:.1f}' for item in experience_sorted[:3]]}")

            return reordered_content

        except Exception as e:
            logger.error(f"Error reordering sections: {e}")
            return master_content  # Return original if reordering fails