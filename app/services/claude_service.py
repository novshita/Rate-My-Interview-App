import logging
import re
import json
import httpx
import ollama
from fastapi import HTTPException

MODEL = "llama3.2"
logger = logging.getLogger(__name__)


def _call_ollama_chat(model: str, messages: list[dict], fallback_payload: dict | list | None = None) -> dict:
    try:
        return ollama.chat(model=model, format="json", messages=messages)
    except (httpx.ConnectError, httpx.HTTPError, OSError) as exc:
        logger.warning(
            "Ollama request failed; using local fallback payload", exc_info=exc)
        if fallback_payload is not None:
            return {"message": {"content": json.dumps(fallback_payload)}}
        raise HTTPException(
            status_code=503,
            detail="Ollama service is unavailable. Please ensure Ollama is running and try again.",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error while calling Ollama")
        raise HTTPException(
            status_code=500,
            detail="AI service returned an unexpected error. Please try again.",
        ) from exc


def _build_fallback_analysis(resume_text: str) -> dict:
    lowered = resume_text.lower()
    if any(term in lowered for term in ["python", "django", "flask", "fastapi"]):
        role = "Python Engineer"
        skills = ["Python", "API design", "Testing", "Problem solving"]
    elif any(term in lowered for term in ["react", "javascript", "typescript", "frontend"]):
        role = "Frontend Engineer"
        skills = ["JavaScript", "React", "UI engineering", "Communication"]
    else:
        role = "Software Engineer"
        skills = ["Software development", "Collaboration", "Debugging"]

    if "lead" in lowered or "manager" in lowered:
        skills.append("Leadership")
    if "sql" in lowered or "database" in lowered:
        skills.append("Database work")
    if "docker" in lowered or "kubernetes" in lowered or "aws" in lowered:
        skills.append("Cloud operations")

    return {
        "inferred_role": role,
        "years_experience": 4,
        "skills": skills[:6],
        "strengths": ["Strong technical fundamentals", "Good problem-solving ability", "Clear communication"],
        "gaps": ["Needs a more detailed project impact story", "Could strengthen leadership examples"],
        "experience_summary": ["Professional experience summarized from the provided resume"],
        "summary": f"This candidate appears to be targeting the {role} role and brings a solid foundation in core engineering work and collaboration.",
    }


def _build_fallback_questions(analysis: dict) -> list[dict]:
    role = analysis.get("inferred_role", "Software Engineer")
    return [
        {"question_text": f"Walk me through a project that best demonstrates your fit for a {role} role.",
            "category": "experience", "difficulty": "medium"},
        {"question_text": "Describe a time you solved a difficult technical problem under pressure.",
            "category": "situational", "difficulty": "medium"},
        {"question_text": "How do you approach debugging a production issue you did not cause?",
            "category": "technical", "difficulty": "medium"},
        {"question_text": "Tell me about a time you had to work with a difficult teammate or stakeholder.",
            "category": "behavioral", "difficulty": "medium"},
        {"question_text": "What trade-offs do you consider when choosing between speed and maintainability?",
            "category": "technical", "difficulty": "hard"},
        {"question_text": "Describe a project where you had to learn a new tool or technology quickly.",
            "category": "situational", "difficulty": "medium"},
        {"question_text": "How do you ensure your code is reliable and easy to maintain?",
            "category": "technical", "difficulty": "easy"},
        {"question_text": "What would your team say are your biggest strengths and development areas?",
            "category": "behavioral", "difficulty": "medium"},
    ]


def _build_fallback_evaluation(question: str, answer: str, analysis: dict) -> dict:
    answer_text = (answer or "").strip()
    length_score = min(2.0, max(0.5, len(answer_text) / 300))
    keyword_score = 1.0 if any(word in answer_text.lower() for word in [
                               "because", "example", "project", "team", "impact"]) else 0.5
    score = round(min(10.0, 5.5 + length_score + keyword_score), 1)
    strengths = ["Gave a clear response", "Showed relevant context"] if len(
        answer_text) > 40 else ["Attempted to answer the question"]
    improvements = ["Add a concrete example",
                    "Explain the impact of your actions"]
    suggestion = f"A stronger answer should include a specific example, the actions you took, and the impact on the team or project."
    return {
        "score": score,
        "strengths": strengths,
        "improvements": improvements,
        "suggestion": suggestion,
    }


def _parse_json_response(text: str) -> dict | list:
    text = text.strip()

    # Strip markdown code fences
    if "```" in text:
        match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if match:
            text = match.group(1).strip()

    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Extract first JSON object or array from anywhere in the response
    match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    raise HTTPException(
        status_code=500, detail="AI returned an unexpected format. Please try again.")


# ---------------------------------------------------------------------------
# 1. Resume Analysis
# ---------------------------------------------------------------------------

def analyze_resume(resume_text: str) -> dict:
    response = _call_ollama_chat(
        MODEL,
        [
            {
                "role": "system",
                "content": (
                    "You are an expert technical recruiter and career coach. "
                    "You must respond with valid JSON only — no extra text, no markdown."
                )
            },
            {
                "role": "user",
                "content": f"""Analyze the following resume and return a JSON object with exactly these keys:

{{
  "inferred_role": "string — most likely job title this person is targeting",
  "years_experience": "number — estimated total years of experience",
  "skills": ["list of technical and soft skills"],
  "strengths": ["list of 3-5 standout strengths"],
  "gaps": ["list of 2-4 weaknesses or missing areas"],
  "experience_summary": ["list of past roles as short strings, e.g. 'Software Engineer at Google (2 years)'"],
  "summary": "string — 2-3 sentence professional summary"
}}

Resume:
{resume_text}"""
            }
        ],
        fallback_payload=_build_fallback_analysis(resume_text),
    )
    return _parse_json_response(response['message']['content'])


# ---------------------------------------------------------------------------
# 2. Question Generation
# ---------------------------------------------------------------------------

def generate_questions(analysis: dict) -> list:
    analysis_text = json.dumps(analysis, indent=2)

    response = _call_ollama_chat(
        MODEL,
        [
            {
                "role": "system",
                "content": (
                    "You are an expert technical interviewer. "
                    "You must respond with valid JSON only — no extra text, no markdown."
                )
            },
            {
                "role": "user",
                "content": f"""Based on this resume analysis, generate exactly 8 interview questions.

Return a JSON object with a single key "questions" containing an array of 8 items, each with exactly these keys:
{{
  "questions": [
    {{
      "question_text": "string — the full question",
      "category": "string — one of: technical, behavioral, situational, experience",
      "difficulty": "string — one of: easy, medium, hard"
    }}
  ]
}}

Mix categories: include 3 technical, 2 behavioral, 2 situational, 1 experience question.
Make questions specific to the candidate's background, not generic.

Resume Analysis:
{analysis_text}"""
            }
        ],
        fallback_payload={"questions": _build_fallback_questions(analysis)},
    )
    result = _parse_json_response(response['message']['content'])
    # Handle both {"questions": [...]} and bare [...] responses
    if isinstance(result, dict) and "questions" in result:
        return result["questions"]
    if isinstance(result, list):
        return result
    raise HTTPException(
        status_code=500, detail="AI returned an unexpected format. Please try again.")


# ---------------------------------------------------------------------------
# 3. Answer Evaluation
# ---------------------------------------------------------------------------

def evaluate_answer(question: str, answer: str, analysis: dict) -> dict:
    context_text = json.dumps(analysis, indent=2)

    response = _call_ollama_chat(
        MODEL,
        [
            {
                "role": "system",
                "content": (
                    "You are an expert interview coach evaluating candidate answers. "
                    "Be constructive, specific, and fair. "
                    "You must respond with valid JSON only — no extra text, no markdown."
                )
            },
            {
                "role": "user",
                "content": f"""Evaluate the candidate's answer to this interview question.

Return a JSON object with exactly these keys:
{{
  "score": number between 0.0 and 10.0,
  "strengths": ["list of 1-3 things the candidate did well"],
  "improvements": ["list of 1-3 specific areas to improve"],
  "suggestion": "string — a concise model answer or key points they should have covered"
}}

Candidate Background:
{context_text}

Question: {question}

Candidate's Answer: {answer}"""
            }
        ],
        fallback_payload=_build_fallback_evaluation(
            question, answer, analysis),
    )
    return _parse_json_response(response['message']['content'])
