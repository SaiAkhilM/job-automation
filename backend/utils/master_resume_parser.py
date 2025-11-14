"""
Master Resume Parser for LaTeX Template

This parser extracts content from your specific LaTeX resume structure and
enables keyword optimization while preserving EXACT formatting and layout.

Designed specifically for Sai Akhil Madurakavi's resume template.
"""

import os
import re
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class MasterResumeParser:
    """
    Parses the master LaTeX resume and extracts structured content
    that can be optimized for specific jobs while preserving exact formatting.
    """

    def __init__(self):
        """Initialize the master resume parser."""
        # Your original resume content (extracted from the LaTeX source)
        self.master_content = {
            "personal_info": {
                "name": "Sai Akhil Madurakavi",
                "location": "California",
                "phone": "669-272-4954",
                "email": "akhisai2526@gmail.com",
                "website": "https://saimadu.com",
                "website_display": "saimadu.com",
                "linkedin": "https://linkedin.com/in/sai-akhil-madurakavi",
                "linkedin_display": "linkedin.com/in/sai-akhil-madurakavi"
            },
            "objective": "Y Combinator hackathon winner and published neuroengineering researcher with extensive startup and project experience, now seeking to transition from building products from scratch to contributing technical expertise within a professional engineering team. Eager to apply hardware, AI, and electrical engineering skills across all aspects of impactful projects, with particular interest in AI wearables and neuroengineering applications.",
            "technical_skills": {
                "hardware_skills": "ESP32-C3 \\& Arduino Development $\\bullet$ IMU/Gas/Ultrasonic/Biometric Sensors $\\bullet$ Bluetooth Low Energy (BLE) $\\bullet$ IoT Systems $\\bullet$ Circuit Design $\\bullet$ PCB Soldering $\\bullet$ Wearable Electronics $\\bullet$ Power Management",
                "software_skills": "Agentic Coding (ClaudeCode, Cursor) $\\bullet$ Python $\\bullet$ C/C++ $\\bullet$ JavaScript $\\bullet$ React Native $\\bullet$ RISC-V Assembly $\\bullet$ Git $\\bullet$ Web APIs (Bluetooth, Speech Synthesis) $\\bullet$ Real-time Data Processing",
                "ai_skills": "AI Agent Development $\\bullet$ LLM Integration (Claude API, Anthropic) $\\bullet$ Computer Vision $\\bullet$ Machine Learning $\\bullet$ MCP $\\bullet$ RAG Systems $\\bullet$ Prompt Engineering",
                "design_skills": "CAD (Fusion 360, Onshape, Autodesk Inventor) $\\bullet$ 3D Modeling $\\bullet$ Mechanical Design $\\bullet$ Rapid Prototyping $\\bullet$ Manufacturing \\& Machining"
            },
            "featured_projects": self._get_featured_projects(),
            "work_experience": self._get_work_experience(),
            "additional_projects": self._get_additional_projects(),
            "education": self._get_education()
        }

        self.template_path = Path(__file__).parent.parent / "templates" / "master_resume_template.tex"

    def _get_featured_projects(self) -> List[Dict[str, Any]]:
        """Return featured projects in structured format."""
        return [
            {
                "title": "FitForm Fitness",
                "subtitle": "AI Fitness Form Tracking",
                "achievement": "Winner @ YC AI Coding Agents Hackathon",
                "dates": "Aug. 2025 -- Present",
                "bullets": [
                    "Selected as finalist from $\\sim$100 teams. Won Best Use of Same.new track (1 of 6 awards at Y Combinator).",
                    "Built AI-powered personal trainer preventing sports injuries through real-time form correction in 8 hours using wearable IMU sensors, computer vision, and AI coaching agents.",
                    "System tracks body movement and delivers instant feedback for exercises from golf swings to deadlifts.",
                    "\\textbf{Skills:} IMU Sensors $\\bullet$ Computer Vision $\\bullet$ AI Agent Development $\\bullet$ Machine Learning $\\bullet$ Real-time Data Processing $\\bullet$ Agentic Coding"
                ]
            },
            {
                "title": "flAir",
                "subtitle": "Founder \\& CEO",
                "achievement": "IoT Safety Product Ecosystem",
                "dates": "Jul. 2025 -- Present",
                "bullets": [
                    "Developing comprehensive portable CO and deadly gas detector brand across multiple form factors including phone cases, AirTag-style trackers, jewelry, and wearables for ubiquitous air quality monitoring.",
                    "Engineering product line using ESP32-C3 microcontrollers with specialized gas sensors, rechargeable battery systems, and Bluetooth connectivity delivering real-time alerts and exposure tracking through companion mobile apps.",
                    "\\textbf{Skills:} ESP32-C3 Development $\\bullet$ Gas Sensors $\\bullet$ Bluetooth Low Energy $\\bullet$ IoT Systems $\\bullet$ Circuit Design $\\bullet$ Wearable Electronics $\\bullet$ Power Management $\\bullet$ CAD"
                ]
            },
            {
                "title": "Scrollogy",
                "subtitle": "Founder \\& CEO",
                "achievement": "Educational Scrolling Platform",
                "dates": "Jul. 2025 -- Present",
                "bullets": [
                    "Building educational platform transforming mindless social media scrolling into productive learning through AI-generated bite-sized video courses in addictive vertical format.",
                    "Developing automated content generation pipelines with React Native, channeling existing scrolling habits into comprehensive knowledge acquisition through gamified 15-30 second educational clips organized into bingeable course modules.",
                    "\\textbf{Skills:} React Native $\\bullet$ JavaScript $\\bullet$ AI Agent Development $\\bullet$ LLM Integration $\\bullet$ Python $\\bullet$ Agentic Coding"
                ]
            },
            {
                "title": "HoloGini",
                "subtitle": "Physical AI Hologram Agent",
                "achievement": "Overnight YC Agents Hackathon",
                "dates": "Aug. 2025 -- Present",
                "bullets": [
                    "Developed AI hologram agent automating customer service for B2B clients using Tavus.io real-time avatar generation, Google Vision API, and Pepper's Ghost projection technology integrated through MCP server architecture.",
                    "Built full-stack prototype targeting retail, restaurant, and hospitality markets through hardware + SaaS deployment model, delivering 24/7 operational capability and significant labor cost reduction.",
                    "\\textbf{Skills:} AI Agent Development $\\bullet$ Computer Vision $\\bullet$ MCP $\\bullet$ Real-time Data Processing $\\bullet$ Prompt Engineering"
                ]
            },
            {
                "title": "Published Research",
                "subtitle": "Neuroengineering Literature Review",
                "achievement": "",  # No achievement - matches LaTeX template
                "dates": "Jun. 2023 -- Jan. 2024",
                "bullets": [
                    "Authored and published peer-reviewed research paper: \"An Analysis and Discussion of the Various Signal Acquisition Techniques Used in Speech Decoding Technology.\" in Curieux Academic Journal, Issue 46",
                    "Conducted comprehensive analysis of brain-computer interface methodologies for speech synthesis applications.",
                    "\\textbf{Skills:} Machine Learning"
                ]
            }
        ]

    def _get_work_experience(self) -> List[Dict[str, Any]]:
        """Return work experience in structured format."""
        return [
            {
                "title": "Entrepreneur",
                "dates": "Jul. 2025 -- Present",
                "company": "Entrepreneur \\& Startup Incubator (E.S.I)",
                "location": "Remote",
                "bullets": [
                    "Developing Scrollogy educational app while co-founding two hardware + AI startups, working on both hardware prototyping and app development.",
                    "Gained hands-on experience in product development, AI tool integration, and go-to-market strategy.",
                    "Won Y Combinator AI Agents Hackathon with team."
                ]
            },
            {
                "title": "Robotics Instructor (BattleBots)",
                "dates": "Jun. 2025 -- Aug. 2025",
                "company": "iD Tech Camps",
                "location": "Stanford, UC Berkeley, Santa Clara University",
                "bullets": [
                    "Taught mechanical design, VEX robotics, and C++ programming to student cohorts while leading daily engineering challenges and weekly BattleBots tournaments.",
                    "Managed inventory across multiple campuses, enforced safety protocols, and coordinated showcases for parents and campers."
                ]
            },
            {
                "title": "Marketing Officer",
                "dates": "June 2024 -- Present",
                "company": "UCSC Startup Club",
                "location": "Santa Cruz, CA",
                "bullets": [
                    "Led rebranding of SCEE into Startup Club by managing Instagram presence, creating content, and coordinating distribution to grow visibility.",
                    "Helped establish startup bootcamp model guiding students from ideation through product development with structured pitch events, mentorship, and partnerships supporting revenue-generating businesses."
                ]
            },
            {
                "title": "ITS Service Desk Technician",
                "dates": "Aug 2024 -- Present",
                "company": "UC Santa Cruz",
                "location": "Santa Cruz, CA",
                "bullets": [
                    "Handled ticket triage, call routing, and issue resolution using ServiceNow, leveraging knowledge base to support teams across UC Santa Cruz.",
                    "Provided technical troubleshooting and customer service for hardware, software, and network connectivity issues.",
                    "Maintained detailed documentation of technical issues and resolutions to improve knowledge base resources."
                ]
            },
            {
                "title": "FitnessFormulation Business",
                "subtitle": "Fitness Consultation Service",
                "achievement": "",
                "dates": "Mar. 2023 -- Present",
                "bullets": [
                    "Founded and created website for online business creating personalized workout plans for customers, tailored to their needs, goals, constraints, and criteria.",
                    "Managed end-to-end operations including website development, customer acquisition, and service delivery."
                ]
            }
        ]

    def _get_additional_projects(self) -> List[Dict[str, Any]]:
        """Return additional projects in structured format (7 projects)."""
        return [
            {
                "title": "Laundry Folding Machine Prototype",
                "subtitle": "Automated Apparel Sorting System",
                "achievement": "",
                "dates": "Jun. 2023 -- Aug. 2023",
                "bullets": [
                    "Engineered laundry folding machine with automated folding for pants, shorts, t-shirts, and long-sleeved shirts, complete with sorting functionality to separate clothes into distinct piles.",
                    "Integrated servomotors, Arduino Uno, custom algorithms, and mechanical design demonstrating proficiency in mechatronics and control systems.",
                    "\\textbf{Skills:} Arduino Development $\\bullet$ CAD (Onshape) $\\bullet$ Mechanical Design $\\bullet$ PCB Soldering $\\bullet$ C/C++ $\\bullet$ Rapid Prototyping $\\bullet$ Manufacturing \\& Machining"
                ]
            },
            {
                "title": "Phone Case Wallet Prototype",
                "subtitle": "Secure Mobile Accessory Prototype",
                "achievement": "",
                "dates": "Jan. 2024 -- Jun. 2024",
                "bullets": [
                    "Engineered phone case featuring fingerprint-activated solenoid locking mechanism for secure cash/card storage.",
                    "Demonstrated integration of biometric sensors, mechanical actuation, and Arduino programming using Onshape, Arduino Micro, and soldering.",
                    "\\textbf{Skills:} Arduino Development $\\bullet$ CAD (Onshape) $\\bullet$ Biometric Sensors $\\bullet$ PCB Soldering $\\bullet$ Circuit Design $\\bullet$ C/C++"
                ]
            },
            {
                "title": "Gesture Controlled Car Project",
                "subtitle": "Wireless Motion Control System",
                "achievement": "",
                "dates": "Jun. 2022 -- Aug. 2022",
                "bullets": [
                    "Built glove-operated RC car using accelerometer-based gesture recognition.",
                    "Implemented Bluetooth communication between Arduino platforms for intuitive tilt-based directional control.",
                    "\\textbf{Skills:} Arduino Development $\\bullet$ Accelerometer Sensors $\\bullet$ Bluetooth Low Energy $\\bullet$ Circuit Design $\\bullet$ PCB Soldering $\\bullet$ C/C++"
                ]
            },
            {
                "title": "Drivessist",
                "subtitle": "Real-Time Proximity Warning System",
                "achievement": "SF AI Vibe Coding Hackathon",
                "dates": "Sep 2025 -- Present",
                "bullets": [
                    "Developed real-time proximity warning system integrating ESP32-C3 microcontroller with ultrasonic sensors to broadcast distance data via Bluetooth Low Energy to web application.",
                    "Built intelligent voice coaching interface using Web Bluetooth API and browser Speech Synthesis to process sensor data streams and deliver instant audio safety alerts to drivers, achieving sub-100ms response times for collision prevention.",
                    "\\textbf{Skills:} ESP32-C3 Development $\\bullet$ Ultrasonic Sensors $\\bullet$ Bluetooth Low Energy $\\bullet$ Web APIs (Speech Synthesis) $\\bullet$ JavaScript $\\bullet$ Real-time Data Processing"
                ]
            },
            {
                "title": "ProtoBuddy",
                "subtitle": "MCP - AI Agents Hackathon",
                "achievement": "AI Hardware Engineering Assistant",
                "dates": "Sep 2025 -- Present",
                "bullets": [
                    "Eliminated component compatibility guesswork by scraping datasheets and providing verified compatibility analysis for Arduino/Raspberry Pi projects, preventing hallucination issues common in generic AI models.",
                    "Designed using Claude API for intelligent conversation, Apify for dynamic PDF datasheet parsing, Redis for RAG-powered caching, and custom compatibility engine validating voltage levels, communication protocols, and power requirements with 95\\% accuracy.",
                    "\\textbf{Skills:} LLM Integration (Claude API) $\\bullet$ MCP $\\bullet$ RAG Systems $\\bullet$ Prompt Engineering $\\bullet$ Python $\\bullet$ Real-time Data Processing"
                ]
            },
            {
                "title": "TailorApply",
                "subtitle": "AI-Powered Job Application Automation Platform",
                "achievement": "",
                "dates": "Sep 2025 --  Present",
                "bullets": [
                    "Designed and implemented an AI workflow leveraging the OpenAI API to scrape job screenshots, extract relevant details, and intelligently reorder resume sections with targeted keywords—strictly preserving original formatting and all experience entries, while providing a LaTeX-powered PDF output pipeline.",
                    "Built core automation and editor workflow with ClaudeCode, enabling secure uploads, robust key management, and an interactive UI where users can edit or instantly revert any AI-generated resume changes for complete control.",
                    "\\textbf{Skills:} Python $\\bullet$ AI Agent Development $\\bullet$ LLM Integration $\\bullet$ Machine Learning $\\bullet$ Prompt Engineering"
                ]
            },
            {
                "title": "Rotary Enterprise Leadership Conference",
                "subtitle": "Chief Technical Officer",
                "achievement": "Entrepreneurship Competition",
                "dates": "Mar. 2023",
                "bullets": [
                    "Led technical development in 8-person team during 3-day shark tank competition.",
                    "Designed and presented business plan for mobile-integrated carbon monoxide detector, winning finalist position."
                ]
            }
        ]

    def _get_education(self) -> List[Dict[str, Any]]:
        """Return education in structured format."""
        return [
            {
                "institution": "UC Santa Cruz",
                "location": "Santa Cruz, California",
                "degree": "Bachelor of Science in Electrical Engineering",
                "dates": "Sep. 2024 -- Present",
                "details": ["Junior Standing (Anticipated Graduation: 2028)"]
            },
            {
                "institution": "Leigh High School",
                "location": "San Jose, California",
                "degree": "High School Diploma",
                "dates": "Aug. 2020 -- Jun. 2024",
                "details": []
            }
        ]

    def get_master_content(self) -> Dict[str, Any]:
        """Return the complete master resume content."""
        return self.master_content

    def load_from_parsed_latex(self, parsed_structure: Dict[str, Any]) -> None:
        """
        Load resume content from parsed LaTeX structure.

        This allows dynamic loading from user-uploaded LaTeX files
        instead of using only the hardcoded content.

        Args:
            parsed_structure: Parsed LaTeX resume structure from LaTeXParser
        """
        logger.info("Loading content from parsed LaTeX structure")

        # Update master_content with parsed data
        self.master_content = {
            "personal_info": parsed_structure.get("personal_info", {}),
            "objective": parsed_structure.get("objective", ""),
            "technical_skills": parsed_structure.get("technical_skills", {}),
            "featured_projects": parsed_structure.get("featured_projects", []),
            "work_experience": parsed_structure.get("work_experience", []),
            "additional_projects": parsed_structure.get("additional_projects", []),
            "education": parsed_structure.get("education", [])
        }

        logger.info(f"Loaded resume with {len(self.master_content.get('featured_projects', []))} featured projects, "
                   f"{len(self.master_content.get('work_experience', []))} work experiences")

    def optimize_for_job(self, job_data: Dict[str, Any], keyword_mappings: Dict[str, str]) -> Dict[str, Any]:
        """
        Optimize the master resume content for a specific job while preserving structure.

        Args:
            job_data: Job posting information
            keyword_mappings: Specific keyword replacements to apply

        Returns:
            Optimized resume content with enhanced keywords
        """
        optimized_content = self._deep_copy_content(self.master_content)

        # Optimize objective for the specific role
        optimized_content["objective"] = self._optimize_objective(
            optimized_content["objective"], job_data, keyword_mappings
        )

        # Optimize technical skills
        optimized_content["technical_skills"] = self._optimize_technical_skills(
            optimized_content["technical_skills"], keyword_mappings
        )

        # Optimize project descriptions
        optimized_content["featured_projects"] = self._optimize_projects(
            optimized_content["featured_projects"], keyword_mappings
        )

        optimized_content["additional_projects"] = self._optimize_projects(
            optimized_content["additional_projects"], keyword_mappings
        )

        # Optimize work experience descriptions
        optimized_content["work_experience"] = self._optimize_work_experience(
            optimized_content["work_experience"], keyword_mappings
        )

        return optimized_content

    def _deep_copy_content(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Create a deep copy of the content."""
        return json.loads(json.dumps(content))

    def _optimize_objective(self, objective: str, job_data: Dict[str, Any], mappings: Dict[str, str]) -> str:
        """Optimize the objective statement for the specific job."""
        optimized = objective

        # Apply keyword mappings
        for original, replacement in mappings.items():
            optimized = re.sub(r'\b' + re.escape(original) + r'\b', replacement, optimized, flags=re.IGNORECASE)

        # Add job-specific elements if relevant
        company = job_data.get("company", "")
        if company and company.lower() not in optimized.lower():
            # Could add company-specific customization here
            pass

        return optimized

    def _optimize_technical_skills(self, skills: Dict[str, str], mappings: Dict[str, str]) -> Dict[str, str]:
        """Optimize technical skills sections with job-relevant keywords."""
        optimized_skills = {}

        for category, skill_list in skills.items():
            optimized_list = skill_list

            # Apply keyword mappings
            for original, replacement in mappings.items():
                optimized_list = re.sub(r'\b' + re.escape(original) + r'\b', replacement, optimized_list, flags=re.IGNORECASE)

            optimized_skills[category] = optimized_list

        return optimized_skills

    def _optimize_projects(self, projects: List[Dict[str, Any]], mappings: Dict[str, str]) -> List[Dict[str, Any]]:
        """Optimize project descriptions with job-relevant keywords."""
        optimized_projects = []

        for project in projects:
            optimized_project = project.copy()

            # Optimize bullets
            optimized_bullets = []
            for bullet in project["bullets"]:
                optimized_bullet = bullet

                # Apply keyword mappings
                for original, replacement in mappings.items():
                    optimized_bullet = re.sub(r'\b' + re.escape(original) + r'\b', replacement, optimized_bullet, flags=re.IGNORECASE)

                optimized_bullets.append(optimized_bullet)

            optimized_project["bullets"] = optimized_bullets
            optimized_projects.append(optimized_project)

        return optimized_projects

    def _optimize_work_experience(self, experiences: List[Dict[str, Any]], mappings: Dict[str, str]) -> List[Dict[str, Any]]:
        """Optimize work experience descriptions with job-relevant keywords."""
        optimized_experiences = []

        for experience in experiences:
            optimized_experience = experience.copy()

            # Optimize bullets
            optimized_bullets = []
            for bullet in experience["bullets"]:
                optimized_bullet = bullet

                # Apply keyword mappings
                for original, replacement in mappings.items():
                    optimized_bullet = re.sub(r'\b' + re.escape(original) + r'\b', replacement, optimized_bullet, flags=re.IGNORECASE)

                optimized_bullets.append(optimized_bullet)

            optimized_experience["bullets"] = optimized_bullets
            optimized_experiences.append(optimized_experience)

        return optimized_experiences