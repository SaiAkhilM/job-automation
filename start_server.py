#!/usr/bin/env python3
"""
Simple server startup script that handles imports correctly.
"""

import sys
import os
from pathlib import Path

# Add backend to Python path
backend_path = str(Path(__file__).parent / "backend")
sys.path.insert(0, backend_path)

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

if __name__ == "__main__":
    import uvicorn

    print("🚀 Starting Job Application Automation API")
    print("=" * 50)
    print("📍 Server will be available at:")
    print("   • Main API: http://localhost:8000")
    print("   • Interactive docs: http://localhost:8000/docs")
    print("   • Alternative docs: http://localhost:8000/redoc")
    print("=" * 50)

    try:
        uvicorn.run(
            "api.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        print("💡 Try installing missing dependencies:")
        print("   pip install -r backend/requirements_simple.txt")