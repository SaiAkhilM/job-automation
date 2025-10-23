# PROJECT INSTRUCTIONS FOR CLAUDE CODE

## Core Mission
Build a job application automation system that discovers jobs, tailors resumes, fills applications, and queues them for user review. Target: 20-30 applications/day.

---

## CRITICAL RULES

### 1. Git Management (MANDATORY)
Auto-commit after every milestone:
```bash
git add .
git commit -m "[feat/fix/test/phase]: description"
git push origin main
```

**Commit triggers:**
- Component starts working
- Phase completion
- Before new major feature
- Tests pass

### 2. Security (NON-NEGOTIABLE)
- ❌ NEVER commit API keys, secrets, or credentials
- ✅ Use `.env` files (add to `.gitignore` immediately)
- ✅ Use `.env.example` for documentation (no real values)
- ✅ Validate `.gitignore` before first commit
- ✅ Scan commits for leaked secrets before pushing
- ✅ Use environment variables exclusively for sensitive data

**Security checklist before ANY commit:**
- [ ] `.env` in `.gitignore`
- [ ] No hardcoded keys in code
- [ ] `.env.example` has placeholders only
- [ ] No API keys in logs

### 3. Development Standards
- Build incrementally, test immediately
- Real working code, no placeholders
- Explain deviations from PRD
- Ask before major architectural changes

---

## TECH STACK

**Backend:** Python 3.11+, FastAPI, LangChain
**Frontend:** React, Tailwind CSS
**Database:** SQLite (MVP) → PostgreSQL (production)
**Scraping:** Playwright/Selenium

---

## FILE STRUCTURE
```
job-automation/
├── .env                    # NEVER COMMIT
├── .env.example           # Safe template
├── .gitignore             # Must include .env
├── backend/
│   ├── agents/            # Core logic
│   ├── api/               # FastAPI routes
│   ├── tests/             # Test scripts
│   └── utils/
├── frontend/src/
├── config/
└── docs/
```

---

## WORKFLOW

### Starting a Phase
1. Plan in file header comments
2. Create files
3. Build incrementally
4. Test with `test_*.py` script
5. **Commit**
6. Report status

### Every New File
- Clear docstring
- Type hints
- Error handling
- Test file (if major component)

### Security Check (Before Each Commit)
```python
# ❌ BAD
openai_key = "sk-proj-..."

# ✅ GOOD
import os
openai_key = os.getenv("OPENAI_API_KEY")
```

---

## COMPONENT GUIDELINES

### Resume Tailoring
- LangChain + GPT-4
- Remove experiences with relevance < 0.3
- Output: `{company}_{position}_{date}.pdf`

### Job Discovery
- Start with Greenhouse (public API)
- SQLite for `seen_jobs` tracking
- Check every 5 minutes

### Application Filler
- Store common answers in `config/common_answers.json`
- Flag uncertain answers (confidence < 0.8)
- Generate cover letters only when needed

---

## ERROR HANDLING

**Expected issues:**
- API rate limits → exponential backoff
- Scraper blocking → stealth mode, random delays
- LLM hallucinations → validate against master resume
- Submission failures → save draft, retry, alert user

**Logging:**
```python
import logging
logging.basicConfig(
    level=logging.INFO,
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

---

## PHASE COMPLETION CHECKLIST

- [ ] Docstrings on all functions
- [ ] Type hints
- [ ] Error handling
- [ ] Test script passes
- [ ] **Security check passed**
- [ ] Committed to git
- [ ] `.env.example` updated
- [ ] No secrets exposed

---

## COMMUNICATION

### When Stuck
"I'm stuck on [ISSUE]. Options:
1. [A] - Pros/Cons
2. [B] - Pros/Cons
Which direction?"

### When Changing Approach
"PRD suggests [X], but [Y] is better because [REASON]. This affects [COMPONENTS]. Proceed?"

### When Complete
"✅ [COMPONENT] working. Test: `[COMMAND]`. Committed. Next?"

---

## SUCCESS CRITERIA

- Process 20-30 applications/day
- 10-30 seconds review per application
- Actually tailored resumes (not templates)
- Runs continuously without supervision
- All applications tracked

---

## PRIORITIES

1. **Security first** - No leaked secrets, ever
2. **Ship working code** - Not impressive placeholders
3. **User time matters** - Every feature must save time
4. **Fail gracefully** - Never lose progress silently
5. **MVP before features** - Core workflow first

---

## REMEMBER

When in doubt, choose the approach that:
1. Is more secure
2. Ships faster
3. Breaks less
4. Is easier to debug

🔐 **SECURITY IS NOT OPTIONAL** 🔐