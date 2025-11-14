"""
Enhanced LLM Service with OpenAI Assistants API and Embeddings
Provides advanced job application automation capabilities.
"""

import os
import json
import logging
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from openai import OpenAI
from sklearn.metrics.pairwise import cosine_similarity
import pickle
from pathlib import Path

logger = logging.getLogger(__name__)

class EnhancedLLMService:
    """Enhanced LLM service with Assistants API and embeddings for job automation."""

    def __init__(self):
        """Initialize the enhanced LLM service."""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OpenAI API key not found in environment variables")

        self.client = OpenAI(api_key=api_key)
        self.assistant_id = None
        self.thread_id = None
        self.embeddings_cache = {}
        self.cache_file = Path("data/embeddings_cache.pkl")
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)

        # Load embeddings cache
        self._load_embeddings_cache()

        # Initialize job application assistant
        self._initialize_assistant()

    def _load_embeddings_cache(self):
        """Load embeddings cache from disk."""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'rb') as f:
                    self.embeddings_cache = pickle.load(f)
                logger.info(f"Loaded {len(self.embeddings_cache)} cached embeddings")
        except Exception as e:
            logger.warning(f"Failed to load embeddings cache: {e}")
            self.embeddings_cache = {}

    def _save_embeddings_cache(self):
        """Save embeddings cache to disk."""
        try:
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.embeddings_cache, f)
        except Exception as e:
            logger.warning(f"Failed to save embeddings cache: {e}")

    def _initialize_assistant(self):
        """Initialize or retrieve the job application assistant."""
        try:
            # Try to find existing assistant
            assistants = self.client.beta.assistants.list()
            for assistant in assistants.data:
                if assistant.name == "Job Application Automation Assistant":
                    self.assistant_id = assistant.id
                    logger.info(f"Found existing assistant: {self.assistant_id}")
                    return

            # Create new assistant if not found
            assistant = self.client.beta.assistants.create(
                name="Job Application Automation Assistant",
                instructions="""You are an expert job application automation assistant. Your role is to:

1. Analyze job descriptions and extract key requirements
2. Tailor resumes to match specific job postings
3. Generate compelling cover letters
4. Track application status and provide insights
5. Optimize application strategies based on success rates

Key principles:
- Use ATS-friendly formatting
- Match keywords from job descriptions
- Highlight relevant experience and skills
- Maintain professional tone
- Provide quantifiable achievements when possible
- Ensure accuracy and authenticity

Always respond with structured, actionable information that can be used to generate documents or make data-driven decisions.""",
                model="gpt-4o",
                tools=[
                    {"type": "function", "function": {
                        "name": "analyze_job_requirements",
                        "description": "Analyze a job description and extract key requirements, skills, and qualifications",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "job_description": {"type": "string", "description": "The full job description text"},
                                "company": {"type": "string", "description": "Company name"},
                                "position": {"type": "string", "description": "Job position/title"}
                            },
                            "required": ["job_description"]
                        }
                    }},
                    {"type": "function", "function": {
                        "name": "calculate_relevance_score",
                        "description": "Calculate how well a resume matches a job description",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "resume_content": {"type": "string", "description": "Resume content"},
                                "job_description": {"type": "string", "description": "Job description"},
                                "required_skills": {"type": "array", "items": {"type": "string"}, "description": "List of required skills"}
                            },
                            "required": ["resume_content", "job_description"]
                        }
                    }},
                    {"type": "function", "function": {
                        "name": "optimize_resume_section",
                        "description": "Optimize a specific section of a resume for a job",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "section_content": {"type": "string", "description": "Current section content"},
                                "section_type": {"type": "string", "enum": ["summary", "experience", "skills", "projects", "education"]},
                                "job_requirements": {"type": "string", "description": "Job requirements to optimize for"}
                            },
                            "required": ["section_content", "section_type", "job_requirements"]
                        }
                    }}
                ]
            )

            self.assistant_id = assistant.id
            logger.info(f"Created new assistant: {self.assistant_id}")

        except Exception as e:
            logger.error(f"Failed to initialize assistant: {e}")
            raise

    def create_thread(self) -> str:
        """Create a new conversation thread."""
        try:
            thread = self.client.beta.threads.create()
            self.thread_id = thread.id
            logger.info(f"Created new thread: {self.thread_id}")
            return self.thread_id
        except Exception as e:
            logger.error(f"Failed to create thread: {e}")
            raise

    def get_embedding(self, text: str) -> List[float]:
        """Get embedding for text with caching."""
        # Create cache key
        cache_key = hash(text)

        if cache_key in self.embeddings_cache:
            return self.embeddings_cache[cache_key]

        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            embedding = response.data[0].embedding

            # Cache the embedding
            self.embeddings_cache[cache_key] = embedding
            self._save_embeddings_cache()

            return embedding
        except Exception as e:
            logger.error(f"Failed to get embedding: {e}")
            raise

    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts using embeddings."""
        try:
            embedding1 = np.array([self.get_embedding(text1)])
            embedding2 = np.array([self.get_embedding(text2)])

            similarity = cosine_similarity(embedding1, embedding2)[0][0]
            return float(similarity)
        except Exception as e:
            logger.error(f"Failed to calculate similarity: {e}")
            return 0.0

    def analyze_job_with_assistant(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze job posting using the assistant."""
        try:
            if not self.thread_id:
                self.create_thread()

            # Create message for job analysis
            message_content = f"""
Analyze this job posting and extract key information:

Company: {job_data.get('company', 'Unknown')}
Position: {job_data.get('job_title', 'Unknown')}
Job Description: {job_data.get('job_description', '')}

Please provide:
1. Required skills and qualifications
2. Nice-to-have skills
3. Key responsibilities
4. Company culture indicators
5. Salary/benefits information (if mentioned)
6. Application requirements
7. Keywords that should be emphasized in applications
"""

            # Add message to thread
            self.client.beta.threads.messages.create(
                thread_id=self.thread_id,
                role="user",
                content=message_content
            )

            # Run the assistant
            run = self.client.beta.threads.runs.create(
                thread_id=self.thread_id,
                assistant_id=self.assistant_id
            )

            # Wait for completion
            while run.status in ['queued', 'in_progress']:
                run = self.client.beta.threads.runs.retrieve(
                    thread_id=self.thread_id,
                    run_id=run.id
                )

            if run.status == 'completed':
                # Get the response
                messages = self.client.beta.threads.messages.list(
                    thread_id=self.thread_id
                )
                assistant_message = messages.data[0].content[0].text.value

                return {
                    "success": True,
                    "analysis": assistant_message,
                    "semantic_similarity": None  # Can be calculated later with resume
                }
            else:
                return {
                    "success": False,
                    "error": f"Assistant run failed with status: {run.status}"
                }

        except Exception as e:
            logger.error(f"Failed to analyze job with assistant: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def find_similar_jobs(self, target_job: str, job_history: List[Dict], top_k: int = 5) -> List[Tuple[Dict, float]]:
        """Find similar jobs from history using embeddings."""
        try:
            target_embedding = np.array([self.get_embedding(target_job)])
            similarities = []

            for job in job_history:
                job_text = f"{job.get('job_title', '')} {job.get('company', '')} {job.get('job_description', '')}"
                job_embedding = np.array([self.get_embedding(job_text)])
                similarity = cosine_similarity(target_embedding, job_embedding)[0][0]
                similarities.append((job, float(similarity)))

            # Sort by similarity and return top k
            similarities.sort(key=lambda x: x[1], reverse=True)
            return similarities[:top_k]

        except Exception as e:
            logger.error(f"Failed to find similar jobs: {e}")
            return []

    def optimize_resume_for_job(self, resume_content: str, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize resume for specific job using assistant and embeddings."""
        try:
            # Calculate base similarity
            job_text = f"{job_data.get('job_title', '')} {job_data.get('job_description', '')}"
            base_similarity = self.calculate_semantic_similarity(resume_content, job_text)

            if not self.thread_id:
                self.create_thread()

            # Create optimization request
            message_content = f"""
Optimize this resume for the following job posting:

JOB DETAILS:
Company: {job_data.get('company', 'Unknown')}
Position: {job_data.get('job_title', 'Unknown')}
Description: {job_data.get('job_description', '')}

CURRENT RESUME:
{resume_content}

Please provide:
1. Optimized resume sections
2. Keywords to emphasize
3. Skills to highlight
4. Experience to prioritize
5. Suggested improvements
6. ATS optimization tips

Focus on maintaining authenticity while maximizing relevance to the job requirements.
"""

            # Add message to thread
            self.client.beta.threads.messages.create(
                thread_id=self.thread_id,
                role="user",
                content=message_content
            )

            # Run the assistant
            run = self.client.beta.threads.runs.create(
                thread_id=self.thread_id,
                assistant_id=self.assistant_id
            )

            # Wait for completion
            while run.status in ['queued', 'in_progress']:
                run = self.client.beta.threads.runs.retrieve(
                    thread_id=self.thread_id,
                    run_id=run.id
                )

            if run.status == 'completed':
                # Get the response
                messages = self.client.beta.threads.messages.list(
                    thread_id=self.thread_id
                )
                optimization_suggestions = messages.data[0].content[0].text.value

                return {
                    "success": True,
                    "base_similarity": base_similarity,
                    "optimization_suggestions": optimization_suggestions,
                    "keywords_to_emphasize": [],  # Could be extracted from suggestions
                    "sections_to_update": []      # Could be parsed from suggestions
                }
            else:
                return {
                    "success": False,
                    "error": f"Optimization run failed with status: {run.status}"
                }

        except Exception as e:
            logger.error(f"Failed to optimize resume: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def extract_job_info_from_screenshot(self, image_data: bytes) -> Dict[str, Any]:
        """Extract job information from screenshot using OpenAI Vision API."""
        try:
            import base64

            # Convert image bytes to base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')

            # Create vision request
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """CRITICAL: Extract EVERY SINGLE PIECE OF TEXT from this job posting screenshot. This is extremely important for job application success.

Analyze this job posting screenshot and extract ALL information in JSON format:

{
  "company": "Company name",
  "job_title": "Job title/position",
  "job_description": "COMPLETE job description - include EVERY paragraph, EVERY sentence, EVERY bullet point visible in the screenshot. Do NOT summarize or shorten. Extract word-for-word.",
  "location": "Job location",
  "salary": "Salary range if mentioned",
  "employment_type": "Full-time/Part-time/Contract etc.",
  "requirements": [
    "Extract EVERY SINGLE requirement, qualification, and desired skill mentioned - include ALL bullet points and details"
  ],
  "skills": [
    "Extract EVERY technical skill, tool, technology, programming language, or competency mentioned anywhere in the posting"
  ],
  "experience_level": "Entry/Mid/Senior level",
  "benefits": [
    "List ALL benefits mentioned"
  ],
  "responsibilities": [
    "Extract ALL job responsibilities and duties mentioned"
  ],
  "preferred_qualifications": [
    "Extract ALL preferred/nice-to-have qualifications if mentioned separately"
  ]
}

INSTRUCTIONS:
1. Extract COMPLETE, VERBATIM text - do NOT summarize, paraphrase, or shorten
2. Include EVERY paragraph from the job description
3. Extract EVERY skill mentioned (technical, soft skills, tools, technologies)
4. Extract EVERY requirement (required AND preferred)
5. If information spans multiple sections, combine it all
6. Better to include too much than too little - completeness is critical
7. Read the ENTIRE screenshot carefully - text at the top, middle, bottom, and sides

If any field is not visible, use null or empty array. Focus on COMPLETENESS over brevity."""
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=8000  # Increased for complete extraction
            )

            # Parse the JSON response
            response_text = response.choices[0].message.content

            # Try to extract JSON from the response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                job_data = json.loads(json_match.group())

                # Validate required fields
                if not job_data.get('company') or not job_data.get('job_title'):
                    return {
                        "success": False,
                        "error": "Could not extract company name or job title from screenshot"
                    }

                # Format the response to match expected structure
                return {
                    "success": True,
                    "company": job_data.get('company', ''),
                    "job_title": job_data.get('job_title', ''),
                    "job_description": job_data.get('job_description', ''),
                    "location": job_data.get('location', ''),
                    "salary": job_data.get('salary', ''),
                    "employment_type": job_data.get('employment_type', ''),
                    "requirements": job_data.get('requirements', []),
                    "skills": job_data.get('skills', []),
                    "experience_level": job_data.get('experience_level', ''),
                    "benefits": job_data.get('benefits', []),
                    "responsibilities": job_data.get('responsibilities', []),
                    "preferred_qualifications": job_data.get('preferred_qualifications', []),
                    "formatted_json": job_data,
                    "raw_response": response_text
                }
            else:
                return {
                    "success": False,
                    "error": "Could not parse JSON from vision API response",
                    "raw_response": response_text
                }

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from vision response: {e}")
            return {
                "success": False,
                "error": "Invalid JSON in vision API response"
            }
        except Exception as e:
            logger.error(f"Failed to extract job info from screenshot: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def tailor_resume_with_best_practices(
        self,
        resume_sections: Dict[str, Any],
        job_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Tailor resume using AI-powered best practices.

        Combines OpenAI analysis with proven resume optimization techniques.
        """
        try:
            from utils.resume_best_practices import ResumeBestPractices

            # Initialize best practices engine
            best_practices = ResumeBestPractices()

            # Extract job requirements using AI
            job_requirements = self._extract_job_requirements_with_ai(job_data)

            # Apply best practices tailoring
            tailored_sections = best_practices.tailor_resume_content(
                resume_sections,
                job_requirements,
                job_data.get("job_description", "")
            )

            # Generate AI-enhanced optimizations
            ai_optimizations = self._generate_ai_optimizations(
                tailored_sections,
                job_requirements,
                job_data
            )

            # Apply AI optimizations to tailored content
            final_sections = self._apply_ai_optimizations(
                tailored_sections,
                ai_optimizations
            )

            # CRITICAL: Apply one-page filtering to select only best matches
            # Log counts before filtering
            logger.info(f"BEFORE ONE-PAGE FILTERING: {len(final_sections.get('featured_projects', []))} featured, {len(final_sections.get('additional_projects', []))} additional, {len(final_sections.get('work_experience', []))} work exp")

            # Filter to top 2 featured + 2 additional + 3 work experience (7 items total)
            filtered_sections = best_practices.reorder_sections_by_relevance(
                final_sections,
                job_requirements,
                one_page_limit=True  # Apply strict one-page limit
            )

            # Log counts after filtering
            logger.info(f"AFTER ONE-PAGE FILTERING: {len(filtered_sections.get('featured_projects', []))} featured, {len(filtered_sections.get('additional_projects', []))} additional, {len(filtered_sections.get('work_experience', []))} work exp")

            # Generate optimization report using filtered sections
            optimization_report = best_practices.generate_optimization_report(
                resume_sections,
                filtered_sections,
                job_requirements
            )

            return {
                "success": True,
                "tailored_sections": filtered_sections,  # Return filtered sections
                "job_requirements": job_requirements,
                "ai_optimizations": ai_optimizations,
                "optimization_report": optimization_report,
                "keyword_matches": optimization_report["keyword_matches"],
                "sections_modified": optimization_report["sections_modified"]
            }

        except Exception as e:
            logger.error(f"Error in AI resume tailoring: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _extract_job_requirements_with_ai(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured job requirements using AI."""
        try:
            job_description = job_data.get("job_description", "")
            company = job_data.get("company", "")
            job_title = job_data.get("job_title", "")

            prompt = f"""
Analyze this job posting and extract EXACT language and phrases for resume tailoring.

CRITICAL: Extract the EXACT words and phrases used in the job description - DO NOT paraphrase or generalize.

Company: {company}
Position: {job_title}

Job Description:
{job_description}

Extract the following in JSON format:
{{
    "exact_job_title": "The EXACT job title as written in the posting",
    "required_skills": ["skill1", "skill2", ...],
    "preferred_skills": ["skill1", "skill2", ...],
    "experience_level": "entry/mid/senior",
    "key_responsibilities": ["responsibility1", "responsibility2", ...],
    "required_qualifications": ["qualification1", "qualification2", ...],
    "technical_requirements": ["requirement1", "requirement2", ...],
    "soft_skills": ["skill1", "skill2", ...],
    "keywords_to_emphasize": ["keyword1", "keyword2", ...],
    "exact_phrases_to_mirror": ["EXACT phrase 1 from job description", "EXACT phrase 2", ...],
    "action_verbs_used": ["designed", "developed", "led", ...],
    "technical_terms_with_context": {{"Python": "Python for data analysis", "AWS": "AWS cloud infrastructure"}},
    "key_phrases_for_matching": ["10-15 EXACT multi-word phrases that appear in job description"],
    "target_keyword_count": "Estimate 10-15 keywords for 500 word resume (2-3% density)"
}}

RULES:
1. Use EXACT terminology from the job posting - copy the actual words
2. Extract specific action verbs they use (developed, led, designed, etc.)
3. Extract complete phrases, not just individual words
4. Identify the specific context for technical terms (e.g., "Python for backend services" not just "Python")
5. Target 2-3% keyword density (10-15 keywords per 500 words)
6. Mirror the exact job title for 10.6x interview boost

Focus on EXACT language mirroring, not generic expansion.
"""

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at analyzing job postings and extracting structured requirements for resume optimization."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=2000
            )

            response_text = response.choices[0].message.content

            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                requirements = json.loads(json_match.group())
                requirements["job_title"] = job_title
                requirements["company"] = company
                return requirements
            else:
                # Fallback basic requirements
                return {
                    "exact_job_title": job_title,
                    "required_skills": [],
                    "preferred_skills": [],
                    "experience_level": "mid",
                    "key_responsibilities": [],
                    "required_qualifications": [],
                    "technical_requirements": [],
                    "soft_skills": [],
                    "keywords_to_emphasize": [],
                    "exact_phrases_to_mirror": [],
                    "action_verbs_used": [],
                    "technical_terms_with_context": {},
                    "key_phrases_for_matching": [],
                    "target_keyword_count": "10-15",
                    "job_title": job_title,
                    "company": company
                }

        except Exception as e:
            logger.error(f"Error extracting job requirements: {e}")
            return {
                "exact_job_title": job_data.get("job_title", ""),
                "required_skills": [],
                "preferred_skills": [],
                "experience_level": "mid",
                "key_responsibilities": [],
                "required_qualifications": [],
                "technical_requirements": [],
                "soft_skills": [],
                "keywords_to_emphasize": [],
                "exact_phrases_to_mirror": [],
                "action_verbs_used": [],
                "technical_terms_with_context": {},
                "key_phrases_for_matching": [],
                "target_keyword_count": "10-15",
                "job_title": job_data.get("job_title", ""),
                "company": job_data.get("company", "")
            }

    def _generate_ai_optimizations(
        self,
        tailored_sections: Dict[str, Any],
        job_requirements: Dict[str, Any],
        job_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate AI-powered optimizations for resume content."""
        try:
            prompt = f"""
As a resume optimization expert, provide specific improvements to mirror the EXACT language from the job posting.

CRITICAL RULES:
1. Use EXACT phrases and terminology from the job description
2. Mirror the exact job title: {job_requirements.get('exact_job_title', job_requirements.get('job_title', ''))}
3. Use ONLY action verbs that appear in the job posting: {', '.join(job_requirements.get('action_verbs_used', []))}
4. Focus on accomplishments over responsibilities (reframe existing content)
5. NEVER add metrics or quantifiable data not in original resume
6. Target 2-3% keyword density ({job_requirements.get('target_keyword_count', '10-15')} keywords)

Job: {job_requirements.get('exact_job_title', job_requirements.get('job_title', ''))} at {job_requirements.get('company', '')}

EXACT phrases to mirror: {', '.join(job_requirements.get('exact_phrases_to_mirror', [])[:10])}
Action verbs from job posting: {', '.join(job_requirements.get('action_verbs_used', []))}
Technical terms with context: {json.dumps(job_requirements.get('technical_terms_with_context', {}))}

Current Resume Sections:
{json.dumps(tailored_sections, indent=2)}

Provide specific optimizations in JSON format:
{{
    "bullet_improvements": [
        {{"original": "original bullet", "improved": "improved version using EXACT job language", "reasoning": "mirrors job posting phrase: [exact phrase]"}},
        ...
    ],
    "skill_enhancements": [
        {{"skill": "skill name", "enhancement": "EXACT terminology from job posting"}},
        ...
    ],
    "keyword_additions": [
        {{"section": "experience/projects/skills", "keyword": "EXACT keyword from job description", "context": "where/how to add it"}},
        ...
    ],
    "action_verb_upgrades": [
        {{"weak_verb": "original verb", "strong_verb": "verb FROM job posting", "context": "where used"}},
        ...
    ],
    "accomplishment_reframes": [
        {{"responsibility": "original responsibility-focused bullet", "accomplishment": "reframed as accomplishment (NO new metrics)", "reasoning": "focuses on impact"}},
        ...
    ]
}}

Focus on:
1. EXACT language mirroring from job description (10.6x interview boost for exact job title match)
2. Reframe responsibilities → accomplishments (using existing content only)
3. Use action verbs FROM the job posting
4. 2-3% keyword density with job-specific terms
5. NEVER add metrics not in original resume (authenticity is critical)
"""

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert resume writer who helps optimize resumes for specific job postings while maintaining authenticity and ATS compatibility."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=3000
            )

            response_text = response.choices[0].message.content

            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {
                    "bullet_improvements": [],
                    "skill_enhancements": [],
                    "keyword_additions": [],
                    "action_verb_upgrades": [],
                    "accomplishment_reframes": []
                }

        except Exception as e:
            logger.error(f"Error generating AI optimizations: {e}")
            return {
                "bullet_improvements": [],
                "skill_enhancements": [],
                "keyword_additions": [],
                "action_verb_upgrades": [],
                "accomplishment_reframes": []
            }

    def _apply_ai_optimizations(
        self,
        tailored_sections: Dict[str, Any],
        ai_optimizations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Apply AI-generated optimizations to resume sections."""
        optimized_sections = tailored_sections.copy()

        try:
            # Apply bullet improvements
            bullet_improvements = ai_optimizations.get("bullet_improvements", [])
            for section_name, section_content in optimized_sections.items():
                if section_name == "experience" and isinstance(section_content, list):
                    for exp in section_content:
                        if "bullets" in exp:
                            for i, bullet in enumerate(exp["bullets"]):
                                for improvement in bullet_improvements:
                                    if improvement["original"].lower() in bullet.lower():
                                        exp["bullets"][i] = improvement["improved"]
                                        break

                elif section_name == "projects" and isinstance(section_content, list):
                    for project in section_content:
                        if "description" in project:
                            for improvement in bullet_improvements:
                                if improvement["original"].lower() in project["description"].lower():
                                    project["description"] = improvement["improved"]
                                    break

            # Apply skill enhancements
            skill_enhancements = ai_optimizations.get("skill_enhancements", [])
            if "skills" in optimized_sections:
                for i, skill in enumerate(optimized_sections["skills"]):
                    for enhancement in skill_enhancements:
                        if enhancement["skill"].lower() in skill.lower():
                            optimized_sections["skills"][i] = enhancement["enhancement"]
                            break

            # Apply accomplishment reframes (Phase 2.75.3)
            # Reframe responsibilities → accomplishments (NO new metrics)
            accomplishment_reframes = ai_optimizations.get("accomplishment_reframes", [])
            for section_name, section_content in optimized_sections.items():
                if section_name in ["experience", "featured_projects", "additional_projects", "work_experience"] and isinstance(section_content, list):
                    for item in section_content:
                        if "bullets" in item:
                            for i, bullet in enumerate(item["bullets"]):
                                for reframe in accomplishment_reframes:
                                    responsibility_text = reframe.get("responsibility", "")
                                    if responsibility_text and responsibility_text.lower() in bullet.lower():
                                        # Replace responsibility-focused bullet with accomplishment-focused version
                                        item["bullets"][i] = reframe["accomplishment"]
                                        logger.info(f"Reframed: '{responsibility_text[:50]}...' → accomplishment")
                                        break

            # Apply action verb upgrades (use verbs from job posting)
            action_verb_upgrades = ai_optimizations.get("action_verb_upgrades", [])
            for section_name, section_content in optimized_sections.items():
                if section_name in ["experience", "featured_projects", "additional_projects", "work_experience"] and isinstance(section_content, list):
                    for item in section_content:
                        if "bullets" in item:
                            for i, bullet in enumerate(item["bullets"]):
                                for upgrade in action_verb_upgrades:
                                    weak_verb = upgrade.get("weak_verb", "")
                                    strong_verb = upgrade.get("strong_verb", "")
                                    if weak_verb and strong_verb and weak_verb.lower() in bullet.lower():
                                        # Replace with action verb from job posting
                                        item["bullets"][i] = bullet.replace(weak_verb, strong_verb, 1)
                                        break

            return optimized_sections

        except Exception as e:
            logger.error(f"Error applying AI optimizations: {e}")
            return tailored_sections