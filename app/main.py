from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from contextlib import asynccontextmanager

from app.database import create_tables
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
