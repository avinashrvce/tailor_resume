from io import BytesIO
import re
from typing import List

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader

app = FastAPI(title="Tailor Resume API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "your",
    "have", "been", "will", "about", "after", "before", "their", "there",
    "they", "them", "then", "over", "under", "through", "across", "within",
    "without", "using", "work", "team", "role", "years", "year", "experience",
    "strong", "skills", "responsible", "including", "requires", "required",
    "ability", "able", "support", "related", "based", "such", "also", "more",
    "most", "other", "than", "both", "each", "must", "should", "include",
    "among", "toward", "around", "between", "during", "our", "us", "we",
    "project", "projects", "developer", "developers", "software", "job"
}


def tokenize(text: str) -> List[str]:
    text = text.lower()
    raw_tokens = re.findall(r"[a-zA-Z0-9+.#/-]{2,}", text)
    return [token for token in raw_tokens if token not in STOP_WORDS and len(token) > 2]


def extract_pdf_text(file_bytes: bytes) -> str:
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Resume PDF is empty.")

    try:
        reader = PdfReader(BytesIO(file_bytes))
        pages = []
        for page in reader.pages:
            content = page.extract_text() or ""
            pages.append(content)
        text = "\n".join(pages)
        if not text.strip():
            raise HTTPException(status_code=400, detail="No readable text was found in the PDF.")
        return text
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Unable to read PDF: {str(exc)}") from exc


def compute_ats_score(resume_text: str, job_description: str):
    resume_keywords = set(tokenize(resume_text))
    job_keywords = set(tokenize(job_description))

    if not job_keywords:
        raise HTTPException(status_code=400, detail="Job description is empty or invalid.")

    found = sorted(job_keywords & resume_keywords)
    missing = sorted(job_keywords - resume_keywords)

    if not resume_keywords:
        score = 0
    else:
        coverage = len(found) / len(job_keywords)
        score = round(max(0, min(100, coverage * 100)))

    suggestions = []
    if missing:
        suggestions.append(f"Add keywords such as: {', '.join(missing[:5])}.")
    if "python" in job_keywords and "python" not in resume_keywords:
        suggestions.append("Mention Python in your technical skills and key projects.")
    if "sql" in job_keywords and "sql" not in resume_keywords:
        suggestions.append("Add SQL experience to your skills or project experience.")
    if "aws" in job_keywords and "aws" not in resume_keywords:
        suggestions.append("Include relevant cloud experience if applicable.")
    if not suggestions:
        suggestions.append("Your resume already matches the role closely. Highlight wins and metrics more clearly.")

    return {
        "ats_score": score,
        "keywords_found": found[:10],
        "missing_keywords": missing[:10],
        "suggestions": suggestions[:4],
        "summary": (
            "Strong match" if score >= 80 else "Good match" if score >= 60 else "Needs improvement"
        ),
    }


def create_tailored_resume(resume_text: str, job_description: str) -> str:
    job_tokens = sorted(set(tokenize(job_description)))[:12]
    summary_line = (
        "Results-driven professional with experience in "
        + ", ".join(job_tokens[:5])
        + ". Focused on delivering measurable business outcomes, improving team performance, and aligning work with business objectives."
    )

    skills_line = "Core Skills: " + ", ".join(job_tokens) if job_tokens else "Core Skills: Communication, problem solving, and execution"
    resume_excerpt = re.sub(r"\s+", " ", resume_text)[:1500]

    return (
        "Tailored Resume\n\n"
        "Professional Summary\n"
        f"{summary_line}\n\n"
        f"{skills_line}\n\n"
        "Relevant Experience\n"
        f"{resume_excerpt}\n\n"
        "Suggested improvements: emphasize measurable impact, tailor bullet points to the role, and align keywords with the job description."
    )


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Tailor Resume API"}


@app.post("/analyze")
async def analyze_resume(resume_file: UploadFile = File(...), job_description: str = Form(...)):
    if resume_file is None or resume_file.filename is None:
        raise HTTPException(status_code=400, detail="Resume file is required.")
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description is required.")

    file_bytes = await resume_file.read()
    resume_text = extract_pdf_text(file_bytes)
    result = compute_ats_score(resume_text, job_description)
    return result


@app.post("/tailor")
async def tailor_resume(resume_file: UploadFile = File(...), job_description: str = Form(...)):
    if resume_file is None or resume_file.filename is None:
        raise HTTPException(status_code=400, detail="Resume file is required.")
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description is required.")

    file_bytes = await resume_file.read()
    resume_text = extract_pdf_text(file_bytes)
    tailored_resume = create_tailored_resume(resume_text, job_description)
    return {"tailored_resume": tailored_resume}
