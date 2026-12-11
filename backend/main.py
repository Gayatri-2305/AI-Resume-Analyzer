import os
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from services.parser import extract_text
from services.analyzer import analyze_resume
from database import save_analysis, get_recent_analyses

load_dotenv()

app = FastAPI(
    title="AI Resume Analyzer API",
    description="Analyze a resume against a job description and identify skill gaps.",
    version="1.0.0",
)

origins = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


@app.get("/")
def root():
    return {"message": "AI Resume Analyzer API is running", "docs": "/docs"}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    candidate_name: Optional[str] = Form(default=""),
):
    if resume.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Please upload a PDF or DOCX file.")

    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    content = await resume.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File is too large. Maximum size is 5 MB.")

    try:
        resume_text = extract_text(content, resume.filename or "")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if len(resume_text.strip()) < 40:
        raise HTTPException(
            status_code=400,
            detail="Not enough readable text was found. Try a text-based PDF or DOCX file.",
        )

    result = analyze_resume(resume_text, job_description)
    result["candidate_name"] = candidate_name.strip() or "Candidate"
    result["filename"] = resume.filename
    result["created_at"] = datetime.now(timezone.utc).isoformat()

    # Saving is optional: analysis still works if MongoDB is not configured.
    result["saved_to_database"] = save_analysis(result)
    return result


@app.get("/api/history")
def history():
    return {"items": get_recent_analyses(limit=20)}
