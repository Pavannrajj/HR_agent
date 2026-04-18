from google import genai
import json
import re

client = genai.Client(api_key="YOUR_API_KEY")


def extract_json_safe(output):
    try:
        cleaned = re.sub(r"```json|```", "", output).strip()
        match = re.search(r"\[.*\]", cleaned, re.DOTALL)

        if not match:
            return []

        return json.loads(match.group(0))
    except:
        return []


def generate_questions(resume_data, jd_text):
    try:
        prompt = f"""
Return ONLY valid JSON. No explanation.

Format:
[
  {{"question": "..."}},
  {{"question": "..."}},
  {{"question": "..."}}
]

Generate 3 technical interview questions based on:

Skills: {resume_data.get("skills", [])}
Experience: {resume_data.get("experience_years", 0)}

Job Description:
{jd_text}
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        # 🔍 DEBUG (temporary)
        print("RAW LLM OUTPUT:\n", response.text)

        questions = extract_json_safe(response.text)

        # ✅ Fallback if LLM fails
        if not questions:
            print("Fallback triggered")

            return [
                {"question": "Explain your recent project and your role."},
                {"question": "How do you perform data cleaning in Python?"},
                {"question": "How would you optimize a slow SQL query?"}
            ]

        return questions

    except Exception as e:
        print("LLM Error:", e)

        return [
            {"question": "Explain your recent project."},
            {"question": "What tools do you use for data analysis?"},
            {"question": "How do you handle missing data?"}
        ]
    try:
        prompt = f"""
You are a technical interviewer.

Generate EXACTLY 3 interview questions.

Rules:
- Questions must be technical
- Based on candidate skills and job role
- Increasing difficulty (easy → medium → hard)

Return ONLY JSON array:
[
  {{"question": "..."}},
  {{"question": "..."}},
  {{"question": "..."}}
]

Candidate:
Skills: {resume_data.get("skills", [])}
Experience: {resume_data.get("experience_years", 0)}

Job Description:
{jd_text}
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return extract_json_safe(response.text)

    except Exception as e:
        print("LLM Error:", e)
        return []