# Interview Copilot (macOS MVP)

A local desktop practice/consented-assistance app:
- Captures microphone audio only after the user clicks **Start listening**.
- Sends short audio chunks to the backend for transcription.
- Sends detected text to OpenAI or xAI Grok for a suggested answer.
- Streams transcript and answer updates to the desktop UI.

This app does **not** capture system audio, bypass screen-sharing indicators, hide itself from screen-sharing tools, or conceal AI use. Use it for mock interviews or where the interviewer permits AI assistance.

## Requirements
- macOS 13+
- Python 3.11+
- Node.js 20+
- OpenAI API key and/or xAI API key

## 1. Backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and add your API keys.

Run:
```bash
uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

## 2. Desktop setup

In a second terminal:
```bash
cd desktop
npm install
npm start
```

On first launch, allow microphone access when macOS asks. Click **Start listening** to begin. Click **Stop** to end the session.

## Provider selection
Choose OpenAI or Grok in the app. For Grok, the backend uses xAI's OpenAI-compatible API endpoint.

## Notes
- The MVP records short microphone chunks (about 5 seconds) and transcribes them. This is not word-perfect simultaneous interpretation; expect a few seconds of delay.
- Do not paste API keys into the renderer/UI. Keep them only in `backend/.env`.
- For production, add authentication, rate limits, secure key storage, audio retention controls, and explicit consent UX.
