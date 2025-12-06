from fastapi import APIRouter, HTTPException, Depends
from collections import deque
import time
from models.cv_models import CVIn, SimplePDFRequest, MatchRequest
from services import ai_service, pdf_service, matcher_service
import config
# routers/cv_routes.py (append near other endpoints)
from services.analyzer_service import compute_ats_score, formatting_rating, recommend_keywords_from_job, keyword_gap_analysis
from services.matcher_service import load_jobs_from_file, gap_analysis_for_job

router = APIRouter()
_requests_timestamps = deque()

def rate_limit_dependency():
    now = time.time()
    window = 60
    limit = config.AI_RATE_LIMIT_PER_MINUTE
    while _requests_timestamps and _requests_timestamps[0] < now-window:
        _requests_timestamps.popleft()
    if len(_requests_timestamps)>=limit:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    _requests_timestamps.append(now)

@router.post("/generate_cv")
def generate_cv(payload: CVIn, _rl=Depends(rate_limit_dependency)):
    cv_fields = payload.dict()
    summary = ai_service.generate_summary(cv_fields)
    skills_list = [s.strip().lower() for s in payload.skills.split(",") if s.strip()]
    cv_text = (
        f"{payload.full_name}\n{payload.email}\n{payload.phone or ''}\n{payload.location or ''}\n\n"
        f"Summary:\n{summary}\n\nSkills:\n{', '.join(skills_list)}\n\n"
        f"Experience:\n{payload.experience}\n\nEducation:\n{payload.education}\n"
    )
    pdf_url = pdf_service.generate_pdf_file(payload.user_id, payload.full_name, cv_text)
    return {"summary": summary, "skills_array": skills_list, "cv_text": cv_text, "pdf_url": pdf_url}

@router.post("/generate_pdf")
def generate_pdf(req: SimplePDFRequest):
    try:
        url = pdf_service.generate_pdf_file(req.user_id, req.full_name, req.content)
        return {"pdf_url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/match_jobs")
def match_jobs(req: MatchRequest):
    if req.skills:
        cvtext = "Skills: " + ", ".join(req.skills)
    elif req.cv_text:
        cvtext = req.cv_text
    else:
        raise HTTPException(status_code=400, detail="Provide skills or cv_text")
    results = matcher_service.match_jobs_by_text(cvtext, top_k=(req.top_k or 5))
    return {"matches": results}




@router.post("/analyze_cv")
def analyze_cv(payload: dict):
    """
    Accepts a payload with at least 'cv_text' and optionally 'job_id' or 'job_text'.
    Returns ATS score, formatting rating, and keyword recommendations (if job provided).
    """
    cv_text = payload.get("cv_text") or payload.get("cv_text_raw") or ""
    job_text = payload.get("job_text")
    job_id = payload.get("job_id")

    ats = compute_ats_score(cv_text, important_keywords=None)
    fmt = formatting_rating(cv_text)
    out = {"ats": ats, "formatting": fmt}

    # If job_text provided, provide keyword recommendations and gap analysis
    if job_text:
        keywords = recommend_keywords_from_job(job_text, top_n=12)
        gap = keyword_gap_analysis(job_text, cv_text, top_n=12)
        out["job_keywords"] = keywords
        out["gap_analysis"] = gap
    elif job_id:
        try:
            gap = gap_analysis_for_job(job_id, cv_text, top_n=12)
            out["gap_analysis"] = gap
            out["job_id"] = job_id
        except Exception as e:
            out["gap_error"] = str(e)

    return out

@router.get("/jobs")
def list_jobs_endpoint():
    return {"jobs": load_jobs_from_file()}
