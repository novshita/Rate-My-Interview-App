import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Interview
from app.services.scoring_service import get_interview_summary, get_score_label

router = APIRouter()


@router.get("/{interview_id}")
def get_feedback(interview_id: int, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    questions_with_answers = []
    for q in sorted(interview.questions, key=lambda x: x.order_num):
        answer = q.answer
        feedback = json.loads(answer.feedback) if answer and answer.feedback else None
        questions_with_answers.append({
            "question_id": q.id,
            "order_num": q.order_num,
            "question_text": q.question_text,
            "category": q.category,
            "answer_text": answer.answer_text if answer else None,
            "score": answer.score if answer else None,
            "feedback": feedback,
        })

    summary = get_interview_summary(interview)

    return {
        "interview_id": interview.id,
        "role": interview.role,
        "seniority": interview.seniority,
        "overall_score": interview.overall_score,
        "score_label": get_score_label(interview.overall_score),
        "status": interview.status,
        "category_scores": summary["category_scores"],
        "questions": questions_with_answers,
    }
