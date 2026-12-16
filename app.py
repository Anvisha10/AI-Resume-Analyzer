
import streamlit as st
import fitz
import re
import matplotlib.pyplot as plt

from io import BytesIO
from xml.sax.saxutils import escape
from sentence_transformers import SentenceTransformer, util
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main-title {
        font-size: 34px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #9CA3AF;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 23px;
        font-weight: 650;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: rgba(100, 116, 139, 0.12);
        border: 1px solid rgba(148, 163, 184, 0.20);
        padding: 18px;
        border-radius: 12px;
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 600;
    }

    div[data-testid="stFileUploader"] {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD NLP MODEL
# --------------------------------------------------

@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


# --------------------------------------------------
# SKILL LIST AND ALIASES
# --------------------------------------------------

skill_patterns = {
    "python": [r"python"],
    "java": [r"java"],
    "c++": [r"c\+\+"],
    "sql": [r"sql"],
    "machine learning": [r"machine learning"],
    "deep learning": [r"deep learning"],
    "artificial intelligence": [r"artificial intelligence", r"\bai\b"],
    "data analysis": [r"data analysis", r"data analytics"],
    "pandas": [r"pandas"],
    "numpy": [r"numpy"],
    "scikit-learn": [r"scikit[- ]learn"],
    "tensorflow": [r"tensorflow"],
    "pytorch": [r"pytorch"],
    "html": [r"html5?"],
    "css": [r"css3?"],
    "javascript": [r"javascript"],
    "react": [r"react(?:\.js)?"],
    "node.js": [r"node(?:\.js)?"],
    "express.js": [r"express(?:\.js)?"],
    "streamlit": [r"streamlit"],
    "git": [r"git"],
    "excel": [r"excel"],
    "mongodb": [r"mongodb"],
    "mysql": [r"mysql"],
    "bootstrap": [r"bootstrap"],
    "rest api": [r"rest api", r"restful api"],
    "flask": [r"flask"],
    "django": [r"django"],
    "power bi": [r"power bi"],
    "tableau": [r"tableau"]
}


def extract_skills(text):
    found = []

    for skill, patterns in skill_patterns.items():
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                found.append(skill)
                break

    return found


# --------------------------------------------------
# JOB ROLE RECOMMENDATIONS
# --------------------------------------------------

role_requirements = {
    "Python Developer": [
        "python", "sql", "git"
    ],
    "Machine Learning Engineer": [
        "python", "machine learning", "numpy",
        "pandas", "scikit-learn"
    ],
    "Data Analyst": [
        "python", "sql", "pandas", "numpy",
        "data analysis", "excel"
    ],
    "Frontend Developer": [
        "html", "css", "javascript", "react"
    ],
    "AI Engineer": [
        "python", "machine learning", "deep learning",
        "artificial intelligence", "tensorflow", "pytorch"
    ],
    "Full Stack Developer": [
        "html", "css", "javascript", "react",
        "node.js", "sql"
    ]
}


# --------------------------------------------------
# RESUME SECTION ANALYSIS
# --------------------------------------------------

resume_sections = {
    "Education": ["education", "academic"],
    "Work Experience": ["experience", "employment", "internship"],
    "Projects": ["projects", "project"],
    "Certifications": ["certifications", "certificates"],
    "Skills": ["skills", "technical skills"],
    "Contact Information": ["linkedin", "github"]
}


def check_contact(text):
    email_found = re.search(
        r'[\w.+-]+@[\w-]+\.[\w.-]+',
        text
    )

    phone_found = re.search(
        r'\+?\d[\d\s-]{8,}\d',
        text
    )

    profile_found = any(
        word in text.lower()
        for word in ["linkedin", "github"]
    )

    return bool(email_found or phone_found or profile_found)


# --------------------------------------------------
# PDF REPORT GENERATION
# --------------------------------------------------

def create_pdf_report(data):

    pdf_buffer = BytesIO()

    pdf = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            "AI RESUME ANALYSIS REPORT",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 20))

    details = [
        f"Resume Match: {data['match_percentage']:.2f}%",
        f"Semantic Similarity: {data['similarity']:.2f}%",
        f"Estimated ATS Score: {data['ats_score']:.2f}%",
        "",
        "MATCHING SKILLS",
        ", ".join(data["matching_skills"]),
        "",
        "MISSING SKILLS",
        ", ".join(data["missing_skills"]),
        "",
        "RECOMMENDED JOB ROLES"
    ]

    for role, score in data["recommended_roles"][:3]:
        details.append(
            f"{role}: {score:.2f}% skill match"
        )

    details.extend([
        "",
        "IMPROVEMENT RECOMMENDATIONS"
    ])

    for recommendation in data["recommendations"]:
        details.append(recommendation)

    for line in details:
        story.append(
            Paragraph(
                escape(line) if line else " ",
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 8))

    pdf.build(story)

    return pdf_buffer.getvalue()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "analysis" not in st.session_state:
    st.session_state.analysis = None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("📄 ResumeAI")
