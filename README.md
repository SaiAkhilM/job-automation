# Job Application Automation System

AI-powered automation system that discovers, tailors, and submits job applications. Target: 20-30 applications per day.

## 🔗 Repository

**GitHub:** https://github.com/SaiAkhilM/job-automation

## 🚀 Quick Start

### 1. Environment Setup
```bash
# Clone and navigate
cd job-automation

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 2. Required API Keys
- **OpenAI API Key**: Get from https://platform.openai.com/api-keys
- Add to `.env` file (never commit this file)

### 3. Run the System
```bash
# Start the backend
cd backend
python -m uvicorn api.main:app --reload

# Run tests
python -m pytest tests/
```

## 📁 Project Structure

```
job-automation/
├── .env                    # Your secrets (NEVER COMMIT)
├── .env.example           # Safe template
├── PROJECT_INSTRUCTIONS.md # Development guidelines
├── backend/
│   ├── agents/            # Core automation logic
│   ├── api/               # FastAPI routes
│   ├── tests/             # Test scripts
│   ├── utils/             # Helper functions
│   └── requirements.txt   # Python dependencies
├── config/                # Configuration files
└── logs/                  # Application logs
```

## 🔐 Security

**CRITICAL**: Never commit secrets to git
- All API keys go in `.env` file
- `.env` is in `.gitignore`
- Use `.env.example` for documentation

## 🧪 Testing

```bash
# Test resume tailoring
python backend/tests/test_resume_tailoring.py

# Test job discovery
python backend/tests/test_job_discovery.py
```

## 📈 Features

- ✅ **Resume Tailoring**: AI-powered resume customization
- ✅ **Job Discovery**: Automated job searching
- ✅ **Application Automation**: Form filling and submission
- ✅ **Review Queue**: Batch review interface
- ✅ **Analytics**: Track application success rates

## 🛠️ Development

See `PROJECT_INSTRUCTIONS.md` for detailed development guidelines.

**Key Commands:**
- `python -m pytest` - Run tests
- `git status` - Check for uncommitted secrets
- `python backend/api/main.py` - Start server

## 📊 Target Metrics

- **20-30 applications/day**
- **10-30 seconds review per application**
- **Continuous operation**
- **Zero manual form filling**

## 🚨 Security Checklist

Before every commit:
- [ ] No API keys in code
- [ ] `.env` in `.gitignore`
- [ ] `.env.example` has placeholders only
- [ ] No secrets in logs