import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "generated"
GENERATED_DIR.mkdir(exist_ok=True)

PDF_SERVER_BASE = os.getenv("PDF_SERVER_BASE", "http://localhost:5000")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")  # optional

# Embedding models
OPENAI_EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
LOCAL_EMBED_MODEL = os.getenv("LOCAL_EMBED_MODEL", "all-MiniLM-L6-v2")

# Rate limit
AI_RATE_LIMIT_PER_MINUTE = int(os.getenv("AI_RATE_LIMIT_PER_MINUTE", "30"))

# Tenacity retry settings
RETRY_ATTEMPTS = int(os.getenv("RETRY_ATTEMPTS", "4"))
RETRY_WAIT_SECONDS = float(os.getenv("RETRY_WAIT_SECONDS", "1.0"))
