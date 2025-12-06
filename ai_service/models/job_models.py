# models/job_models.py
from pydantic import BaseModel
from typing import List, Optional

class JobIn(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    description: str
    required_skills: List[str]
    category: Optional[str] = None  # e.g., "IT", "Business"

class JobOut(JobIn):
    id: int
    score: Optional[float] = None
