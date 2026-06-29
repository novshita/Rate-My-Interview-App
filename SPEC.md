# AI Interview Assistant — Specification

## Overview
A web app that takes a user's resume (PDF), generates tailored interview questions using AI, evaluates their answers in real time, and shows a scored results breakdown.

---

## User Flow

1. **Home (`/`)** — User picks a role and seniority level, clicks "Start Interview"
2. **Upload (`/upload`)** — User uploads a PDF resume; app extracts text, runs AI analysis, generates 8 questions, creates an interview session
3. **Interview (`/interview/{id}`)** — User answers questions one at a time; each answer is evaluated by AI and feedback is shown inline before moving to the next
4. **Results (`/results/{id}`)** — Shows overall score (ring chart), per-category breakdown, and collapsible Q&A with full feedback per question

---

## Question Mix (per interview)
- 3 Technical
- 2 Behavioral
- 2 Situational
- 1 Experience

---

## Scoring
- Each answer scored 0.0–10.0 by the AI
- Overall score = average of all answered questions
- Labels: Excellent (≥8.5), Good (≥7.0), Average (≥5.0), Needs Improvement (<5.0)
- Category scores computed separately

---

## Data Models

| Model     | Key Fields |
|-----------|-----------|
| Resume    | filename, extracted_text, analysis (JSON) |
| Interview | resume_id, role, seniority, status, overall_score |
| Question  | interview_id, question_text, category, order_num |
| Answer    | question_id, answer_text, score, feedback (JSON) |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Home page |
| GET | `/upload` | Upload page |
| GET | `/interview/{id}` | Interview page |
| GET | `/results/{id}` | Results page |
| POST | `/resume/upload` | Upload PDF, analyze, generate questions |
| GET | `/interview/{id}/question/{n}` | Fetch question n |
| POST | `/interview/{id}/answer/{n}` | Submit answer for question n |
| POST | `/interview/{id}/finalize` | Mark interview complete (called on skip of last question) |
| GET | `/feedback/{id}` | Full results + per-question feedback |

---

## AI Backend
Uses Ollama locally with `llama3.2`. The service is in `app/services/claude_service.py`.
Three calls per interview session: resume analysis, question generation, and one answer evaluation per question submitted.
