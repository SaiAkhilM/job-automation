#!/usr/bin/env python3
"""
Direct OpenAI test to isolate the issue.
"""

import os
from dotenv import load_dotenv

load_dotenv()

def test_openai_direct():
    """Test OpenAI directly without any other imports."""
    try:
        print("1. Loading OpenAI...")
        from openai import OpenAI

        print("2. Getting API key...")
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            print("❌ No API key found")
            return False

        if not api_key.startswith("sk-"):
            print("❌ Invalid API key format")
            return False

        print("3. Creating client...")
        client = OpenAI(api_key=api_key)

        print("4. Making test API call...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=5
        )

        result = response.choices[0].message.content
        print(f"✅ OpenAI working! Response: '{result}'")
        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        print("Full traceback:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 Direct OpenAI Test")
    print("=" * 30)
    test_openai_direct()