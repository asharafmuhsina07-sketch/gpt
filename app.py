
import re
import io
from datetime import datetime

import streamlit as st
import pandas as pd
from pypdf import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Resume Match Analyser",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ----------------------------------
# CUSTOM CSS
# ----------------------------------

st.markdown("""
<style>
    .stApp {
        background: #f5f7fc;
    }

    [data-testid="stSidebar"] {
        background: #111827;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    .main-title {
        font-size: 38px;
        font-weight: 800;
        color: #172554;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #64748b;
        font-size: 16px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 15px;
        padding: 22px;
        box-shadow: 0 3px 12px rgba(0,0,0,0.04);
        min-height: 120px;
    }

    .metric-label {
        font-size: 14px;
        color: #64748b;
        font-weight: 600;
    }

    .metric-value {
        font-size: 30px;
        font-weight: 800;
        color: #172554;
        margin-top: 8px;
    }

    .section-heading {
        font-size: 23px;
        font-weight: 750;
        color: #172554;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    .skill {
        display: inline-block;
        background: #dcfce7;
        color: #166534;
        padding: 7px 13px;
        border-radius: 20px;
        margin: 4px;
        font-size: 13px;
        font-weight: 600;
    }

    .missing-skill {
        display: inline-block;
        background: #fee2e2;
        color: #991b1b;
        padding: 7px 13px;
        border-radius: 20px;
        margin: 4px;
        font-size: 13px;
        font-weight: 600;
    }

    .info-box {
        background: #eff6ff;
        border-left: 4px solid #3b82f6;
        padding: 15px;
        border-radius: 8px;
        color: #1e3a8a;
        margin: 15px 0;
    }

    div.stButton > button {
        background: #4f46e5;
        color: white;
        border: none;
        border-radius: 10px;
        padding: 12px 25px;
        font-weight: 700;
        width: 100%;
    }

    div.stButton > button:hover {
        background: #3730a3;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ----------------------------------
# SKILLS DATABASE
# ----------------------------------

SKILLS = [
    "Python", "Java", "C++", "SQL", "Excel",
    "Power BI", "Tableau", "Data Analysis",
    "Business Analytics", "Machine Learning",
    "Artificial Intelligence", "Deep Learning",
    "Communication", "Leadership", "Teamwork",
    "Problem Solving", "Critical Thinking",
    "Time Management", "Project Management",
    "Marketing", "Digital Marketing", "SEO",
    "Social Media Marketing", "Sales",
    "Business Development", "CRM",
    "Customer Relationship Management",
    "Financial Analysis", "Accounting",
    "Bookkeeping", "Auditing", "Taxation",
    "Human Resource Management", "Recruitment",
    "Talent Acquisition", "Training",
    "Operations Management", "Supply Chain Management",
    "Strategic Planning", "Market Research",
    "Negotiation", "Presentation Skills",
    "Microsoft Word", "Microsoft PowerPoint",
    "Data Visualization", "Statistics",
    "Research", "Agile", "HTML", "CSS",
    "JavaScript", "React", "Node.js",
    "Project Coordination", "Adaptability",
    "Interpersonal Skills", "Reporting",
    "Budgeting", "Forecasting"
]


# ----------------------------------
# TEXT EXTRACTION
# ----------------------------------

def extract_text(uploaded_file):

    file_name = uploaded_file.name.lower()

    try:
        if file_name.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif file_name.endswith(".docx"):
            document = Document(
                io.BytesIO(uploaded_file.getvalue())
            )

            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

            for table in document.tables:
                for row in table.rows:
                    text += "\n" + " ".join(
                        cell.text for cell in row.cells
                    )

        elif file_name.endswith(".txt"):
            text = uploaded_file.getvalue().decode(
                "utf-8-sig", errors="replace"
            )

        else:
            raise ValueError("Unsupported file format.")

        if not text.strip():
            raise ValueError(
                "No readable text found. The document may be scanned or empty."
            )

        return text

    except Exception as error:
        raise ValueError(f"Could not read resume: {error}")


# ----------------------------------
# TEXT SIMILARITY
# ----------------------------------

def calculate_similarity(resume_text, job_description):

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    vectors = vectorizer.fit_transform([
        resume_text,
        job_description
    ])

    similarity = cosine_similarity(
        vectors[0:1],
        vectors[1:2]
    )[0][0]

    return round(float(similarity) * 100, 2)


# ----------------------------------
# SKILL EXTRACTION
# ----------------------------------

def extract_skills(text):

    found_skills = []

    normalized_text = text.lower()

    for skill in SKILLS:

        pattern = (
            r"(?<!\w)" +
            re.escape(skill.lower()) +
            r"(?!\w)"
        )

        if re.search(pattern, normalized_text):
            found_skills.append(skill)

    return found_skills


# ----------------------------------
# RESUME ANALYSIS
# ----------------------------------

def analyse_resume(resume_text, job_description):

    resume_skills = extract_skills(resume_text)
    required_skills = extract_skills(job_description)

    matching_skills = [
        skill for skill in required_skills
        if skill.lower() in {
            item.lower() for item in resume_skills
        }
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.lower() not in {
            item.lower() for item in resume_skills
        }
    ]

    if required_skills:
        skill_score = (
            len(matching_skills) / len(required_skills)
        ) * 100
    else:
        skill_score = 0

    text_score = calculate_similarity(
        resume_text,
        job_description
    )

    # Weighted overall score
    overall_score = (
        text_score * 0.70 +
        skill_score * 0.30
    )

    return {
        "overall_score": round(overall_score, 2),
        "text_score": text_score,
        "skill_score": round(skill_score, 2),
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills
    }


# ----------------------------------
# SUGGESTIONS
# ----------------------------------

def generate_suggestions(result):

    suggestions = []

    if result["overall_score"] >= 75:
        suggestions.append(
            "Your resume has a strong match with the job description. "
            "Continue tailoring it to the specific position."
        )

    elif result["overall_score"] >= 50:
        suggestions.append(
            "Your resume has a moderate match. "
            "Improve the alignment between your experience and job requirements."
        )

    else:
        suggestions.append(
            "Your resume needs improvement to better match the job description. "
            "Review the required qualifications and relevant experience."
        )

    if result["missing_skills"]:
        suggestions.append(
            "Consider highlighting relevant skills you genuinely possess "
            "but have not included in your resume."
        )

    if result["matching_skills"]:
        suggestions.append(
            "Make your matching skills more visible in your resume's "
            "skills and experience sections."
        )

    suggestions.append(
        "Use measurable achievements wherever possible, such as "
        "projects completed, targets achieved, or improvements delivered."
    )

    return suggestions


# ----------------------------------
# DOWNLOAD REPORT
# ----------------------------------

def create_report(result, file_name):

    report = f"""
RESUME MATCH ANALYSER
====================

Resume: {file_name}

Date: {datetime.now().strftime("%d-%m-%Y %H:%M")}

OVERALL MATCH SCORE
-------------------
{result['overall_score']}%

TEXT SIMILARITY
---------------
{result['text_score']}%

SKILL MATCH SCORE
-----------------
{result['skill_score']}%

MATCHING SKILLS
---------------
{', '.join(result['matching_skills']) or 'None identified'}

MISSING SKILLS
--------------
{', '.join(result['missing_skills']) or 'None identified'}

ALL RESUME SKILLS
-----------------
{', '.join(result['resume_skills']) or 'None identified'}

RECOMMENDATIONS
---------------
"""

    for index, suggestion in enumerate(
        generate_suggestions(result), start=1
    ):
        report += f"\n{index}. {suggestion}"

    report += """

DISCLAIMER
----------
This report is generated using keyword matching and TF-IDF text
similarity. It is an informational tool and not a hiring decision.
"""

    return report


# ----------------------------------
# SIDEBAR
# ----------------------------------

with st.sidebar:

    st.markdown("## 📄 Resume Analyser")

    st.markdown("---")

    st.markdown("### Navigation")

    st.markdown("""
    - 🏠 Resume Analysis
    - 📊 Match Insights
    - 💡 Recommendations
    """)

    st.markdown("---")

    st.markdown("### Supported Formats")

    st.markdown("""
    - PDF
    - DOCX
    - TXT
    """)

    st.markdown("---")

    st.caption("Resume Match Analyser v1.0")


# ----------------------------------
# MAIN DASHBOARD
# ----------------------------------

st.markdown(
    '<div class="main-title">Resume Match Analyser</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Discover how well your resume aligns with your dream job.'
    '</div>',
    unsafe_allow_html=True
)


# ----------------------------------
# INPUT SECTION
# ----------------------------------

st.markdown(
    '<div class="section-heading">01. Upload Your Resume</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Choose your resume",
    type=["pdf", "docx", "txt"],
    help="Upload a PDF, Word document or text file."
)

st.markdown(
    '<div class="section-heading">02. Add Job Description</div>',
    unsafe_allow_html=True
)

job_description = st.text_area(
    "Paste the job description below",
    height=220,
    placeholder=(
        "Paste the job description here...\n\n"
        "Example:\n"
        "We are looking for a Marketing Executive with "
        "communication, sales, Excel and analytical skills."
    )
)


# ----------------------------------
# ANALYSE BUTTON
# ----------------------------------

analyse_button = st.button(
    "🔍 Analyse My Resume",
    use_container_width=True
)

if analyse_button:

    if uploaded_file is None:

        st.error("Please upload your resume first.")

    elif not job_description.strip():

        st.error("Please paste a job description.")

    else:

        try:

            with st.spinner("Analysing your resume..."):

                resume_text = extract_text(uploaded_file)

                result = analyse_resume(
                    resume_text,
                    job_description
                )

                st.session_state["result"] = result
                st.session_state["file_name"] = uploaded_file.name

            st.success("Resume analysis completed successfully!")

        except Exception as error:

            st.error(str(error))


# ----------------------------------
# RESULTS DASHBOARD
# ----------------------------------

if "result" in st.session_state:

    result = st.session_state["result"]

    st.divider()

    st.markdown(
        '<div class="section-heading">03. Analysis Dashboard</div>',
        unsafe_allow_html=True
    )

    # METRICS
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Overall Match</div>
            <div class="metric-value">
                {result['overall_score']}%
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Matching Skills</div>
            <div class="metric-value">
                {len(result['matching_skills'])}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Missing Skills</div>
            <div class="metric-value">
                {len(result['missing_skills'])}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Overall Match Percentage")

    st.progress(
        min(result["overall_score"] / 100, 1.0)
    )

    st.caption(
        f"Your resume has a {result['overall_score']}% "
        "calculated match with the job description."
    )

    # SCORE BREAKDOWN

    st.markdown("### Score Breakdown")

    score_data = pd.DataFrame({
        "Category": [
            "Text Similarity",
            "Skill Match"
        ],
        "Score": [
            result["text_score"],
            result["skill_score"]
        ]
    })

    st.bar_chart(
        score_data.set_index("Category"),
        y="Score",
        y_label="Percentage (%)"
    )

    # MATCHING SKILLS

    st.markdown(
        '<div class="section-heading">04. Matching Skills</div>',
        unsafe_allow_html=True
    )

    if result["matching_skills"]:

        html = "".join(
            f'<span class="skill">{skill}</span>'
            for skill in result["matching_skills"]
        )

        st.markdown(html, unsafe_allow_html=True)

    else:
        st.info("No matching skills were identified.")

    # MISSING SKILLS

    st.markdown(
        '<div class="section-heading">05. Skills to Improve</div>',
        unsafe_allow_html=True
    )

    if result["missing_skills"]:

        html = "".join(
            f'<span class="missing-skill">{skill}</span>'
            for skill in result["missing_skills"]
        )

        st.markdown(html, unsafe_allow_html=True)

        st.warning(
            "These skills appear in the job description but were "
            "not identified in your resume. Add them only if you "
            "genuinely possess the relevant skills."
        )

    else:

        st.success(
            "All identified job-description skills were found "
            "in your resume."
        )

    # RECOMMENDATIONS

    st.markdown(
        '<div class="section-heading">06. Recommendations</div>',
        unsafe_allow_html=True
    )

    for suggestion in generate_suggestions(result):

        st.markdown(
            f'<div class="info-box">💡 {suggestion}</div>',
            unsafe_allow_html=True
        )

    # DOWNLOAD

    st.markdown(
        '<div class="section-heading">07. Download Your Report</div>',
        unsafe_allow_html=True
    )

    report = create_report(
        result,
        st.session_state["file_name"]
    )

    st.download_button(
        label="📥 Download Analysis Report",
        data=report,
        file_name="resume_match_report.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.caption(
        "Note: This tool uses TF-IDF and predefined skill keywords. "
        "Its score is an indicative text-matching score, not a "
        "guarantee of interview selection or job suitability."
    )

else:

    st.markdown("---")

    st.info(
        "👋 Welcome! Upload your resume and paste a job description "
        "to start your analysis."
    )
