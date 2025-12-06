# routers/admin_routes.py
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import List, Dict, Any
from pathlib import Path
import json
from models.job_models import JobIn, JobOut
from services.matcher_service import _ensure_jobs_file, load_jobs_from_file

router = APIRouter(prefix="/admin", tags=["admin"])
JOBS_FILE = Path.cwd() / "data" / "jobs.json"

@router.post("/upload_job")
async def upload_job(job: JobIn):
    """
    Add a single job to the jobs.json file. Returns the job with assigned ID.
    """
    _ensure_jobs_file()
    jobs = load_jobs_from_file()
    next_id = max([j.get("id",0) for j in jobs], default=0) + 1
    job_obj = job.dict()
    job_obj["id"] = next_id
    jobs.append(job_obj)
    with open(JOBS_FILE, "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)
    return {"status":"ok", "job": job_obj}

@router.get("/list_jobs")
def list_jobs():
    _ensure_jobs_file()
    return {"jobs": load_jobs_from_file()}

@router.post("/upload_jobs_file")
async def upload_jobs_file(file: UploadFile = File(...)):
    """
    Upload a JSON file with an array of job objects matching JobIn schema.
    """
    content = await file.read()
    try:
        data = json.loads(content)
        if not isinstance(data, list):
            raise ValueError("Expected a list of jobs")
        _ensure_jobs_file()
        with open(JOBS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return {"status":"ok", "count": len(data)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
