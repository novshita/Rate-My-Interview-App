from typing import List, Optional
from app.models import Answer, Interview


def calculate_overall_score(answers: List[Answer]) -> Optional[float]:
    scored = [a.score for a in answers if a.score is not None]
    if not scored:
        return None
    return round(sum(scored) / len(scored), 2)


def get_score_label(score: Optional[float]) -> str:
    if score is None:
        return "N/A"
    if score >= 8.5:
        return "Excellent"
    if score >= 7.0:
        return "Good"
    if score >= 5.0:
        return "Average"
    return "Needs Improvement"


def get_category_scores(answers: List[Answer]) -> dict:
    category_map: dict[str, list[float]] = {}

    for answer in answers:
        if answer.score is None:
            continue
        question = answer.question
        category = question.category or "general"
        category_map.setdefault(category, []).append(answer.score)

    return {
        category: round(sum(scores) / len(scores), 2)
        for category, scores in category_map.items()
    }


def get_interview_summary(interview: Interview) -> dict:
    answers = [q.answer for q in interview.questions if q.answer is not None]
    overall = calculate_overall_score(answers)

    return {
        "interview_id": interview.id,
        "status": interview.status,
        "overall_score": overall,
        "score_label": get_score_label(overall),
        "total_questions": len(interview.questions),
        "answered": len(answers),
        "category_scores": get_category_scores(answers),
        "created_at": interview.created_at,
        "completed_at": interview.completed_at,
    }


def get_progress_stats(interviews: List[Interview]) -> dict:
    completed = [i for i in interviews if i.overall_score is not None]

    if not completed:
        return {
            "total_interviews": len(interviews),
            "completed_interviews": 0,
            "average_score": None,
            "best_score": None,
            "latest_score": None,
            "trend": [],
        }

    scores = [i.overall_score for i in completed]

    trend = [
        {
            "interview_id": i.id,
            "score": i.overall_score,
            "date": i.completed_at or i.created_at,
        }
        for i in sorted(completed, key=lambda x: x.created_at)
    ]

    return {
        "total_interviews": len(interviews),
        "completed_interviews": len(completed),
        "average_score": round(sum(scores) / len(scores), 2),
        "best_score": max(scores),
        "latest_score": scores[-1],
        "trend": trend,
    }
