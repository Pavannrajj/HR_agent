from fastapi import FastAPI
from pydantic import BaseModel
from interview.interview_agent import generate_questions   # your logic

app = FastAPI()

class InterviewRequest(BaseModel):
    resume_data: dict
    jd_text: str

@app.post("/start-interview")
def start_interview(data: InterviewRequest):
    questions = generate_questions(data.resume_data, data.jd_text)
    return {
        "questions": questions
    }