from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import pdfplumber
import re
import uuid
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = FastAPI()

# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- ROLE SKILLS ----------------
ROLE_SKILLS = {
    "Frontend Developer": {
        "junior": ["html", "css", "javascript"],
        "mid": ["html", "css", "javascript", "react"],
        "senior": ["html", "css", "javascript", "react", "performance"]
    },
    "Backend Developer": {
        "junior": ["python", "sql"],
        "mid": ["python", "sql", "fastapi", "rest api"],
        "senior": ["python", "sql", "docker", "system design"]
    },
    "Full Stack Developer": {
        "junior": ["html", "css", "javascript", "python"],
        "mid": ["react", "node", "python", "sql"],
        "senior": ["react", "node", "python", "docker"]
    },
    "AI Engineer": {
        "junior": ["python", "numpy", "pandas"],
        "mid": ["python", "numpy", "pandas", "machine learning"],
        "senior": ["python", "deep learning", "mlops"]
    },
    "Data Scientist": {
        "junior": ["python", "pandas", "statistics"],
        "mid": ["python", "pandas", "machine learning"],
        "senior": ["deep learning", "data pipelines"]
    }
}

# ---------------- UTILS ----------------
def clean_text(text: str):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text

def extract_text_from_pdf(file: UploadFile) -> str:
    text = ""
    with pdfplumber.open(file.file) as pdf:
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text() + " "
    return clean_text(text)

def match_skills(text, skills):
    return [s for s in skills if s.lower() in text]

def score_all_roles(text):
    results = []
    for role, levels in ROLE_SKILLS.items():
        for level, skills in levels.items():
            matched = match_skills(text, skills)
            score = int((len(matched) / len(skills)) * 100) if skills else 0
            results.append({
                "role": role,
                "level": level,
                "score": score,
                "required": skills,
                "matched": matched,
                "missing": [s for s in skills if s not in matched]
            })
    results.sort(key=lambda x: x["score"], reverse=True)
    return results

def recruiter_decision(score):
    if score >= 75:
        return "Strong Fit – Proceed to Interview"
    elif score >= 50:
        return "Moderate Fit – Consider Upskilling"
    else:
        return "Low Fit – Not Recommended"

def generate_ai_explanation(best):
    text = f"The resume best matches the role of {best['role']} at {best['level'].title()} level. "
    if best["score"] >= 75:
        text += "Most required skills are present. "
    elif best["score"] >= 50:
        text += "Some skills are missing but role is achievable. "
    else:
        text += "Significant skill gaps exist. "
    if best["missing"]:
        text += "Improve: " + ", ".join(best["missing"][:3]) + "."
    return text

def learning_roadmap(missing, total):
    if total == 0:
        return []
    gain = int(100 / total)
    return [{"skill": s, "score_gain": gain} for s in missing]

def generate_analytics(best):
    return {
        "total_required_skills": len(best["required"]),
        "matched_skills_count": len(best["matched"]),
        "missing_skills_count": len(best["missing"]),
        "skill_coverage_percent": best["score"],
        "role_readiness": "High" if best["score"] >= 75 else "Medium" if best["score"] >= 50 else "Low"
    }

# ---------------- ANALYZE ----------------
@app.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(None)
):
    resume_text = extract_text_from_pdf(resume)
    all_results = score_all_roles(resume_text)
    best = all_results[0]

    return {
        "best_role": best["role"],
        "best_level": best["level"],
        "match_score": best["score"],
        "recruiter_decision": recruiter_decision(best["score"]),
        "ai_explanation": generate_ai_explanation(best),
        "learning_roadmap": learning_roadmap(best["missing"], len(best["required"])),
        "top_3_roles": all_results[:3],
        "analytics": generate_analytics(best)
    }

# ---------------- PDF GENERATION ----------------
def generate_pdf(data, path):
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    y = height - 40

    def line(txt):
        nonlocal y
        c.drawString(40, y, txt)
        y -= 18

    line("AI Resume Analysis Report")
    line("-" * 80)
    line(f"Best Role: {data['best_role']}")
    line(f"Level: {data['best_level']}")
    line(f"Match Score: {data['match_score']}%")
    line(f"Decision: {data['recruiter_decision']}")
    y -= 10
    line("AI Explanation:")
    line(data["ai_explanation"])
    y -= 10
    line("Top 3 Role Recommendations:")
    for r in data["top_3_roles"]:
        line(f"- {r['role']} ({r['level']}) : {r['score']}%")
    y -= 10
    line("Learning Roadmap:")
    for s in data["learning_roadmap"]:
        line(f"- Learn {s['skill']} (+{s['score_gain']}%)")
    y -= 10
    line("Analytics:")
    for k, v in data["analytics"].items():
        line(f"- {k.replace('_',' ').title()}: {v}")

    c.showPage()
    c.save()

# ---------------- EXPORT PDF ----------------
@app.post("/export-pdf")
async def export_pdf(data: dict):
    file_name = f"resume_report_{uuid.uuid4()}.pdf"
    generate_pdf(data, file_name)
    return FileResponse(file_name, media_type="application/pdf", filename="AI_Resume_Report.pdf")


