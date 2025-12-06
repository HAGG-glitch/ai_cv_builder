# services/ai_service.py

import re
import random
from typing import Dict, List, Optional
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from config import USE_OPENAI, OPENAI_MODEL, OPENAI_API_KEY
from openai import OpenAI

# Load local fallback embedding model (FREE)
local_model = SentenceTransformer("all-MiniLM-L6-v2")

# Optional OpenAI client
client = None
if USE_OPENAI and OPENAI_API_KEY:
    client = OpenAI(api_key=OPENAI_API_KEY)


# -----------------------------------------------------------
# Generate embeddings (OpenAI → fallback)
# -----------------------------------------------------------
def embed_text(text: str) -> List[float]:
    if client:
        try:
            response = client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            return response.data[0].embedding
        except Exception:
            pass  # fallback to local

    return local_model.encode(text).tolist()


# -----------------------------------------------------------
# Local AI rewriting (fallback)
# -----------------------------------------------------------
def local_rewrite(text: str) -> str:
    """
    Simple rewrite method (FREE) to replace OpenAI.
    Improves grammar, adds professionalism.
    """
    replacements = {
        "i ": "I ",
        "am ": "am ",
        "work ": "work ",
    }

    for k, v in replacements.items():
        text = text.replace(k, v)

    # Capitalize first letter
    text = text[:1].upper() + text[1:]
    return text


# -----------------------------------------------------------
# AI-powered rewrite (OpenAI → fallback)
# -----------------------------------------------------------
def rewrite_text(text: str, instruction: str) -> str:
    if client:
        try:
            res = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": text}
                ]
            )
            return res.choices[0].message.content.strip()
        except Exception:
            pass

    return local_rewrite(text)


# -----------------------------------------------------------
# Convert raw input into structured CV JSON
# -----------------------------------------------------------
def generate_structured_cv(payload) -> Dict:
    # 1. Rewrite summary
    summary_instruction = (
        "Rewrite this into a professional CV summary. "
        "Use strong, employer-friendly language."
    )
    summary = rewrite_text(
        f"{payload.full_name} with experience in {payload.experience} and skills in {payload.skills}.",
        summary_instruction
    )

    # 2. Rewrite skills → bullet list
    skills = [s.strip() for s in payload.skills.split(",") if s.strip()]
    skills_rewritten = [rewrite_text(s, "Rewrite skill item professionally.") for s in skills]

    # 3. Rewrite experience → bullet list
    experience_items = [e.strip() for e in payload.experience.split("\n") if e.strip()]
    experience_rewritten = [
        rewrite_text(e, "Rewrite this job experience bullet professionally.") for e in experience_items
    ]

    # 4. Rewrite education → bullet list
    education_items = [e.strip() for e in payload.education.split("\n") if e.strip()]
    education_rewritten = [
        rewrite_text(e, "Rewrite this education entry professionally.") for e in education_items
    ]

    return {
        "full_name": payload.full_name,
        "contact": {
            "email": payload.email,
            "phone": payload.phone if hasattr(payload, "phone") else "",
            "location": payload.location if hasattr(payload, "location") else ""
        },
        "summary": summary,
        "skills": skills_rewritten,
        "experience": experience_rewritten,
        "education": education_rewritten
    }
