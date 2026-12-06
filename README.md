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
- Score ring and per-category breakdown on the results page
- History page listing past interviews and scores

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| Frontend | Jinja2 HTML Templates |
| Database | SQLite (via SQLAlchemy) |
| AI | Ollama (local `llama3.2`) |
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
│   │   ├── claude_service.py # All Ollama (LLM) interactions
│   │   └── scoring_service.py# Score aggregation and stats
│   └── routes/
│       ├── resume.py         # /upload endpoint
│       ├── interview.py      # /questions and /answer endpoints
│       └── feedback.py       # /results endpoint
├── templates/
│   ├── index.html            # Home (role + seniority picker)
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

The defaults work as-is. Install [Ollama](https://ollama.com) and pull the model:

```bash
ollama pull llama3.2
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

On first run, pull the model into the Ollama container:

```bash
docker compose exec ollama ollama pull llama3.2
```

The app will be available at [http://localhost:8000](http://localhost:8000).

---

## User Flow

```
Upload Resume (PDF)
       ↓
Extract Text (pdfplumber)
       ↓
AI Resume Analysis (Ollama)
  → Skills, Experience, Strengths, Gaps
       ↓
Generate Interview Questions (Ollama)
       ↓
User Answers Questions
       ↓
AI Evaluates Answers (Ollama)
  → Score + Detailed Feedback
       ↓
Results — Score & Feedback
```

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OLLAMA_HOST` | Ollama server URL (default: `http://localhost:11434`) |
| `DATABASE_URL` | SQLite DB path (default: `sqlite:///./interview.db`) |
| `UPLOAD_DIR` | Directory for uploaded PDFs (default: `uploads/`) |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home page |
| GET | `/upload` | Resume upload page |
| POST | `/resume/upload` | Upload and parse resume |
| GET | `/interview/{id}/question/{n}` | Fetch question n |
| POST | `/interview/{id}/answer/{n}` | Submit an answer |
| POST | `/interview/{id}/finalize` | End interview early |
| GET | `/results/{id}` | Results page |
| GET | `/history` | List of past interviews and scores |

---

## Roadmap

- [x] Resume upload and parsing
- [x] Ollama resume analysis
- [x] Interview question generation
- [x] Answer evaluation and scoring
- [x] History page
- [ ] User authentication
- [ ] Support for multiple resume uploads
- [ ] Export feedback as PDF

---

## License

MIT
