from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# ---------------------------------------------------------------------------
# Resume
# ---------------------------------------------------------------------------

class ResumeUploadResponse(BaseModel):
    id: int
    filename: str
    analysis: dict
    uploaded_at: datetime

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Question
# ---------------------------------------------------------------------------

class QuestionResponse(BaseModel):
    id: int
    question_text: str
    category: Optional[str]
    order_num: int

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Interview
# ---------------------------------------------------------------------------

class InterviewCreate(BaseModel):
    resume_id: int


class InterviewResponse(BaseModel):
    id: int
    resume_id: int
    status: str
    overall_score: Optional[float]
    created_at: datetime
    completed_at: Optional[datetime]
    questions: List[QuestionResponse] = []

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Answer
# ---------------------------------------------------------------------------

class AnswerSubmit(BaseModel):
    question_id: int
    answer_text: str


class AnswerFeedback(BaseModel):
    strengths: List[str]
    improvements: List[str]
    suggestion: str


class AnswerResponse(BaseModel):
    id: int
    question_id: int
    answer_text: str
    score: Optional[float]
    feedback: Optional[AnswerFeedback]
    answered_at: datetime

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Results (full interview summary)
# ---------------------------------------------------------------------------

class QuestionWithAnswer(BaseModel):
    question: QuestionResponse
    answer: Optional[AnswerResponse]


class ResultsResponse(BaseModel):
    interview_id: int
    overall_score: Optional[float]
    status: str
    completed_at: Optional[datetime]
    questions_with_answers: List[QuestionWithAnswer]
