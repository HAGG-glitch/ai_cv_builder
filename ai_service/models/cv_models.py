# models/cv_models.py
from pydantic import BaseModel
from typing import List, Optional

class CVIn(BaseModel):
    user_id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    skills: str        # comma separated or free text
    experience: str    # free text
    education: str     # free text

class SkillsIn(BaseModel):
    skills: List[str]

class SimplePDFRequest(BaseModel):
    user_id: int
    full_name: str
    content: str

class MatchRequest(BaseModel):
    skills: Optional[List[str]] = None
    cv_text: Optional[str] = None
    top_k: Optional[int] = 5
