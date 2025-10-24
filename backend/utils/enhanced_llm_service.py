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