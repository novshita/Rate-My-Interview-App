# AI Interview App — Project Notes
> Session log of everything built, in order

---

## What Was Already There (Pre-built Backend)

These files existed but were incomplete stubs or empty:

| File | Status |
|------|--------|
| `app/main.py` | Had basic FastAPI setup, only `/` and `/upload` routes |
| `app/models.py` | Had all 4 DB models but Interview was missing `role` & `seniority` |
| `app/schemas.py` | Fully written |
| `app/database.py` | Fully written (SQLite + SQLAlchemy) |
| `app/services/claude_service.py` | Fully written (analyze_resume, generate_questions, evaluate_answer) |
| `app/services/resume_parser.py` | Fully written (pdfplumber PDF extraction) |
| `app/services/scoring_service.py` | Fully written (score calculation + labels) |
| `app/routes/resume.py` | Empty stub — just `router = APIRouter()` |
| `app/routes/interview.py` | Empty stub |
| `app/routes/feedback.py` | Empty stub |
| `templates/index.html` | Empty |
| `templates/upload.html` | Empty |
| `templates/interview.html` | Empty |
| `templates/results.html` | Empty |

---

## Design Reference

Used the screenshot `Screenshot 2026-06-22 at 1.08.24 PM.png` already in the project folder.

**Design specs:**
- Dark navy background `#09091a`
- Purple accent `#7c65e8`
- Role selector cards (Frontend Engineer, Product Manager, Data Scientist, Backend Engineer, UX Designer)
- Seniority selector (Junior, Mid-Level, Senior)
- "Start Interview →" CTA button
- Features section at bottom (AI-Powered Questions, Detailed Scoring, Real-time Analysis)

---

## Changes Made — Step by Step

### 1. `app/models.py` — Added 2 fields to Interview model
Added `role` and `seniority` columns so the interview session knows what role/level the user selected on the landing page.

> **Why it matters:** Without these fields, every interview would be generic. Storing role and seniority in the DB means Claude can generate questions specifically for "Senior Backend Engineer" vs "Junior UX Designer" — making the practice actually useful. It also means the results page can show you exactly what role you were being interviewed for.

```python
role = Column(String(100), nullable=True)
seniority = Column(String(50), nullable=True)
```

---

### 2. `app/routes/resume.py` — Implemented upload endpoint
**Route:** `POST /resume/upload`

> **Why it matters:** This is the entry point of the entire app — nothing works without it. It's the only place where the PDF gets read, Claude analyzes the candidate's background, and all 8 interview questions get created and saved. If this route breaks, the user can't start an interview at all. It also injects role + seniority into Claude's context so the questions aren't random but tailored to the actual job.

What it does:
- Accepts PDF file + role + seniority from the upload form
- Saves PDF to `uploads/` folder
- Extracts text using `resume_parser.py`
- Calls Claude to analyze resume (`claude_service.analyze_resume`)
- Injects role + seniority into analysis so questions are tailored
- Saves Resume to DB
- Calls Claude to generate 8 questions (`claude_service.generate_questions`)
- Creates Interview record with role + seniority
- Saves all 8 Questions to DB
- Returns `{ interview_id }` → frontend redirects to `/interview/{id}`

---

### 3. `app/routes/interview.py` — Implemented Q&A endpoints
> **Why it matters:** This is the core of the interview experience. Every time a user submits an answer, this route calls Claude in real time to score it and give feedback — that instant evaluation is what makes the app valuable vs just reading question lists online. It also handles the interview lifecycle: tracking which question you're on, and marking the interview complete when all answers are submitted.

**Routes:**
- `GET /interview/{id}/question/{order_num}` — fetch a question by its number
- `POST /interview/{id}/answer/{order_num}` — submit answer for a question

What submit does:
- Loads resume analysis from DB for Claude context
- Calls `claude_service.evaluate_answer` → returns score + strengths + improvements + suggestion
- Saves Answer to DB with score and feedback JSON
- If last question: calculates overall score, marks interview as `completed`
- Returns `{ next, interview_complete, interview_id }`

---

