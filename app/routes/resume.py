import os
import uuid
import shutil
import json
from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Resume, Interview, Question
from app.services.resume_parser import parse_resume
from app.services.claude_service import analyze_resume, generate_questions

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    role: str = Form(...),
    seniority: str = Form(...),
    db: Session = Depends(get_db),
):
    # Save file to disk with a UUID name to prevent path traversal
    safe_name = f"{uuid.uuid4().hex}_{os.path.basename(file.filename)}"
    file_path = os.path.join(UPLOAD_DIR, safe_name)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Extract text
    extracted_text = parse_resume(file_path, file.filename)

    # Analyze with Claude
    analysis = analyze_resume(extracted_text)
    # Inject role/seniority so question generation can use them
    analysis["target_role"] = role
    analysis["seniority"] = seniority

    # Save resume
    resume = Resume(
        filename=file.filename,
        file_path=file_path,
        extracted_text=extracted_text,
        analysis=json.dumps(analysis),
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    # Generate questions
    questions_data = generate_questions(analysis)

    # Create interview
    interview = Interview(
        resume_id=resume.id,
        role=role,
        seniority=seniority,
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)

    # Save questions
    for i, q in enumerate(questions_data):
        question = Question(
            interview_id=interview.id,
            question_text=q["question_text"],
            category=q.get("category"),
            order_num=i + 1,
        )
        db.add(question)
    db.commit()

    return {"interview_id": interview.id}
