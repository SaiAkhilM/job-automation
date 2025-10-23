#!/usr/bin/env python3
"""
Test the system without requiring OpenAI API key.
"""

import sys
import os

def test_pdf_generation():
    """Test PDF generation without OpenAI."""
    try:
        sys.path.insert(0, 'backend')
        from utils.pdf_generator import PDFGenerator

        pdf_gen = PDFGenerator()
        print("✅ PDF generator initialized")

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

        pdf_path = pdf_gen.generate_resume_pdf(
            sample_content,
            sample_personal_info,
            "TestCompany",
            "Software_Engineer"
        )

        if os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path)
            print(f"✅ PDF generated successfully: {pdf_path}")
            print(f"✅ File size: {file_size} bytes")
            return True
        else:
            print("❌ PDF file not found")
            return False

    except Exception as e:
        print(f"❌ PDF generation failed: {e}")
        return False

def test_file_structure():
    """Test that all files are in place."""
    required_files = [
        "backend/agents/resume_tailoring.py",
        "backend/utils/llm_service.py",
        "backend/utils/pdf_generator.py",
        "backend/api/main.py",
        "backend/api/resume.py",
        ".env",
        ".gitignore",
        "README.md"
    ]

    all_good = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Missing!")
            all_good = False

    return all_good

if __name__ == "__main__":
    print("🧪 Testing System Without OpenAI")
    print("=" * 40)

    tests = [
        ("File Structure", test_file_structure),
        ("PDF Generation", test_pdf_generation),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n📋 Testing: {test_name}")
        if test_func():
            passed += 1

    print("\n" + "=" * 40)
    print(f"Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 Core system working! Ready for OpenAI integration.")
        print("\n💡 To enable AI features:")
        print("   1. Get API key from: https://platform.openai.com/api-keys")
        print("   2. Add to .env: OPENAI_API_KEY=sk-your-key")
        print("   3. Run: python3 test_simple.py")
    else:
        print("⚠️  Some core tests failed. Please fix issues above.")