### 4. `app/routes/feedback.py` — Implemented results endpoint
**Route:** `GET /feedback/{interview_id}`

> **Why it matters:** This is what the user walks away with — a structured summary of how they performed. Without this route, all the scores and feedback Claude generated would be locked in the database with no way to display them. It also powers the results page by aggregating category scores (e.g. Technical: 7.5, Behavioral: 8.2) so the user knows exactly which area to improve.

Returns full results including:
- Overall score + score label (Excellent / Good / Average / Needs Improvement)
- Role and seniority
- Category scores breakdown
- All questions with answers, scores, and per-question feedback

---

### 5. `app/main.py` — Added 2 new page routes
> **Why it matters:** FastAPI only serves a page if a route exists for it. The interview and results pages didn't have routes, so even though the HTML files existed, visiting `/interview/1` would return a 404 error. Adding these routes also passes the `interview_id` directly into the template so the JavaScript on those pages knows which interview to load data for.

```python
GET /interview/{interview_id}  →  interview.html
GET /results/{interview_id}    →  results.html
```
Also updated `/upload` to accept `role` and `seniority` query params and pass them to the template.

---

### 6. `templates/index.html` — Landing Page (built from scratch)

> **Why it matters:** This is the first screen every user sees — it sets the tone and collects the two most important inputs: role and seniority. Getting these upfront means Claude can generate relevant questions before even seeing the resume. The design was built to match the provided screenshot exactly, so it looks professional rather than like a default HTML form.

Features:
- Version badge ("v2.1 — Now with adaptive follow-ups")
- "Ace your next interview." headline with purple accent
- Role selector grid (5 role chips, click to select)
- Seniority selector (Junior / Mid-Level / Senior)
- "Start Interview →" button → navigates to `/upload?role=X&seniority=Y`
- 3 feature cards at bottom
- All JS inline, no external dependencies

---

### 7. `templates/upload.html` — Resume Upload Page (built from scratch)

> **Why it matters:** Claude takes 10–15 seconds to analyze a resume and generate questions, so the user needs clear visual feedback that something is happening — otherwise they'll think the app is broken and refresh the page, losing their data. The loading spinner and message solve this. The drag-and-drop zone also makes the upload feel modern rather than a plain file input box.

Features:
- Shows selected role + seniority in a badge
- Drag-and-drop PDF upload zone
- File name confirmation on selection
- Loading spinner while Claude analyzes ("10–15 seconds" message)
- Error display if upload fails
- On success → redirects to `/interview/{id}`

---

### 8. `templates/interview.html` — Interview Q&A Page (built from scratch)

> **Why it matters:** This is where the user spends most of their time and gets the most value. Showing feedback immediately after each answer (rather than at the end) is intentional — it mimics how real coaching works and lets the user adjust their approach for the next question. The progress bar keeps them motivated by showing how far along they are, and the skip button prevents them from getting stuck on a hard question.

Features:
- Progress bar (question X of 8)
- Category badge per question (Technical / Behavioral / etc.)
- Question card
- Answer textarea (3000 char limit with counter)
- Submit → calls `/interview/{id}/answer/{n}` → shows instant feedback panel:
  - Score pill (color-coded: green/purple/amber/red)
  - Strengths list
  - Areas to Improve list
  - Suggested Approach box
- "Next Question →" or "View Results →" after feedback
- Skip button to skip a question

---

### 9. `templates/results.html` — Results Page (built from scratch)

> **Why it matters:** The results page is what makes a user want to come back and practice again. A raw score number isn't enough — seeing exactly which question you scored low on, what you said, and what you should have said is what drives improvement. The collapsible Q&A cards keep the page clean while still giving access to every detail, and the category breakdown shows whether you're weak in Technical vs Behavioral questions specifically.

Features:
- Animated score ring (conic-gradient showing score out of 10)
- Score label (Excellent / Good / Average / Needs Improvement)
- 3 stat cards: Total Questions / Answered / Score
- Category breakdown bars (one per category)
- Collapsible Q&A cards — click to expand each question and see:
  - Your answer
  - Strengths + Improvements side by side
  - Suggested approach
- "Practice Again →" button back to home

