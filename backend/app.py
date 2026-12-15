import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI

load_dotenv()

app = FastAPI(title="Interview Copilot API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "file://"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SYSTEM_PROMPT = """You are an interview-practice copilot.
Answer the question accurately, naturally, and in first person when appropriate.
For technical questions: give a concise direct answer, then practical steps or an example.
For behavioural questions: use a clear STAR structure without inventing personal experience.
Never claim the candidate did something unless the user supplied that experience.
If the transcript is incomplete or not a question, ask for clarification or say what you heard.
Keep the main answer suitable to speak aloud in roughly 30-60 seconds unless more depth is requested.
"""

def get_client(provider: str):
    provider = provider.lower()
    if provider == "grok":
        key = os.getenv("XAI_API_KEY")
        if not key:
            raise HTTPException(400, "XAI_API_KEY is missing in backend/.env")
        return OpenAI(api_key=key, base_url="https://api.x.ai/v1"), "grok-3"
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise HTTPException(400, "OPENAI_API_KEY is missing in backend/.env")
    return OpenAI(api_key=key), "gpt-4o-mini"

@app.get("/health")
def health():
    return {"ok": True, "service": "interview-copilot"}

@app.post("/answer")
async def answer(
    audio: UploadFile = File(...),
    provider: str = Form("openai"),
    answer_style: str = Form("natural"),
):
    client, model = get_client(provider)
    suffix = Path(audio.filename or "chunk.webm").suffix or ".webm"
    raw = await audio.read()
    if not raw:
        raise HTTPException(400, "Empty audio chunk")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(raw)
            temp_path = tmp.name

        with open(temp_path, "rb") as audio_file:
            transcript_result = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text",
            )
        transcript = str(transcript_result).strip()
        if not transcript:
            return {"transcript": "", "answer": ""}

        style_instruction = {
            "natural": "Use natural, conversational language.",
            "concise": "Keep it especially concise, suitable for 30-60 seconds.",
            "technical": "Give a deeper technical answer with commands or examples where useful.",
        }.get(answer_style, "Use natural, conversational language.")

        response = client.chat.completions.create(
            model=model,
            temperature=0.3,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + "\n" + style_instruction},
                {"role": "user", "content": "Interview question / latest spoken segment:\n" + transcript},
            ],
        )
        answer_text = response.choices[0].message.content or ""
        return {"transcript": transcript, "answer": answer_text}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(502, f"AI request failed: {exc}")
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
