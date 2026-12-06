# Voice Agent

<p align="center">
  <img src="docs/img/cover.jpg" alt="Voice Agent cover" width="560">
</p>

A telephone front desk for a small firm. Callers talk to a Vapi voice agent over Twilio; a FastAPI backend answers from static business content, books appointments, and sends a staff SMS for urgent calls. A Next.js dashboard shows the results.

## How it works

- `POST /api/llm/chat/completions`: DeepSeek-backed custom LLM endpoint for each conversation turn.
- `POST /api/vapi/tools/create-booking` and `POST /api/vapi/tools/create-escalation`: tool calls from the agent.
- `POST /api/vapi/events/call-ended`: stores the call record.
- Everything is kept in SQLite; the dashboard lists calls, bookings and escalations.

## Run

Backend setup and environment variables are in [docs/setup.md](docs/setup.md).

```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

## Layout

- `backend/`: FastAPI app and tests
- `frontend/`: Next.js operator dashboard
- `content/`: business info, FAQs, escalation rubric
- `docs/`: setup, provider notes, demo script
