
# 📄 Resume Match Analyser

A Python-based Resume Match Analyser that compares a candidate's
resume with a job description and provides an indicative match
percentage, matching skills, missing skills and improvement
recommendations.

## 🚀 Project Overview

Resume Match Analyser helps job seekers understand how closely
their resume aligns with a particular job description.

Users can upload their resumes in PDF, DOCX or TXT format and
paste a job description to receive an analysis.

## ✨ Features

- Upload resumes in PDF, DOCX and TXT formats.
- Compare resumes against job descriptions.
- Calculate text similarity using TF-IDF and cosine similarity.
- Identify matching skills.
- Identify missing skills.
- Display an overall match percentage.
- Visualise score breakdown.
- Generate resume improvement recommendations.
- Download an analysis report.
- Modern and interactive Streamlit interface.

## 🛠️ Technologies Used

- Python
- Streamlit
- Scikit-learn
- Pandas
- PyPDF
- python-docx

## 📂 Project Structure

```text
resume-match-analyser/
│
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
│
└── .streamlit/
    └── config.toml
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/resume-match-analyser.git
```

### 2. Navigate to the project folder

```bash
cd resume-match-analyser
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

Default local address:

http://localhost:8501

## 📊 How It Works

1. Upload a resume.
2. Paste the job description.
3. Click Analyse My Resume.
4. The application extracts resume text.
5. TF-IDF and cosine similarity calculate text similarity.
6. A predefined skill database identifies matching and
   missing skills.
7. The application calculates an overall weighted score.
8. View recommendations and download the report.

### Scoring Method

The overall score is calculated using:

Overall Match Score =

(70% × Text Similarity) + (30% × Skill Match Score)

The weights are configurable in the application source code.

## ⚠️ Limitations

- Skill identification depends on a predefined keyword database.
- Synonyms and equivalent skill descriptions may not be recognised.
- Scanned PDF documents require OCR, which is not included.
- The similarity score is not a prediction of hiring success.
- The application does not replace professional recruitment
  evaluation.

## 🔮 Future Enhancements

- AI-powered semantic resume matching.
- Support for multiple resumes.
- Resume ranking for recruiters.
- OCR support for scanned resumes.
- Advanced skill extraction using NLP.
- Resume improvement suggestions using AI.
- Export reports in PDF format.

## 👩‍💻 Author

Your Name

## 📜 License

This project is licensed under the MIT License.

See the LICENSE file for details.
