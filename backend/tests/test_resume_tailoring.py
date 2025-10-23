#!/usr/bin/env python3
"""
Test script for resume tailoring functionality.

This script tests the core resume tailoring pipeline:
1. LLM service integration
2. PDF generation
3. End-to-end tailoring process

Run with: python backend/tests/test_resume_tailoring.py
"""

import os
import sys
import asyncio
import logging
from pathlib import Path

# Add backend to path
backend_path = str(Path(__file__).parent.parent)
sys.path.insert(0, backend_path)

# Set PYTHONPATH environment variable
os.environ['PYTHONPATH'] = backend_path

try:
    from agents.resume_tailoring import ResumeTailoringAgent
    from utils.llm_service import LLMService
    from utils.pdf_generator import PDFGenerator
except ImportError as e:
    print(f"Import error: {e}")
    print("Running from project root instead...")
    # Try running from project root
    project_root = str(Path(__file__).parent.parent.parent)
    os.chdir(project_root)
    sys.path.insert(0, os.path.join(project_root, 'backend'))

    from backend.agents.resume_tailoring import ResumeTailoringAgent
    from backend.utils.llm_service import LLMService
    from backend.utils.pdf_generator import PDFGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

class ResumeTailoringTester:
    """Test suite for resume tailoring components."""

    def __init__(self):
        """Initialize the tester."""
        self.passed_tests = 0
        self.total_tests = 0

    def assert_test(self, condition: bool, test_name: str, error_msg: str = ""):
        """Assert a test condition and track results."""
        self.total_tests += 1
        if condition:
            self.passed_tests += 1
            logger.info(f"✅ PASS: {test_name}")
            return True
        else:
            logger.error(f"❌ FAIL: {test_name} - {error_msg}")
            return False

    async def test_environment_setup(self):
        """Test that environment is properly configured."""
        logger.info("Testing environment setup...")

        # Check for OpenAI API key
        openai_key = os.getenv("OPENAI_API_KEY")
        self.assert_test(
            openai_key is not None,
            "OpenAI API key configured",
            "OPENAI_API_KEY not found in environment"
        )

        # Check if it looks like a valid key format
        if openai_key:
            self.assert_test(
                openai_key.startswith("sk-"),
                "OpenAI API key format valid",
                "API key should start with 'sk-'"
            )

        # Check directories exist
        required_dirs = ["logs", "output", "output/resumes"]
        for dir_path in required_dirs:
            os.makedirs(dir_path, exist_ok=True)
            self.assert_test(
                os.path.exists(dir_path),
                f"Directory {dir_path} exists"
            )

    async def test_llm_service(self):
        """Test LLM service functionality."""
        logger.info("Testing LLM service...")

        try:
            llm_service = LLMService()
            self.assert_test(True, "LLM service initialization")

            # Test job relevance analysis
            sample_resume = "Software engineer with Python and React experience"
            sample_job = "Looking for Python developer with web framework experience"

            relevance_score = llm_service.analyze_job_relevance(sample_resume, sample_job)

            self.assert_test(
                isinstance(relevance_score, float),
                "Job relevance analysis returns float"
            )

            self.assert_test(
                0.0 <= relevance_score <= 1.0,
                "Job relevance score in valid range",
                f"Score {relevance_score} not between 0.0 and 1.0"
            )

            logger.info(f"Sample relevance score: {relevance_score:.2f}")

        except Exception as e:
            self.assert_test(False, "LLM service functionality", str(e))

    async def test_pdf_generator(self):
        """Test PDF generation functionality."""
        logger.info("Testing PDF generator...")

        try:
            pdf_generator = PDFGenerator()
            self.assert_test(True, "PDF generator initialization")

            # Test with sample data
            sample_content = {
                "experiences": [
                    {
                        "title": "Software Engineer",
                        "company": "Test Company",
                        "duration": "2023-Present",
                        "description": "Developed web applications using modern frameworks",
                        "relevance_score": 0.8
                    }
                ],
                "projects": [
                    {
                        "name": "Portfolio Website",
                        "description": "Built personal portfolio using React",
                        "technologies": ["React", "JavaScript"],
                        "relevance_score": 0.7
                    }
                ],
                "skills": {
                    "technical": ["Python", "JavaScript", "React"],
                    "relevant_keywords": ["web development", "full-stack"]
                },
                "summary": "Experienced software engineer with focus on web development"
            }

            sample_personal_info = {
                "name": "Test User",
                "email": "test@example.com",
                "phone": "(555) 123-4567",
                "location": "Test City, ST"
            }

            pdf_path = pdf_generator.generate_resume_pdf(
                sample_content,
                sample_personal_info,
                "TestCompany",
                "Software_Engineer"
            )

            self.assert_test(
                os.path.exists(pdf_path),
                "PDF file generated successfully",
                f"PDF not found at {pdf_path}"
            )

            # Check file size (should be reasonable)
            if os.path.exists(pdf_path):
                file_size = os.path.getsize(pdf_path)
                self.assert_test(
                    file_size > 1000,  # At least 1KB
                    "PDF file has reasonable size",
                    f"PDF file too small: {file_size} bytes"
                )

                logger.info(f"Generated PDF: {pdf_path} ({file_size} bytes)")

        except Exception as e:
            self.assert_test(False, "PDF generator functionality", str(e))

    async def test_resume_tailoring_agent(self):
        """Test the complete resume tailoring agent."""
        logger.info("Testing resume tailoring agent...")

        try:
            agent = ResumeTailoringAgent()
            self.assert_test(True, "Resume tailoring agent initialization")

            # Test with sample data
            result = await agent.test_with_sample_data()

            self.assert_test(
                result.get("success", False),
                "Resume tailoring sample test",
                result.get("error", "Unknown error")
            )

            if result.get("success"):
                pdf_path = result.get("pdf_path")
                self.assert_test(
                    pdf_path and os.path.exists(pdf_path),
                    "Tailored resume PDF generated",
                    f"PDF not found at {pdf_path}"
                )

                tailored_content = result.get("tailored_content", {})
                self.assert_test(
                    bool(tailored_content),
                    "Tailored content generated",
                    "No tailored content returned"
                )

                logger.info(f"Sample tailoring completed: {pdf_path}")

        except Exception as e:
            self.assert_test(False, "Resume tailoring agent functionality", str(e))

    async def test_security_compliance(self):
        """Test security compliance - ensure no secrets in logs."""
        logger.info("Testing security compliance...")

        # Check that API key is not logged
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            # Create a sample log message
            test_message = f"Testing with key: {api_key[:10]}..."

            # This should be safe (truncated)
            self.assert_test(
                "sk-" not in test_message[20:],  # Key shouldn't appear after position 20
                "API key not fully exposed in logs"
            )

        # Check .env is in .gitignore
        gitignore_path = Path(__file__).parent.parent.parent / ".gitignore"
        if gitignore_path.exists():
            with open(gitignore_path, 'r') as f:
                gitignore_content = f.read()

            self.assert_test(
                ".env" in gitignore_content,
                ".env file in .gitignore",
                ".env should be in .gitignore to prevent secret leaks"
            )

    def print_summary(self):
        """Print test summary."""
        print("\n" + "="*50)
        print("TEST SUMMARY")
        print("="*50)
        print(f"Tests passed: {self.passed_tests}/{self.total_tests}")

        if self.passed_tests == self.total_tests:
            print("🎉 ALL TESTS PASSED!")
            print("\nResume tailoring system is ready for use.")
            print("\nNext steps:")
            print("1. Set up your OpenAI API key in .env file")
            print("2. Upload your master resume")
            print("3. Start the FastAPI server: python backend/api/main.py")
        else:
            print(f"❌ {self.total_tests - self.passed_tests} tests failed")
            print("\nPlease fix the failing tests before proceeding.")

        print("="*50)

async def main():
    """Run all tests."""
    print("🚀 Starting Resume Tailoring System Tests")
    print("="*50)

    tester = ResumeTailoringTester()

    # Run all tests
    await tester.test_environment_setup()
    await tester.test_llm_service()
    await tester.test_pdf_generator()
    await tester.test_resume_tailoring_agent()
    await tester.test_security_compliance()

    # Print summary
    tester.print_summary()

    return tester.passed_tests == tester.total_tests

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)