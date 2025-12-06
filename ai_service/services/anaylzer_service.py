# services/analyzer_service.py
import re
from typing import Dict, Any, List, Tuple
from collections import Counter
import math

# Basic ATS checks and heuristics (offline, deterministic).

def compute_ats_score(cv_text: str, important_keywords: List[str]=None) -> Dict[str, Any]:
    """
    Returns a dict: { score: int (0-100), found_keywords: [...], missing_keywords: [...] , details: {...} }
    Uses simple heuristics:
      - presence of contact info
      - presence of skills section
      - length / density
      - keyword matches
    """
    txt = (cv_text or "").lower()
    words = re.findall(r'\w+', txt)
    unique = set(words)
    length = len(words)

    # contact
    has_email = "@" in txt and re.search(r'\S+@\S+\.\S+', txt) is not None
    has_phone = re.search(r'\+?\d[\d \-\(\)]{6,}\d', txt) is not None
    has_skills_section = "skills" in txt

    # baseline score
    score = 50
    if has_email: score += 10
    if has_phone: score += 8
    if has_skills_section: score += 7
    # length adjustments
    if length < 80:
        score -= 12
    elif length > 400:
        score += 5

    # keyword matching
    important_keywords = important_keywords or []
    found = []
    missing = []
    for kw in important_keywords:
        if kw.lower() in txt:
            found.append(kw)
            score += 2
        else:
            missing.append(kw)
            score -= 1

    score = max(0, min(100, int(score)))
    details = {
        "length_words": length,
        "has_email": has_email,
        "has_phone": has_phone,
        "has_skills_section": has_skills_section
    }
    return {"score": score, "found_keywords": found, "missing_keywords": missing, "details": details}


def recommend_keywords_from_job(job_text: str, top_n: int = 10) -> List[str]:
    """
    Extract candidate keywords from a job posting using frequency heuristics.
    Returns top N tokens (lowercased) excluding stopwords.
    """
    stopwords = set([
        "and","or","the","a","an","with","to","of","in","on","for","using","experience","skills","years","work"
    ])
    tokens = re.findall(r'\w+', (job_text or "").lower())
    tokens = [t for t in tokens if t not in stopwords and len(t) > 1]
    counts = Counter(tokens)
    most = [t for t, _ in counts.most_common(top_n)]
    return most


def formatting_rating(cv_text: str) -> Dict[str, Any]:
    """
    Simple formatting rating (0-100) based on heuristics:
      - presence of sections (Summary, Skills, Experience, Education)
      - presence of bullets / separators
      - line length variety
    """
    txt = cv_text or ""
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    sections = ["summary", "skills", "experience", "education"]
    found_sections = {s: s in txt.lower() for s in sections}
    bullets = any(l.startswith("-") or l.startswith("•") or l.startswith("*") for l in lines)
    avg_line_len = sum(len(l) for l in lines) / (len(lines) or 1)
    score = 50
    score += sum(10 for v in found_sections.values() if v)
    score += 10 if bullets else -5
    if avg_line_len > 120:
        score -= 10
    elif avg_line_len < 40:
        score += 5
    score = max(0, min(100, score))
    return {"format_score": int(score), "found_sections": found_sections, "bullets_detected": bullets, "avg_line_len": avg_line_len}


def keyword_gap_analysis(job_text: str, cv_text: str, top_n:int = 10) -> Dict[str, Any]:
    """
    Returns which keywords from the job are present in the CV and which are missing.
    Also suggests top keywords for the CV to add.
    """
    job_keywords = recommend_keywords_from_job(job_text, top_n=top_n)
    cv_lower = (cv_text or "").lower()
    present = [k for k in job_keywords if k in cv_lower]
    missing = [k for k in job_keywords if k not in cv_lower]
    # simple suggestions: expand missing keywords into short advice strings
    suggestions = [f"Include '{k}' in your skills or experience to match job requirements." for k in missing]
    return {"job_keywords": job_keywords, "present": present, "missing": missing, "suggestions": suggestions}

