# services/pdf_service.py
import os
import re
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, ListFlowable, ListItem
from config import GENERATED_DIR, PDF_SERVER_BASE

# Ensure output directory exists
GENERATED_DIR.mkdir(exist_ok=True)

def safe_filename(s: str) -> str:
    return re.sub(r'[^a-zA-Z0-9_\-\.]', '_', s)

def generate_cv_pdf(user_id: int, full_name: str, cv_data: dict) -> str:
    """
    cv_data should be structured like:
    {
        "summary": "Professional summary here...",
        "skills": ["Skill1", "Skill2", ...],
        "experience": ["Job1 bullet", "Job2 bullet", ...],
        "education": ["Degree1", "Degree2", ...],
        "contact": {"email": "", "phone": "", "location": ""}
    }
    """
    fname = f"{user_id}_{safe_filename(full_name)}.pdf"
    file_path = GENERATED_DIR / fname

    doc = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Heading', fontSize=14, leading=16, spaceAfter=10, spaceBefore=12, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='Body', fontSize=11, leading=14, spaceAfter=8, fontName='Helvetica'))
    styles.add(ParagraphStyle(name='Bullet', fontSize=11, leading=14, leftIndent=20, bulletIndent=10, spaceAfter=4, fontName='Helvetica'))

    story = []

    # Name and contact info
    contact_info = cv_data.get("contact", {})
    contact_line = f"{full_name}"
    if contact_info.get("email"):
        contact_line += f" | {contact_info.get('email')}"
    if contact_info.get("phone"):
        contact_line += f" | {contact_info.get('phone')}"
    if contact_info.get("location"):
        contact_line += f" | {contact_info.get('location')}"
    story.append(Paragraph(contact_line, styles['Heading']))
    story.append(Spacer(1, 12))

    # Summary
    if "summary" in cv_data and cv_data["summary"]:
        story.append(Paragraph("Summary", styles['Heading']))
        story.append(Paragraph(cv_data["summary"], styles['Body']))
        story.append(Spacer(1, 12))

    # Skills
    if "skills" in cv_data and cv_data["skills"]:
        story.append(Paragraph("Skills", styles['Heading']))
        skill_list = ListFlowable(
            [ListItem(Paragraph(s, styles['Body']), bulletColor='black') for s in cv_data["skills"]],
            bulletType='bullet'
        )
        story.append(skill_list)
        story.append(Spacer(1, 12))

    # Experience
    if "experience" in cv_data and cv_data["experience"]:
        story.append(Paragraph("Experience", styles['Heading']))
        exp_list = ListFlowable(
            [ListItem(Paragraph(s, styles['Body']), bulletColor='black') for s in cv_data["experience"]],
            bulletType='bullet'
        )
        story.append(exp_list)
        story.append(Spacer(1, 12))

    # Education
    if "education" in cv_data and cv_data["education"]:
        story.append(Paragraph("Education", styles['Heading']))
        edu_list = ListFlowable(
            [ListItem(Paragraph(s, styles['Body']), bulletColor='black') for s in cv_data["education"]],
            bulletType='bullet'
        )
        story.append(edu_list)
        story.append(Spacer(1, 12))

    # Build PDF
    doc.build(story)

    return f"{PDF_SERVER_BASE}/generated/{fname}"
