<picture>
   <source media="(prefers-color-scheme: dark)" srcset="art/header-dark.png">
   <img alt="Logo for Rate My Interview App" src="art/header-light.png">
</picture>

# AI Interview Assistant

An AI-powered interview preparation app that analyzes your resume, generates tailored interview questions, evaluates your answers, and tracks your progress.

---

## Features

- Upload resume (PDF) and extract key information
- AI analysis of skills, experience, strengths, and gaps
- Auto-generated interview questions based on your resume
- Real-time answer evaluation with detailed feedback
- Progress dashboard with scores over time

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| Frontend | Jinja2 HTML Templates |
| Database | SQLite (via SQLAlchemy) |
| AI | Claude API (Anthropic) |
| PDF Parsing | pdfplumber |
| Deployment | Docker + Docker Compose |

---

## Project Structure

```
ai-interview-assistant/
├── app/
│   ├── main.py               # FastAPI app entry point
│   ├── database.py           # DB engine and session setup
│   ├── models.py             # SQLAlchemy table definitions
│   ├── schemas.py            # Pydantic request/response models
│   ├── services/
│   │   ├── resume_parser.py  # PDF text extraction
│   │   ├── claude_service.py # All Claude API interactions
│   │   └── scoring_service.py# Score aggregation and stats
│   └── routes/
│       ├── resume.py         # /upload endpoint
│       ├── interview.py      # /questions and /answer endpoints
│       └── feedback.py       # /results endpoint
├── templates/
│   ├── index.html            # Dashboard / home
│   ├── upload.html           # Resume upload page
│   ├── interview.html        # Q&A session page
│   └── results.html          # Feedback and scores page
├── static/
│   ├── css/                  # Stylesheets
│   └── js/                   # Client-side scripts
├── uploads/                  # Temporarily stored uploaded PDFs
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── SPEC.md
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/your-username/ai-interview-assistant.git
cd ai-interview-assistant
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:

```
ANTHROPIC_API_KEY=your_api_key_here
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
uvicorn app.main:app --reload
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

---

## Running with Docker

```bash
docker-compose up --build
```

The app will be available at [http://localhost:8000](http://localhost:8000).

---

## User Flow

```
Upload Resume (PDF)
       ↓
Extract Text (pdfplumber)
       ↓
AI Resume Analysis (Claude)
  → Skills, Experience, Strengths, Gaps
       ↓
Generate Interview Questions (Claude)
       ↓
User Answers Questions
       ↓
AI Evaluates Answers (Claude)
  → Score + Detailed Feedback
       ↓
Dashboard — Progress & History
```

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Your Claude API key from console.anthropic.com |
| `DATABASE_URL` | SQLite DB path (default: `sqlite:///./interview.db`) |
| `UPLOAD_DIR` | Directory for uploaded PDFs (default: `uploads/`) |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Dashboard / home page |
| GET | `/upload` | Resume upload page |
| POST | `/resume/upload` | Upload and parse resume |
| GET | `/interview/questions` | Fetch generated questions |
| POST | `/interview/answer` | Submit an answer |
| GET | `/feedback/results` | View scores and feedback |

---

## Roadmap

- [ ] Resume upload and parsing
- [ ] Claude resume analysis
- [ ] Interview question generation
- [ ] Answer evaluation and scoring
- [ ] Progress dashboard
- [ ] User authentication
- [ ] Support for multiple resume uploads
- [ ] Export feedback as PDF

---

## License

MIT
