#!/usr/bin/env python3
"""
Simple test to check OpenAI connection and basic functionality.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

def test_api_key():
    """Test if API key is configured."""
    api_key = os.getenv("OPENAI_API_KEY")
    print(f"API key configured: {'Yes' if api_key else 'No'}")

    if api_key:
        if api_key.startswith("sk-"):
            print("✅ API key format looks correct")
            return True
        else:
            print("❌ API key should start with 'sk-'")
            print("Please add your real OpenAI API key to .env file")
            return False
    return False

def test_openai_client():
    """Test OpenAI client initialization."""
    try:
        from openai import OpenAI

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or not api_key.startswith("sk-"):
            print("⏭️  Skipping OpenAI test - invalid API key")
            return False

        client = OpenAI(api_key=api_key)
        print("✅ OpenAI client initialized successfully")

        # Test a simple API call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'hello' in one word"}],
            max_tokens=5
        )

        result = response.choices[0].message.content
        print(f"✅ OpenAI API test successful: '{result}'")
        return True

    except Exception as e:
        print(f"❌ OpenAI test failed: {e}")
        return False

def test_pdf_generation():
    """Test PDF generation."""
    try:
        sys.path.insert(0, 'backend')
        from utils.pdf_generator import PDFGenerator

        pdf_gen = PDFGenerator()
        print("✅ PDF generator initialized")
        return True
    except Exception as e:
        print(f"❌ PDF generator failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Running Simple Tests")
    print("=" * 40)

    tests = [
        ("API Key Configuration", test_api_key),
        ("OpenAI Client", test_openai_client),
        ("PDF Generator", test_pdf_generation),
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
        print("🎉 All tests passed! System is ready.")
    else:
        print("⚠️  Some tests failed. Please fix issues above.")

        if not os.getenv("OPENAI_API_KEY", "").startswith("sk-"):
            print("\n💡 Next step: Add your OpenAI API key to .env file")
            print("   Get it from: https://platform.openai.com/api-keys")
            print("   Format: OPENAI_API_KEY=sk-proj-your-key-here")