st.sidebar.caption("AI-Powered Career Assistant")

st.sidebar.markdown("---")

st.sidebar.subheader("📤 Upload Resume")

with st.sidebar.form("resume_form"):

    uploaded_file = st.file_uploader(
        "Upload your resume (PDF)",
        type=["pdf"]
    )

    job_description = st.text_area(
        "Paste Job Description",
        height=180,
        placeholder="Paste the job description here..."
    )

    analyze_button = st.form_submit_button(
        "🚀 Analyze Resume",
        use_container_width=True
    )


st.sidebar.markdown("---")

st.sidebar.subheader("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Dashboard Overview",
        "Resume Analysis",
        "Skill Gap Analysis",
        "ATS Score",
        "Job Recommendations",
        "Interview Preparation",
        "Download Report"
    ]
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "AI Powered Resume Analysis System"
)


# --------------------------------------------------
# ANALYZE RESUME
# --------------------------------------------------

if analyze_button:

    if uploaded_file is None:
        st.sidebar.error("Please upload your resume first.")

    elif not job_description.strip():
        st.sidebar.error("Please enter a job description.")

    else:

        try:

            with st.spinner("Analyzing your resume..."):

                pdf_document = fitz.open(
                    stream=uploaded_file.getvalue(),
                    filetype="pdf"
                )

                resume_text = ""

                for pdf_page in pdf_document:
                    resume_text += pdf_page.get_text()

                cleaned_text = re.sub(
                    r'\s+',
                    ' ',
                    resume_text
                )

                if not cleaned_text.strip():
                    st.sidebar.error(
                        "No readable text found in this PDF."
                    )
                    st.stop()

                found_skills = extract_skills(cleaned_text)

                required_skills = extract_skills(
                    job_description
                )

                if not found_skills:
                    st.sidebar.error(
                        "No supported skills were found in your resume."
                    )
                    st.stop()

                if not required_skills:
                    st.sidebar.error(
                        "No supported skills were found in the job description."
                    )
                    st.stop()

                matching_skills = [
                    skill for skill in required_skills
                    if skill in found_skills
                ]

                missing_skills = [
                    skill for skill in required_skills
                    if skill not in found_skills
                ]

                match_percentage = (
                    len(matching_skills) /
                    len(required_skills)
                ) * 100

                # Semantic similarity

                model = load_model()

                resume_embedding = model.encode(
                    cleaned_text,
                    convert_to_tensor=True
                )

                job_embedding = model.encode(
                    job_description,
                    convert_to_tensor=True
                )

                similarity = util.cos_sim(
                    resume_embedding,
                    job_embedding
                ).item() * 100

                # Job role recommendations

                recommended_roles = []

                for role, skills in role_requirements.items():

                    matched = [
                        skill for skill in skills
                        if skill in found_skills
                    ]

                    score = (
                        len(matched) / len(skills)
                    ) * 100

                    recommended_roles.append(
                        (role, score)
                    )

                recommended_roles.sort(
                    key=lambda x: x[1],
                    reverse=True
                )

                # Resume section analysis

                contact_found = check_contact(cleaned_text)

                section_results = {}

                for section, keywords in resume_sections.items():

                    if section == "Contact Information":
                        found = contact_found
                    else:
                        found = any(
                            keyword in cleaned_text.lower()
                            for keyword in keywords
                        )

                    section_results[section] = found

                section_score = sum(
                    section_results.values()
                )

                section_percentage = (
                    section_score /
                    len(resume_sections)
                ) * 100

                skill_percentage = match_percentage

                ats_score = (
                    section_percentage * 0.4
                ) + (
                    skill_percentage * 0.6
                )

                # Improvement recommendations

                recommendations = []

                if missing_skills:
                    recommendations.append(
                        "Learn relevant missing skills: "
                        + ", ".join(missing_skills)
                    )

                if not section_results["Projects"]:
                    recommendations.append(
                        "Add a Projects section with practical project details."
                    )

                if not section_results["Work Experience"]:
                    recommendations.append(
                        "Add internship, training, or relevant work experience if available."
                    )

                if not section_results["Certifications"]:
                    recommendations.append(
                        "Add relevant certifications if completed."
                    )

                if "python" in found_skills:
                    recommendations.append(
                        "Highlight your Python projects and practical programming experience."
                    )

                recommendations.append(
                    "Use action words and measurable results in your resume."
                )

                # Skill suggestions

                skill_suggestions = {
                    "sql": "Practice SQL queries, joins, and database management.",
                    "deep learning": "Learn neural networks and deep learning concepts.",
                    "pandas": "Practice data cleaning and manipulation using Pandas.",
                    "numpy": "Learn arrays and numerical operations using NumPy.",
                    "scikit-learn": "Practice building machine learning models.",
                    "tensorflow": "Learn neural networks using TensorFlow.",
                    "data analysis": "Practice data analysis and visualization.",
                    "git": "Learn Git commands and GitHub version control.",
                    "javascript": "Learn JavaScript basics and DOM manipulation.",
                    "html": "Practice creating web pages using HTML.",
                    "css": "Learn styling and responsive web design.",
                    "react": "Learn React components, props, and state."
                }

                # Store results

                st.session_state.analysis = {
                    "cleaned_text": cleaned_text,
                    "job_description": job_description,
                    "found_skills": found_skills,
                    "required_skills": required_skills,
                    "matching_skills": matching_skills,
                    "missing_skills": missing_skills,
                    "match_percentage": match_percentage,
                    "similarity": similarity,
                    "recommended_roles": recommended_roles,
                    "section_results": section_results,
                    "ats_score": ats_score,
                    "recommendations": recommendations,
                    "skill_suggestions": skill_suggestions
                }

            st.sidebar.success("Analysis completed successfully!")

        except Exception as error:
            st.sidebar.error(
                f"Something went wrong: {error}"
            )


