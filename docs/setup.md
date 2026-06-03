# RamGrows Voice Front Desk Setup

## Backend

Create a virtual environment and install dependencies from `backend/`:

```powershell
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Required environment variables:

| Name | Purpose |
| --- | --- |
| `DEEPSEEK_API_KEY` | DeepSeek API key for `/api/llm/chat/completions`. |
| `BUSINESS_PHONE` | Business callback phone read by the assistant prompt. |
| `DATABASE_PATH` | Optional SQLite path. Defaults to `backend/ramgrows_voice.db`. |

Optional SMS escalation variables:

| Name | Purpose |
| --- | --- |
| `STAFF_ALERT_PHONE` | Staff destination for urgent SMS alerts. |
| `TWILIO_ACCOUNT_SID` | Twilio account SID. |
| `TWILIO_AUTH_TOKEN` | Twilio auth token. |
| `TWILIO_FROM_PHONE` | Twilio sender number. |

Optional DeepSeek variables:

| Name | Default |
| --- | --- |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | `deepseek-v4-flash` |
| `DEEPSEEK_FALLBACK_MODEL` | `deepseek-v4-pro` |
| `DEEPSEEK_TIMEOUT_SECONDS` | `45` |

Run tests:

```powershell
cd backend
python -m pytest
```

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

Set `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` if the backend is not on the default URL.

## Local Tunnel

Expose the FastAPI backend to Vapi:

```powershell
ngrok http 8000
```

Use the HTTPS tunnel URL in Vapi:

- Custom LLM URL: `https://<tunnel>/api/llm/chat/completions`
- Booking tool URL: `https://<tunnel>/api/vapi/tools/create-booking`
- Escalation tool URL: `https://<tunnel>/api/vapi/tools/create-escalation`
- End-of-call webhook URL: `https://<tunnel>/api/vapi/events/call-ended`

## Vapi Tool Shapes

`create-booking` arguments:

```json
{
  "call_id": "vapi-call-id",
  "caller_name": "Caller name",
  "caller_phone": "CALLER_PHONE_PLACEHOLDER",
  "service_reason": "Personal filing",
  "preferred_time": "Tuesday afternoon",
  "notes": "Optional notes"
}
```

`create-escalation` arguments:

```json
{
  "call_id": "vapi-call-id",
  "caller_name": "Caller name",
  "caller_phone": "CALLER_PHONE_PLACEHOLDER",
  "urgency_reason": "IRS notice deadline tomorrow",
  "raw_trigger_text": "Caller said the IRS deadline is tomorrow"
}
```

Vapi custom tools can post the standard `message.toolCallList` payload; the backend also accepts the direct JSON shapes above for local testing.
