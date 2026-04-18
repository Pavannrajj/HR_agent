import PyPDF2
import json
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from google import genai
from rag import JDRetriever   # 🔥 connect RAG

# -------------------------------
# CONFIG
# -------------------------------
client = genai.Client(api_key="YOUR_API_KEY")


# -------------------------------
# PDF
# -------------------------------
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    return " ".join([p.extract_text() or "" for p in reader.pages])


# -------------------------------
# GEMINI
# -------------------------------
def call_gemini(prompt):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        print("Gemini Error:", e)
        return ""


# -------------------------------
# JSON SAFE
# -------------------------------
def extract_json_safe(output):
    try:
        cleaned = re.sub(r"```json|```", "", output).strip()

        # Try direct JSON load
        try:
            data = json.loads(cleaned)
            if isinstance(data, list):
                return data
        except:
            pass

        # Fallback: extract JSON array
        match = re.search(r"\[.*\]", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(0))

        return []

    except Exception as e:
        print("JSON Parse Error:", e)
        return []

# -------------------------------
# PARSING
# -------------------------------
def parse_resume(text):
    prompt = f"""
Return ONLY JSON:
{{
  "skills": [],
  "experience_years": 0
}}

Resume:
{text}
"""
    return extract_json_safe(call_gemini(prompt))


def parse_jd(text):
    prompt = f"""
Return ONLY JSON:
{{
  "required_skills": [],
  "min_experience": 0
}}

JD:
{text}
"""
    return extract_json_safe(call_gemini(prompt))


# -------------------------------
# SCORING
# -------------------------------
def skill_match(resume_skills, jd_skills):
    r = set([s.lower() for s in resume_skills])
    j = set([s.lower() for s in jd_skills])

    if not j:
        return 0, [], []

    matched = r.intersection(j)
    score = (len(matched) / len(j)) * 100

    return score, list(matched), list(j - matched)


def experience_match(resume_exp, jd_exp):
    if jd_exp == 0:
        return 100
    return min((resume_exp / jd_exp) * 100, 100)


def keyword_similarity(resume_text, jd_text):
    tfidf = TfidfVectorizer(stop_words="english")
    vectors = tfidf.fit_transform([resume_text, jd_text])
    return cosine_similarity(vectors[0:1], vectors[1:2])[0][0] * 100


def final_score(skill, exp, keyword):
    return (0.5 * skill) + (0.3 * exp) + (0.2 * keyword)


def get_status(score):
    return "PASS" if score >= 70 else "FAIL"


# -------------------------------
# RAG SETUP (ONE TIME)
# -------------------------------
retriever = JDRetriever()

jd_list = [

# ---------------- AI ENGINEER ----------------
"""
Role: AI Engineer

Responsibilities:
- Design, build, and deploy machine learning and deep learning models
- Work on NLP, Computer Vision, and predictive modeling tasks
- Train and fine-tune models using TensorFlow, PyTorch
- Perform data preprocessing, feature engineering, and model evaluation
- Deploy models using APIs, Docker, or cloud platforms
- Collaborate with data engineers and backend developers

Required Skills:
- Python, NumPy, Pandas
- Machine Learning, Deep Learning
- NLP, Computer Vision
- TensorFlow, PyTorch, Scikit-learn
- Model evaluation, hyperparameter tuning
- REST APIs, FastAPI or Flask

Tools & Technologies:
- Jupyter Notebook, Google Colab
- AWS / GCP / Azure
- Git, Docker

Experience:
- 0–3 years (entry to mid-level)

Education:
- Bachelor's in Computer Science / AI / Data Science or related field
""",

# ---------------- DATA ANALYST ----------------
"""
Role: Data Analyst

Responsibilities:
- Collect, clean, and analyze structured and unstructured data
- Perform exploratory data analysis (EDA)
- Create dashboards and reports for business insights
- Write SQL queries to extract and manipulate data
- Communicate findings to stakeholders

Required Skills:
- SQL, Python (Pandas, NumPy)
- Data Cleaning, EDA
- Data Visualization (Power BI, Tableau, Matplotlib, Seaborn)
- Statistics and probability basics
- Excel (advanced)

Tools & Technologies:
- Power BI / Tableau
- MySQL / PostgreSQL
- Excel, Google Sheets

Experience:
- 0–2 years (entry-level)

Education:
- Bachelor's in Data Science, Statistics, or related field
""",

# ---------------- MERN STACK DEVELOPER ----------------
"""
Role: MERN Stack Developer

Responsibilities:
- Develop full-stack web applications using MongoDB, Express, React, Node.js
- Build RESTful APIs and integrate frontend with backend
- Design responsive UI components using React
- Manage database schemas and optimize queries
- Debug, test, and deploy applications

Required Skills:
- JavaScript (ES6+)
- React.js, Node.js, Express.js
- MongoDB (CRUD operations, aggregation)
- HTML, CSS, Bootstrap or Tailwind
- REST APIs, JWT authentication

Tools & Technologies:
- Git, GitHub
- Postman
- Docker (optional)
- Deployment (Render, AWS, Vercel)

Experience:
- 0–2 years (entry-level)

Education:
- Bachelor's in Computer Science or related field
"""
]

retriever.build_index(jd_list)


# ------------------------------
# PIPELINE
# -------------------------------
def run_pipeline(resume_file):
    resume_text = extract_text_from_pdf(resume_file)

    # 🔥 RAG instead of manual JD
    retrieved_jd = retriever.retrieve(resume_text, top_k=1)[0]

    resume_data = parse_resume(resume_text)
    jd_data = parse_jd(retrieved_jd)

    skill_score, matched, missing = skill_match(
        resume_data.get("skills", []),
        jd_data.get("required_skills", [])
    )

    exp_score = experience_match(
        resume_data.get("experience_years", 0),
        jd_data.get("min_experience", 0)
    )

    keyword_score = keyword_similarity(resume_text, retrieved_jd)

    score = final_score(skill_score, exp_score, keyword_score)

    return {
        "score": round(score, 2),
        "status": get_status(score),
        "matched_skills": matched,
        "missing_skills": missing,
        "retrieved_jd": retrieved_jd,
        "resume_data": resume_data
    }


# -------------------------------
# TEST
# -------------------------------
if __name__ == "__main__":
    with open("resume.pdf", "rb") as f:
        print(run_pipeline(f))