# --------------------------------------------------
# MAIN DASHBOARD HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">📄 AI-Powered Resume Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Analyze your resume, identify skill gaps, and discover career opportunities.</div>',
    unsafe_allow_html=True
)

st.markdown("---")


# --------------------------------------------------
# CHECK ANALYSIS
# --------------------------------------------------

data = st.session_state.analysis

if data is None:

    st.info(
        "👈 Upload your resume and paste a job description in the sidebar, then click Analyze Resume."
    )

    st.subheader("What this application can do")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 🎯 Resume Matching")
        st.write("Compare your resume skills with job requirements.")

    with col2:
        st.markdown("### 📊 ATS Analysis")
        st.write("Estimate resume compatibility using a scoring method.")

    with col3:
        st.markdown("### 🚀 Career Guidance")
        st.write("Discover skill gaps and suitable job roles.")


else:

    # --------------------------------------------------
    # DASHBOARD OVERVIEW
    # --------------------------------------------------

    if page == "Dashboard Overview":

        st.subheader("📊 Dashboard Overview")

        st.caption(
            "A quick summary of your resume analysis."
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "🎯 Resume Match",
                f"{data['match_percentage']:.2f}%"
            )

        with col2:
            st.metric(
                "🎯 Estimated ATS Score",
                f"{data['ats_score']:.2f}%"
            )

        with col3:
            st.metric(
                "🧠 Semantic Similarity",
                f"{data['similarity']:.2f}%"
            )

        st.markdown("---")

        st.subheader("Skills Overview")

        chart_col, details_col = st.columns(2)

        with chart_col:

            fig, ax = plt.subplots()

            categories = [
                "Matching Skills",
                "Missing Skills"
            ]

            values = [
                len(data["matching_skills"]),
                len(data["missing_skills"])
            ]

            ax.bar(categories, values)

            ax.set_ylabel("Number of Skills")
            ax.set_title("Resume Skills Analysis")

            st.pyplot(fig)
            plt.close(fig)

        with details_col:

            st.metric(
                "Total Required Skills",
                len(data["required_skills"])
            )

            st.metric(
                "Total Identified Skills",
                len(data["found_skills"])
            )

            st.metric(
                "Matching Skills",
                len(data["matching_skills"])
            )

            st.metric(
                "Missing Skills",
                len(data["missing_skills"])
            )

        st.markdown("---")

        st.subheader("⭐ Quick Insights")

        if data["match_percentage"] >= 75:
            st.success(
                "Your resume has a strong skill match with this job description."
            )
        elif data["match_percentage"] >= 50:
            st.warning(
                "Your resume has a moderate skill match. Review the missing skills."
            )
        else:
            st.error(
                "Your resume has a low skill match. Consider improving relevant skills."
            )

        st.write(
            "Use the navigation menu in the sidebar to explore your detailed results."
        )


    # --------------------------------------------------
    # RESUME ANALYSIS
    # --------------------------------------------------

    elif page == "Resume Analysis":

        st.subheader("📄 Resume Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Resume Strengths",
                len(data["matching_skills"])
            )

        with col2:
            st.metric(
                "Areas to Improve",
                len(data["missing_skills"])
            )

        st.markdown("---")

        st.subheader("Skills Identified in Your Resume")

        for skill in data["found_skills"]:
            st.success(skill.title())

        st.markdown("---")

        st.subheader("Resume Section Analysis")

        for section, found in data["section_results"].items():

            if found:
                st.success(f"✅ {section} section found")
            else:
                st.warning(f"⚠️ {section} section may be missing")

        with st.expander("View Extracted Resume Text"):
            st.write(data["cleaned_text"])


    # --------------------------------------------------
    # SKILL GAP ANALYSIS
    # --------------------------------------------------

    elif page == "Skill Gap Analysis":

        st.subheader("🔍 Skill Gap Analysis")

        st.caption(
            "Compare the skills in your resume with the skills required by the job."
        )

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Matching Skills",
                len(data["matching_skills"])
            )

        with col2:
            st.metric(
                "Missing Skills",
                len(data["missing_skills"])
            )

        st.markdown("---")

        st.subheader("✅ Matching Skills")

        if data["matching_skills"]:

            for skill in data["matching_skills"]:
                st.success(skill.title())

        else:
            st.info("No matching skills found.")

        st.markdown("---")

        st.subheader("❌ Missing Skills")

        if data["missing_skills"]:

            for skill in data["missing_skills"]:
                st.error(skill.title())

        else:
            st.success("Great! No missing required skills were found.")

        st.markdown("---")

        st.subheader("📚 Skill Improvement Suggestions")

        if data["missing_skills"]:

            for skill in data["missing_skills"]:

                suggestion = data["skill_suggestions"].get(
                    skill,
                    f"Learn the fundamentals of {skill.title()}."
                )

                with st.expander(skill.title()):
                    st.write(suggestion)

        else:
            st.success(
                "No skill gaps found. Keep improving your skills!"
            )


    # --------------------------------------------------
    # ATS SCORE
    # --------------------------------------------------

    elif page == "ATS Score":

        st.subheader("🎯 ATS Compatibility Analysis")

        st.metric(
            "Estimated ATS Score",
            f"{data['ats_score']:.2f}%"
        )

        st.progress(
            int(data["ats_score"])
        )

        if data["ats_score"] >= 75:
            st.success(
                "Your resume has good estimated ATS compatibility!"
            )

        elif data["ats_score"] >= 50:
            st.warning(
                "Your resume may need some improvements."
            )

        else:
            st.error(
                "Your resume needs significant improvements."
            )

        st.markdown("---")

        st.subheader("How is this score calculated?")

        st.write(
            "This is a project-specific estimated score, not a score from a real ATS platform."
        )

        st.write("• 40% — Resume section completeness")
        st.write("• 60% — Required skill matching")

        st.metric(
            "Resume Section Completeness",
            f"{sum(data['section_results'].values()) / len(data['section_results']) * 100:.2f}%"
        )

        st.metric(
            "Required Skill Match",
            f"{data['match_percentage']:.2f}%"
        )


    # --------------------------------------------------
    # JOB RECOMMENDATIONS
    # --------------------------------------------------

    elif page == "Job Recommendations":

        st.subheader("💼 Recommended Job Roles")

        st.caption(
            "These recommendations are based on the skills identified in your resume."
        )

        for role, score in data["recommended_roles"][:5]:

            with st.container(border=True):

                st.write(f"**{role}**")

                st.progress(int(score))

                st.write(
                    f"Skill Match: {score:.2f}%"
                )


    # --------------------------------------------------
    # INTERVIEW PREPARATION
    # --------------------------------------------------

    elif page == "Interview Preparation":

        st.subheader("🎤 Interview Preparation")

        st.caption(
            "Practice these questions based on the skills found in your resume."
        )

        interview_questions = {
            "python": [
                "What are the main features of Python?",
                "What is the difference between a list and a tuple?",
                "What are Python functions?"
            ],
            "sql": [
                "What is the difference between WHERE and HAVING?",
                "What are SQL joins?",
                "What is a primary key?"
            ],
            "machine learning": [
                "What is machine learning?",
                "What is the difference between supervised and unsupervised learning?",
                "What is overfitting?"
            ],
            "html": [
                "What is HTML?",
                "What is the difference between HTML and HTML5?",
                "What are semantic HTML elements?"
            ],
            "css": [
                "What is CSS?",
                "What is the CSS box model?",
                "What is the difference between Flexbox and Grid?"
            ],
            "javascript": [
                "What is JavaScript?",
                "What is the difference between let, const, and var?",
                "What is the DOM?"
            ],
            "react": [
                "What is React?",
                "What are components in React?",
                "What are props and state?"
            ],
            "java": [
                "What is object-oriented programming?",
                "What is inheritance?",
                "What is the difference between JDK and JRE?"
            ]
        }

        question_count = 0

        for skill in data["matching_skills"]:

            if skill in interview_questions:

                with st.expander(
                    f"Questions about {skill.title()}"
                ):

                    for question in interview_questions[skill]:
                        question_count += 1
                        st.write(
                            f"{question_count}. {question}"
                        )

        if question_count == 0:

            st.info(
                "Interview questions for your identified skills are not available yet."
            )

        st.markdown("---")

        st.subheader("⭐ Interview Tips")

        st.write("1. Explain your projects clearly.")
        st.write("2. Prepare examples of how you used each skill.")
        st.write("3. Practice basic technical questions.")
        st.write("4. Be honest about your experience.")
        st.write("5. Explain what you learned from your projects.")


    # --------------------------------------------------
    # DOWNLOAD PDF REPORT
    # --------------------------------------------------

    elif page == "Download Report":

        st.subheader("📥 Download Resume Analysis Report")

        st.write(
            "Generate a PDF report containing your resume analysis results."
        )

        pdf_data = create_pdf_report(data)

        st.download_button(
            label="📄 Download PDF Report",
            data=pdf_data,
            file_name="AI_Resume_Analysis_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        st.success(
            "Your resume analysis report is ready."
        )
