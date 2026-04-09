import streamlit as st
import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------
# EXTRACT TEXT (PDF/DOCX/IMAGE)
# ---------------------------
def extract_text(file):
    import pdfplumber
    import pytesseract
    from PIL import Image
    import docx

    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    text = ""

    if file.type == "application/pdf":
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()

                if not page_text:
                    img = page.to_image().original
                    page_text = pytesseract.image_to_string(img)

                text += page_text + "\n"

    elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        doc = docx.Document(file)
        for para in doc.paragraphs:
            text += para.text + "\n"

    elif file.type.startswith("image/"):
        image = Image.open(file)
        text = pytesseract.image_to_string(image)

    return text.strip()

# ---------------------------
# CLEAN TEXT (KEEP STRUCTURE)
# ---------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[ \t]+', ' ', text)
    return text

# ---------------------------
# EXTRACT SECTIONS (ORIGINAL FORMAT)
# ---------------------------
def extract_sections(text):
    sections = {
        "projects": "",
        "certifications": "",
        "education": "",
        "experience": ""
    }

    current_section = None
    lines = text.split("\n")

    for line in lines:
        line_clean = line.strip().lower()

        if len(line_clean) < 40:

            if line_clean.startswith("project"):
                current_section = "projects"
                continue

            elif line_clean.startswith("certification"):
                current_section = "certifications"
                continue

            elif line_clean.startswith("education"):
                current_section = "education"
                continue

            elif line_clean.startswith("experience"):
                current_section = "experience"
                continue

        if current_section:
            sections[current_section] += line + "\n"

    return sections

# ---------------------------
# SKILLS
# ---------------------------
def extract_skills(text):
    skills_list = [
        "python","sql","excel","power bi","tableau",
        "machine learning","data analysis","pandas",
        "numpy","matplotlib","scikit-learn"
    ]
    return list(set([skill for skill in skills_list if skill in text]))

# ---------------------------
# ATS SCORE
# ---------------------------
def calculate_ats(resume, job_desc):
    cv = CountVectorizer()
    vectors = cv.fit_transform([resume, job_desc]).toarray()
    score = cosine_similarity([vectors[0]], [vectors[1]])[0][0]
    return round(score * 100, 2)

# ---------------------------
# SMART SUGGESTIONS
# ---------------------------
def get_suggestions(resume_text, job_desc, resume_skills, job_skills):
    suggestions = []

    missing = list(set(job_skills) - set(resume_skills))

    if missing:
        suggestions.append(f"Add missing skills: {', '.join(missing[:3])}")

    if "project" not in resume_text:
        suggestions.append("Add strong projects")

    if "github" not in resume_text:
        suggestions.append("Add GitHub links")

    if "experience" not in resume_text:
        suggestions.append("Add internship or practical experience")

    return "\n".join([f"• {s}" for s in suggestions[:3]])

# ---------------------------
# UI
# ---------------------------
st.set_page_config(page_title="AI Resume Analyzer", layout="wide")

st.title("🚀 AI Resume Analyzer")
st.write("Upload your resume and compare with job description")

col1, col2 = st.columns(2)

with col1:
    uploaded_file = st.file_uploader("📄 Upload Resume", type=["pdf","docx","png","jpg","jpeg"])

with col2:
    job_desc = st.text_area("🧾 Job Description")

# ---------------------------
# MAIN
# ---------------------------
if st.button("🔍 Analyze Resume"):

    if uploaded_file and job_desc:

        with st.spinner("Analyzing..."):

            resume_text = extract_text(uploaded_file)
            resume_text = clean_text(resume_text)
            job_desc = clean_text(job_desc)

            if len(resume_text) == 0:
                st.error("❌ Could not extract text")
            else:
                resume_skills = extract_skills(resume_text)
                job_skills = extract_skills(job_desc)

                matching = list(set(resume_skills) & set(job_skills))
                missing = list(set(job_skills) - set(resume_skills))

                ats = calculate_ats(resume_text, job_desc)
                suggestions = get_suggestions(resume_text, job_desc, resume_skills, job_skills)
                sections = extract_sections(resume_text)

        # ---------------------------
        # OUTPUT
        # ---------------------------
        st.markdown("## 📊 Results")

        st.progress(int(ats))
        st.write(f"### 🎯 ATS Score: {ats}%")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### ✅ Matching Skills")
            st.write(matching if matching else "None")

        with col2:
            st.markdown("### ❌ Missing Skills")
            st.write(missing if missing else "None")

        with col3:
            st.markdown("### 💼 Experience")
            st.code(sections["experience"] if sections["experience"] else "Not found")

        st.markdown("---")

        col4, col5 = st.columns(2)

        with col4:
            st.markdown("### 📂 Projects")
            st.code(sections["projects"] if sections["projects"] else "Not found")

            st.markdown("### 🎓 Education")
            st.code(sections["education"] if sections["education"] else "Not found")

        with col5:
            st.markdown("### 🏆 Certifications")
            st.code(sections["certifications"] if sections["certifications"] else "Not found")

        st.markdown("---")
        st.markdown("### 💡 Suggestions")
        st.success(suggestions)

    else:
        st.warning("⚠️ Upload resume and enter job description")