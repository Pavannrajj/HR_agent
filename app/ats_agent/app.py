import streamlit as st
import requests
from ats_agent import run_pipeline

st.set_page_config(page_title="ATS RAG System", layout="centered")

st.title("📄 ATS Resume Analyzer (RAG)")

uploaded_file = st.file_uploader("Upload Resume (PDF only)", type=["pdf"])

# -------------------------------
# ANALYZE
# -------------------------------
if uploaded_file is not None:
    if st.button("Analyze Resume"):
        with st.spinner("Analyzing..."):
            result = run_pipeline(uploaded_file)
            st.session_state["result"] = result

# -------------------------------
# SHOW RESULT
# -------------------------------
if "result" in st.session_state:
    result = st.session_state["result"]

    st.subheader("📊 Result")

    col1, col2 = st.columns(2)
    col1.metric("Score", f"{result['score']}%")
    col2.metric("Status", result["status"])

    st.write("---")

    st.subheader("✅ Matched Skills")
    st.write(", ".join(result["matched_skills"]) or "None")

    st.subheader("❌ Missing Skills")
    st.write(", ".join(result["missing_skills"]) or "None")

    st.write("---")

    st.subheader("📌 Retrieved Job Description")
    st.info(result["retrieved_jd"])

    st.write("---")

    # -------------------------------
    # INTERVIEW
    # -------------------------------
    if st.button("Start Technical Interview"):
        with st.spinner("Generating questions..."):
            try:
                response = requests.post(
                    "http://127.0.0.1:8000/start-interview",
                    json={
                        "resume_data": result["resume_data"],   # ✅ fixed
                        "jd_text": result["retrieved_jd"]
                    }
                )

                if response.status_code != 200:
                    st.error(f"API Error: {response.status_code}")
                    st.text(response.text)
                else:
                    data = response.json()
                    questions = data.get("questions", [])

                    st.subheader("🧠 Technical Interview Questions")

                    if questions:
                        for i, q in enumerate(questions, 1):
                            st.write(f"{i}. {q['question']}")   # ✅ fixed
                    else:
                        st.warning("No questions generated")

            except Exception as e:
                st.error(f"Request failed: {e}")