from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
from services.ai_service import local_embed, ai_available
from typing import Tuple
from pathlib import Path
import json
from services import analyzer_service


# Sample job database
SAMPLE_JOBS: List[Dict[str, Any]] = [
    {"id":1,"title":"Backend Python Developer","company":"Acme Tech","description":"Python, FastAPI, PostgreSQL, REST APIs","required_skills":["python","fastapi","postgresql"]},
    {"id":2,"title":"Frontend React Engineer","company":"BrightApps","description":"React, TypeScript, TailwindCSS","required_skills":["react","typescript","javascript"]},
    {"id":3,"title":"Data Analyst","company":"Insight Labs","description":"Python, pandas, SQL, dashboards","required_skills":["python","pandas","sql"]},
    {"id":4,"title":"DevOps Engineer","company":"CloudFlow","description":"Docker, Kubernetes, Terraform, CI/CD","required_skills":["docker","kubernetes","terraform"]},
    {"id":5,"title":"Junior Java Developer","company":"LegacySoft","description":"Java applications, Spring basics","required_skills":["java","spring"]}
]

# TF-IDF structures
_tfidf_vectorizer = None
_job_tfidf_matrix = None
_job_texts = []
_job_embeddings = None

def _build_job_corpus():
    global _tfidf_vectorizer, _job_tfidf_matrix, _job_texts, _job_embeddings
    _job_texts = [f"{j['title']} {j['description']} Skills: {', '.join(j['required_skills'])}" for j in SAMPLE_JOBS]
    _tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
    _job_tfidf_matrix = _tfidf_vectorizer.fit_transform(_job_texts)
    _job_embeddings = np.array(local_embed(_job_texts))

def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a)*np.linalg.norm(b)
    return float(np.dot(a,b)/denom) if denom>0 else 0.0

def match_jobs_by_text(cv_text: str, top_k:int=5) -> List[Dict[str,Any]]:
    global _tfidf_vectorizer,_job_tfidf_matrix,_job_embeddings
    if _tfidf_vectorizer is None:
        _build_job_corpus()
    # TF-IDF similarity
    q_vec = _tfidf_vectorizer.transform([cv_text])
    tfidf_scores = (_job_tfidf_matrix.dot(q_vec.T).toarray().flatten()).tolist()
    # Embedding similarity
    q_emb = np.array(local_embed([cv_text]))[0]
    emb_scores = [cosine_sim(q_emb, je) for je in _job_embeddings]
    combined = []
    for i, job in enumerate(SAMPLE_JOBS):
        score = 0.45*(tfidf_scores[i]/(max(tfidf_scores) if max(tfidf_scores)>0 else 1)) + 0.55*emb_scores[i]
        combined.append({**job,"score":round(score,4)})
    return sorted(combined, key=lambda x: x["score"], reverse=True)[:top_k]

# Initialize at startup
def startup():
    _build_job_corpus()

JOBS_DATA_FILE = Path.cwd() / "data" / "jobs.json"

def _ensure_jobs_file():
    JOBS_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not JOBS_DATA_FILE.exists():
        # write default SAMPLE_JOBS
        with open(JOBS_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(SAMPLE_JOBS, f, ensure_ascii=False, indent=2)

def load_jobs_from_file():
    _ensure_jobs_file()
    with open(JOBS_DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def job_text(job: Dict[str, Any]) -> str:
    return f"{job.get('title','')} {job.get('description','')} {' '.join(job.get('required_skills',[]))}"

def gap_analysis_for_job(job_id: int, cv_text: str, top_n:int=10) -> Dict[str, Any]:
    jobs = load_jobs_from_file()
    job = next((j for j in jobs if int(j.get("id", -1))==int(job_id)), None)
    if job is None:
        raise ValueError("Job not found")
    jt = job_text(job)
    # use analyzer_service
    from services.analyzer_service import keyword_gap_analysis  # pyright: ignore[reportMissingImports]
    return keyword_gap_analysis(jt, cv_text, top_n=top_n)