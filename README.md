# Rate My Interview

Practice interviews that talk back. Upload your resume, pick a role and level, and a **local** LLM (Ollama, `llama3.2`) writes eight questions around your own experience, then scores and critiques every answer. Nothing leaves your machine.

![Rate My Interview demo: log in, upload a resume, answer a question, get scored feedback and a results report](docs/demo.gif)

*From resume upload to scored feedback in about ten seconds of footage. A real run against a local `llama3.2`, sped up.*

## Features

- **Resume-aware questions**: your PDF is parsed and analysed (skills, experience, strengths, gaps), and eight questions are generated from that analysis.
- **Answer scoring**: each answer gets a score out of 10 with strengths, improvements and a suggested approach.
- **Results page**: overall score ring, per-category breakdown (Technical, Behavioral, Situational, Experience) and a question-by-question review.
- **History**: every past session with its date, status and score; unfinished ones can be resumed.
- **Private by design**: the model runs locally through Ollama; resumes stay in `uploads/`.
- **Fallback mode**: if Ollama is unreachable, the app uses simple template questions and feedback instead of failing (see [Limitations](#limitations)).

## Screenshots

![Landing page](docs/screenshots/landing.png)

| Set up | Interview |
|---|---|
| ![Set up](docs/screenshots/setup.png) | ![Interview](docs/screenshots/interview.png) |

| Login | History |
|---|---|
| ![Login](docs/screenshots/login.png) | ![History](docs/screenshots/history.png) |

![Results](docs/screenshots/results.png)

## Tech stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python 3.11+) |
| Frontend | Static HTML pages in `static/` calling the JSON API; `templates/history.html` is server-rendered with Jinja2 |
| Database | SQLite via SQLAlchemy |
| AI | Ollama, model `llama3.2` |
| PDF parsing | pdfplumber |
| Deployment | Docker + Docker Compose |

## Quick start

### 1. Install and start Ollama

Install [Ollama](https://ollama.com), then in a terminal that you leave open:

```bash
ollama serve
```

In a second terminal:

```bash
ollama pull llama3.2
```

### 2. Run the app

```bash
git clone https://github.com/novshita/Rate-My-Interview-App.git
cd Rate-My-Interview-App

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env        # defaults work as-is
uvicorn app.main:app --reload
```

Open <http://localhost:8000>.

> The first request after starting Ollama can take a minute while the model loads. Analysis and question generation take roughly 10-15 seconds; on CPU-only machines expect longer.

## Run with Docker

```bash
docker compose up --build
docker compose exec ollama ollama pull llama3.2   # first run only
```

The app is served at <http://localhost:8000>. The database lives in the `app_db` volume and the model in `ollama_data`.

## How it works

```
Landing → Log in (demo) → Set up (role, level, resume PDF)
                              ↓
              pdfplumber extracts the resume text
                              ↓
        Ollama analyses it → generates 8 questions
                              ↓
        Interview: answer or skip, one question at a time
                              ↓
        Ollama scores each answer (score, strengths, improvements)
                              ↓
        Results: overall score, categories, per-question feedback
```

Log in is a **demo gate only**: it stores an email in the browser's `localStorage` and does not authenticate anyone. Do not expose the app publicly without adding real authentication.

## Pages

| Route | Page |
|-------|------|
| `/` | Landing page |
| `/login` | Demo login |
| `/setup` | Choose role and level, upload resume |
| `/interview/{id}` | Question-and-answer session |
| `/results/{id}` | Score and feedback |
| `/history` | Past interviews |

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/resume/upload` | Form fields `file` (PDF, max 5 MB), `role`, `seniority`. Returns `{interview_id}` |
| GET | `/interview/{id}/question/{n}` | Fetch question `n` |
| POST | `/interview/{id}/answer/{n}` | Body `{"answer_text": "..."}`. Returns `{next, interview_complete, interview_id}` |
| POST | `/interview/{id}/finalize` | Finish early and compute the score |
| GET | `/feedback/{id}` | Overall score, category scores and per-question feedback |

Interactive docs are available at <http://localhost:8000/docs> while the app is running.

## Configuration

Set in `.env` (see `.env.example`):

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./interview.db` |
| `UPLOAD_DIR` | Where uploaded PDFs are stored | `uploads/` |
| `OLLAMA_HOST` | Ollama server URL, read by the `ollama` client | `http://localhost:11434` |

## Project structure

```
.
├── app/
│   ├── main.py               # FastAPI app and page routes
│   ├── database.py           # Engine and session
│   ├── models.py             # Resume, Interview, Question, Answer
│   ├── schemas.py            # Pydantic models
│   ├── routes/               # resume, interview, feedback endpoints
│   └── services/
│       ├── resume_parser.py  # PDF validation and text extraction
│       ├── claude_service.py # Ollama calls and fallbacks
│       └── scoring_service.py
├── static/
│   ├── landing/              # Landing page, runtime and fonts
│   ├── pages/                # login, setup, interview, results
│   └── logo.svg
├── templates/history.html    # Server-rendered history page
├── design/                   # Original design mockups (not served)
├── docs/                     # SPEC, project notes, screenshots
├── tests/
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Tests

```bash
python -m unittest tests.test_claude_service
```

Coverage is minimal: one test of the resume-analysis fallback.

## Limitations

- **Fallback questions are generic.** If Ollama is down, the app silently switches to template questions and canned feedback. Check the server log for `using local fallback payload`.
- **Small-model quality.** `llama3.2` can occasionally invent details that are not in your resume or return malformed output.
- **No real authentication**, and the history page lists every interview in the database.
- **PDF resumes only**, up to 5 MB, one per interview.

## Roadmap

- [x] Resume upload and parsing
- [x] Resume analysis and question generation
- [x] Answer scoring and feedback
- [x] Redesigned frontend and history page
- [ ] Real user accounts
- [ ] Visible error when Ollama is unavailable
- [ ] Stricter prompts to stop invented details
- [ ] Export feedback as PDF

## License

MIT
