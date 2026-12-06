from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from contextlib import asynccontextmanager
from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import create_tables, get_db
from app.models import Interview
from app.services.scoring_service import get_score_label
from app.routes import resume, interview, feedback


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="AI Interview Assistant",
    description="Resume-based AI interview preparation app",
    version="1.0.0",
    lifespan=lifespan
)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

app.include_router(resume.router,    prefix="/resume",    tags=["Resume"])
app.include_router(interview.router, prefix="/interview", tags=["Interview"])
app.include_router(feedback.router,  prefix="/feedback",  tags=["Feedback"])


@app.get("/")
def landing():
    return FileResponse("static/landing/index.html")


@app.get("/start")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/upload")
def upload_page(request: Request, role: str = "", seniority: str = ""):
    return templates.TemplateResponse("upload.html", {"request": request, "role": role, "seniority": seniority})


@app.get("/interview/{interview_id}")
def interview_page(request: Request, interview_id: int):
    return templates.TemplateResponse("interview.html", {"request": request, "interview_id": interview_id})


@app.get("/results/{interview_id}")
def results_page(request: Request, interview_id: int):
    return templates.TemplateResponse("results.html", {"request": request, "interview_id": interview_id})


@app.get("/history")
def history_page(request: Request, db: Session = Depends(get_db)):
    interviews = db.query(Interview).order_by(Interview.created_at.desc()).all()
    return templates.TemplateResponse(
        "history.html",
        {"request": request, "interviews": interviews, "label": get_score_label},
    )
