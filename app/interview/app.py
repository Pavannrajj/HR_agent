import streamlit as st
import asyncio
import websockets
import json

st.title("AI Interview Agent")

uploaded_file = st.file_uploader("Upload Resume", type=["pdf"])

if uploaded_file:
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())

    if st.button("Start Interview"):

        async def run_ws():
            uri = "ws://localhost:8765"

            async with websockets.connect(uri) as ws:
                await ws.send(json.dumps({
                    "type": "start_interview",
                    "file": "temp.pdf"
                }))

                questions = []
                for _ in range(3):
                    msg = await ws.recv()
                    data = json.loads(msg)
                    questions.append(data["data"])

                return questions

        questions = asyncio.run(run_ws())

        st.subheader("Interview Questions")

        answers = []
        for i, q in enumerate(questions):
            st.write(f"Q{i+1}: {q}")
            ans = st.text_area(f"Your Answer {i+1}")
            answers.append(ans)