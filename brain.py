import os
from dotenv import load_dotenv
import google.generativeai as genai
import docx
from docx.shared import Pt
from io import BytesIO
import pdfplumber
import PyPDF2

# -------- INIT --------
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# -------- CLEANING --------
def clean_text(text):
    return " ".join(text.split())

def clean_generated_text(text):
    if not text:
        return ""

    text = text.replace("*", "")
    lines = text.split("\n")
    cleaned_lines = [" ".join(line.split()) for line in lines]

    return "\n".join(cleaned_lines).strip()

# -------- FILE READER --------
def read_file(uploaded_file):
    if uploaded_file.name.endswith(".pdf"):
        text = ""
        try:
            with pdfplumber.open(uploaded_file) as pdf:
                for page in pdf.pages:
                    if page.extract_text():
                        text += page.extract_text()
        except:
            reader = PyPDF2.PdfReader(uploaded_file)
            for page in reader.pages:
                if page.extract_text():
                    text += page.extract_text()
        return text

    elif uploaded_file.name.endswith(".docx"):
        doc = docx.Document(uploaded_file)
        return "\n".join([p.text for p in doc.paragraphs if p.text])

    elif uploaded_file.name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8")

    return ""

# -------- AGENT 1 --------
def generate_content(resume_file, jd_file):
    resume_text = clean_text(read_file(resume_file))
    jd_text = clean_text(read_file(jd_file))

    prompt = f"""
You are a professional resume writer.

Rewrite the resume into CLEAN, STRUCTURED format.

STRICT RULES:
- Each section must be on a NEW LINE
- Leave ONE BLANK LINE between sections
- Use ONLY plain text (NO *, NO markdown)
- Use "-" for bullet points

FORMAT:

NAME

CONTACT
Phone | Email | Location

SUMMARY

EDUCATION

EXPERIENCE

SKILLS

PROJECTS

CERTIFICATIONS

Resume:
{resume_text}

Job Description:
{jd_text}
"""

    # ✅ CORRECT WAY
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    return clean_generated_text(response.text)

# -------- AGENT 2 --------
def generate_docx(content):
    doc = docx.Document()
    lines = content.split("\n")

    is_name = True
    in_skills = False

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # NAME
        if is_name:
            para = doc.add_paragraph()
            para.alignment = 1
            run = para.add_run(line)
            run.bold = True
            run.font.size = Pt(16)
            is_name = False
            continue

        # HEADINGS
        if line.isupper() and len(line.split()) < 5:
            para = doc.add_paragraph()
            run = para.add_run(line)
            run.bold = True
            run.font.size = Pt(12)

            in_skills = "SKILLS" in line
            continue

        # SKILLS
        if in_skills:
            skills = [s.strip() for s in line.split(",")]

            programming, tools, concepts = [], [], []

            for skill in skills:
                s = skill.lower()
                if s in ["python", "sql", "java"]:
                    programming.append(skill)
                elif "power bi" in s or "excel" in s:
                    tools.append(skill)
                else:
                    concepts.append(skill)

            if programming:
                doc.add_paragraph(f"Programming: {', '.join(programming)}")
            if tools:
                doc.add_paragraph(f"Tools: {', '.join(tools)}")
            if concepts:
                doc.add_paragraph(f"Concepts: {', '.join(concepts)}")

            continue

        # BULLETS
        if line.startswith("-"):
            doc.add_paragraph(line[2:], style="List Bullet")
            continue

        # PROJECT TITLE
        if len(line.split()) < 6:
            para = doc.add_paragraph()
            run = para.add_run(line)
            run.bold = True
            continue

        # NORMAL
        doc.add_paragraph(line)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# -------- AGENT 3 --------
def generate_questions(resume_file, jd_file):
    resume_text = clean_text(read_file(resume_file))
    jd_text = clean_text(read_file(jd_file))

    prompt = f"""
You are a hiring manager.

Generate 10 interview questions based on resume and job description.

Resume:
{resume_text}

Job Description:
{jd_text}
"""

    # ✅ CORRECT WAY
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    return clean_generated_text(response.text)