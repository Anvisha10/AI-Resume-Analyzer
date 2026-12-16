# AI-Powered Resume Analyzer & Job Matching System

An AI-powered web application that analyzes PDF resumes, compares candidate skills with job descriptions, identifies skill gaps, estimates ATS compatibility, and recommends suitable job roles.

## 🚀 Features

- **Resume Upload:** Upload resumes in PDF format.
- **Resume Parsing:** Extract text from PDF resumes.
- **Skill Extraction:** Identify technical skills using pattern-based matching.
- **Job Matching:** Compare resume skills with job requirements.
- **Semantic Similarity:** Calculate contextual similarity using Sentence Transformers.
- **Skill Gap Analysis:** Identify missing skills and suggest improvements.
- **ATS Compatibility:** Estimate resume compatibility using a custom scoring method.
- **Job Recommendations:** Recommend suitable job roles based on identified skills.
- **Interview Preparation:** Display technical interview questions based on matching skills.
- **PDF Report:** Generate and download resume analysis reports.

## 🛠️ Technologies Used

| Technology            | Purpose                     |
| --------------------- | --------------------------- |
| Python                | Core programming            |
| Streamlit             | Interactive web application |
| NLP                   | Text and skill analysis     |
| Sentence Transformers | Semantic similarity         |
| PyMuPDF               | PDF text extraction         |
| Matplotlib            | Data visualization          |
| ReportLab             | PDF report generation       |
| Regular Expressions   | Skill extraction            |

## ⚙️ How It Works

1. Upload a PDF resume.
2. Paste the job description.
3. Extract text from the resume.
4. Identify skills in both documents.
5. Calculate the resume matching percentage.
6. Calculate semantic similarity.
7. Identify missing skills.
8. Estimate ATS compatibility.
9. Recommend suitable job roles.
10. Generate a downloadable PDF report.

## 📊 ATS Score Calculation

The project uses a custom estimated scoring method:

- 40% – Resume Section Completeness
- 60% – Required Skill Matching

**Note:** This is an estimated project-specific score, not a score from an actual ATS platform.

## 💻 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/AI-Resume-Analyzer.git
```

### 2. Navigate to the Project Folder

```bash
cd AI-Resume-Analyzer
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

## 📁 Project Structure

```text
AI Resume Analyzer/
│
├── app.py
├── requirements.txt
├── README.md
│
├── dataset/
├── models/
├── utils/
└── uploads/
```

## 🔮 Future Improvements

- Advanced resume parsing.
- More comprehensive skill extraction.
- Personalized interview question generation.
- Improved job recommendation algorithms.
- Integration with job portals.
- Enhanced resume feedback and optimization.

## 👩‍💻 Project Information

**Project Name:** AI-Powered Resume Analyzer & Job Matching System

**Domain:** Artificial Intelligence, NLP and Data Analytics

**Developed Using:** Python and Streamlit
