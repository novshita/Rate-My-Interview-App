import re
import json
import ollama
from fastapi import HTTPException

MODEL = "llama3.2"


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

    raise HTTPException(status_code=500, detail="AI returned an unexpected format. Please try again.")


# ---------------------------------------------------------------------------
# 1. Resume Analysis
# ---------------------------------------------------------------------------

def analyze_resume(resume_text: str) -> dict:
    response = ollama.chat(
        model=MODEL,
        format="json",
        messages=[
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
        ]
    )
    return _parse_json_response(response['message']['content'])


# ---------------------------------------------------------------------------
# 2. Question Generation
# ---------------------------------------------------------------------------

def generate_questions(analysis: dict) -> list:
    analysis_text = json.dumps(analysis, indent=2)

    response = ollama.chat(
        model=MODEL,
        format="json",
        messages=[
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
        ]
    )
    result = _parse_json_response(response['message']['content'])
    # Handle both {"questions": [...]} and bare [...] responses
    if isinstance(result, dict) and "questions" in result:
        return result["questions"]
    if isinstance(result, list):
        return result
    raise HTTPException(status_code=500, detail="AI returned an unexpected format. Please try again.")


# ---------------------------------------------------------------------------
# 3. Answer Evaluation
# ---------------------------------------------------------------------------

def evaluate_answer(question: str, answer: str, analysis: dict) -> dict:
    context_text = json.dumps(analysis, indent=2)

    response = ollama.chat(
        model=MODEL,
        format="json",
        messages=[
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
        ]
    )
    return _parse_json_response(response['message']['content'])
