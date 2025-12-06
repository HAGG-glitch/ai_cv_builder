from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Routers
from routers.cv_routes import router as cv_router
from routers.admin_routes import router as admin_router

# Ensure data folder exists (for jobs.json)
import os

os.makedirs("data", exist_ok=True)

app = FastAPI(
    title="AI CV Builder & Job Matcher API",
    description="Backend for CV generation, AI analysis, PDF export, and job matching.",
    version="1.0.0"
)

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Change to your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Routers
# -----------------------------
app.include_router(cv_router)        # CV generation, PDF, AI features, ATS analysis
app.include_router(admin_router)     # Admin job uploads + job dashboard

# -----------------------------
# Root endpoint
# -----------------------------
@app.get("/")
def home():
    return {
        "message": "AI CV Builder API is running",
        "status": "ok",
        "routes": [
            "/cv/generate_cv",
            "/cv/generate_pdf",
            "/cv/analyze_cv",
            "/cv/jobs",
            "/admin/upload_job",
            "/admin/list_jobs"
        ]
    }


# -----------------------------
# Start command (dev)
# -----------------------------
# Run with:
# uvicorn main:app --reload --port 5000
