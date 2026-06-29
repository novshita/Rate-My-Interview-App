import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models import Interview, Question, Answer
from app.services.claude_service import evaluate_answer
from app.services.scoring_service import calculate_overall_score

router = APIRouter()


class AnswerSubmit(BaseModel):
    answer_text: str


@router.get("/{interview_id}/question/{order_num}")
def get_question(interview_id: int, order_num: int, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    question = db.query(Question).filter(
        Question.interview_id == interview_id,
        Question.order_num == order_num,
    ).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    return {
        "id": question.id,
        "question_text": question.question_text,
        "category": question.category,
        "order_num": question.order_num,
        "total_questions": len(interview.questions),
    }


@router.post("/{interview_id}/answer/{order_num}")
def submit_answer(
    interview_id: int,
    order_num: int,
    body: AnswerSubmit,
    db: Session = Depends(get_db),
):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    question = db.query(Question).filter(
        Question.interview_id == interview_id,
        Question.order_num == order_num,
    ).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    analysis = json.loads(interview.resume.analysis) if interview.resume.analysis else {}

    feedback_data = evaluate_answer(question.question_text, body.answer_text, analysis)

    answer = Answer(
        question_id=question.id,
        answer_text=body.answer_text,
        score=feedback_data.get("score"),
        feedback=json.dumps(feedback_data),
    )
    db.add(answer)
    db.commit()

    total = len(interview.questions)
    next_order = order_num + 1

    if next_order > total:
        db.refresh(question)
        all_answers = [q.answer for q in interview.questions if q.answer is not None]
        interview.overall_score = calculate_overall_score(all_answers)
        interview.status = "completed"
        interview.completed_at = datetime.utcnow()
        db.commit()

        return {"next": None, "interview_complete": True, "interview_id": interview_id}

    return {"next": next_order, "interview_complete": False, "interview_id": interview_id}


@router.post("/{interview_id}/finalize")
def finalize_interview(interview_id: int, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    if interview.status == "completed":
        return {"status": "already_completed"}

    all_answers = [q.answer for q in interview.questions if q.answer is not None]
    interview.overall_score = calculate_overall_score(all_answers)
    interview.status = "completed"
    interview.completed_at = datetime.utcnow()
    db.commit()

    return {"status": "completed"}
