import asyncio
import websockets
import json
from interview_agent import generate_questions
from ats_agent.ats_agent import run_pipeline   # your existing file

async def handler(websocket):
    async for message in websocket:
        data = json.loads(message)

        if data["type"] == "start_interview":
            file_path = data["file"]

            with open(file_path, "rb") as f:
                result = run_pipeline(f)

            questions = generate_questions(
                {"skills": result["matched_skills"], "experience_years": 1},
                result["retrieved_jd"]
            )

            for q in questions:
                await websocket.send(json.dumps({
                    "type": "question",
                    "data": q["question"]
                }))

async def main():
    async with websockets.serve(handler, "localhost", 8765):
        print("WebSocket running...")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())