---

### 10. `.gitignore` — Created from scratch

> **Why it matters:** Without a `.gitignore`, pushing to GitHub would accidentally expose your `ANTHROPIC_API_KEY` (a security risk — someone could use your key and rack up charges), commit the SQLite database (which contains user data), and flood the repo with hundreds of unnecessary `__pycache__` files. This file protects all three of those things before the first push.

Excludes:
- `__pycache__/` and all `.pyc` files
- `.env` (API keys)
- `*.db` (SQLite database)
- `uploads/` (user-uploaded PDFs)
- `.DS_Store`, `.vscode/`, `.idea/`

---

## App Flow Summary

```
/ (Landing)
  → Select Role + Seniority → "Start Interview"
      ↓
/upload?role=X&seniority=Y
  → Upload PDF resume
  → Claude analyzes resume
  → Claude generates 8 tailored questions
      ↓
/interview/{id}
  → Answer questions one by one
  → Claude evaluates each answer instantly
      ↓
/results/{id}
  → See overall score, category breakdown, full per-question feedback
```

---

## How to Run

```bash
cd ~/Library/CloudStorage/OneDrive-STGPartners/Desktop/AI-interview-app/ai-interview-assistant

# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up API key
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your_key_here

# 3. Run
uvicorn app.main:app --reload

# 4. Open browser
# http://localhost:8000
```

---

## Tools Used

- **Cowork (Claude desktop)** — built all files, wrote all code
- **Terminal Claude Code** — for git operations and running the app
- **VS Code Claude Code** — for quick inline edits while coding

---

## Bug Fixes Applied (Round 2)

These fixes were made after the initial build — done via terminal Claude Code / VS Code.

---

### Fix 1: `app/routes/interview.py` — Dead variable + new finalize endpoint

**What changed:**
- Removed unused `answers` variable (was assigned but never used — only `all_answers` is needed after `db.refresh`)
- Added a new `POST /interview/{id}/finalize` endpoint that marks the interview as completed and calculates the overall score

> **Why it matters:** The dead variable was harmless but messy. The bigger fix is the `/finalize` endpoint — without it, if a user skipped the last question, the interview would never get marked as `completed` and the overall score would never be calculated, making the results page show no score.

---

### Fix 2: `app/routes/resume.py` — Secure file naming with UUID

**What changed:**
- Added `import uuid`
- Files are now saved as `{uuid}_{original_filename}` instead of just the original filename

> **Why it matters:** Saving files with the user's original filename is a **path traversal security vulnerability** — a malicious user could upload a file named `../../app/main.py` and overwrite your source code. Prefixing with a UUID makes every filename unique and safe, and also prevents two users uploading a `resume.pdf` from overwriting each other's file.

---

### Fix 3: `templates/results.html` — XSS protection with `escapeHtml()`

**What changed:**
- Added an `escapeHtml()` helper function that safely encodes strings using `textContent`
- All user-generated and AI-generated content (`question_text`, `answer_text`, `strengths`, `improvements`, `suggestion`) is now wrapped with `escapeHtml()` before being inserted into `innerHTML`

> **Why it matters:** This fixes a **Cross-Site Scripting (XSS) vulnerability**. Without escaping, if Claude returned feedback containing something like `<script>alert('hacked')</script>`, it would execute as real JavaScript in the browser. `escapeHtml()` converts all HTML special characters to safe text so nothing gets executed.

---

### Fix 4: `templates/interview.html` — Call `/finalize` when last question is skipped

**What changed:**
- `skipQuestion()` now calls `POST /interview/{id}/finalize` before redirecting to results if the skipped question is the last one

> **Why it matters:** Previously, if the user skipped question 8 (the last one), the interview would never be marked `completed` and the overall score would never be saved. This meant the results page would show an empty or broken state. Now skipping the last question properly closes out the interview before redirecting.

---

## Still To Do (Roadmap from README)

- [ ] Push to GitHub
- [ ] User authentication (login/signup)
- [ ] Support multiple resume uploads per user
- [ ] Export feedback as PDF
- [ ] Progress dashboard showing improvement over time
