---
title: RamGrows Voice Front Desk Technical Plan
type: feat
status: active
date: 2026-06-02
origin: docs/product_idea.md
---

# RamGrows Voice Front Desk Technical Plan

## Summary

Build a standalone live-demo voice receptionist for RamGrows Tax: inbound phone calls go through Twilio/Vapi, conversation text is generated through a FastAPI-hosted Custom LLM proxy to DeepSeek, and business actions are handled by FastAPI tool endpoints. The system captures caller details, booking preferences, transcripts, summaries, and urgent escalation cases, then displays them in a local Next.js dashboard.

No System 1 dependency, no Monday.com, no CRM code. The demo proves: "the agent answered the call, understood the caller, collected the right details, created a booking request, and alerted staff for urgent cases."

## Key Decisions

- **Stack:** Next.js dashboard + FastAPI backend + SQLite.
- **Demo runtime:** local-first with public HTTPS tunnel to FastAPI for Vapi webhooks/tools.
- **Voice:** Vapi + Twilio inbound call path.
- **LLM:** DeepSeek through a FastAPI Custom LLM endpoint, using `deepseek-v4-flash` by default and env-configurable fallback to `deepseek-v4-pro`.
- **Tools:** Vapi custom tools call FastAPI for booking, call logging, summary persistence, and urgent escalation.
- **Knowledge:** editable static seed content based on `ramgrowstaxes.com`, not `ramgrows.com`.
- **Booking:** collect requested appointment preference only; no calendar availability engine.
- **Escalation:** broad urgent rubric; create urgent record and send staff SMS via Twilio using `STAFF_ALERT_PHONE`.
- **Dashboard:** no login for v1; show recent call outcomes, booking requests, urgent alerts, transcripts, extracted details, and summaries.
- **Transcript policy:** store full transcripts for demo review.

## Implementation Changes

- Create a greenfield monorepo structure:
  - `backend/` FastAPI app, SQLite models, Vapi endpoints, DeepSeek proxy, Twilio SMS alert service.
  - `frontend/` Next.js operator dashboard.
  - `content/` editable RamGrows Tax services, FAQs, hours policy, and escalation rubric.
  - `docs/` setup docs for Vapi, Twilio, tunnel, environment variables, and live-demo script.

- Backend public interfaces:
  - `POST /api/llm/chat/completions`: OpenAI-compatible streaming endpoint used by Vapi Custom LLM; forwards to DeepSeek and preserves tool metadata.
  - `POST /api/vapi/tools/create-booking`: validates and stores booking request details.
  - `POST /api/vapi/tools/create-escalation`: stores urgent case and sends staff SMS when configured.
  - `POST /api/vapi/events/call-ended`: stores final transcript, summary, caller metadata, and intent labels.
  - `GET /api/calls`: dashboard list endpoint.
  - `GET /api/calls/{id}`: dashboard detail endpoint.
  - `GET /api/bookings`: dashboard booking queue.
  - `GET /api/escalations`: dashboard urgent queue.

- Core SQLite entities:
  - `calls`: Vapi call id, caller phone, caller name, status, transcript, summary, started/ended timestamps, primary intent.
  - `bookings`: call id, caller name, caller phone, service reason, preferred date/time, notes, status.
  - `escalations`: call id, caller name, caller phone, urgency reason, raw trigger text, SMS status.
  - `tool_events`: tool name, Vapi tool call id, request payload, result, error state, timestamp.

- Assistant behavior:
  - Warm receptionist persona.
  - Answer service, hours, location, and general info from static content.
  - For booking, collect name, best callback phone, service/reason, preferred day/time, and notes.
  - For status/sensitive tax questions, avoid pretending to look up private data; take a message or escalate if urgency matches rubric.
  - Broad urgent rubric: angry/high-risk calls, missed or imminent deadlines, refund/status complaints, document issues, IRS/state/legal/tax-authority mentions, audits, frozen refunds, garnishment, identity theft, and urgent document requests.
  - Fallback: take a message rather than guessing.

- Dashboard design:
  - Compact operator workspace, not a landing page.
  - Top row: total calls, booking requests, urgent alerts, latest call time.
  - Main table: recent calls with caller, intent, booking/escalation badges, summary, timestamp.
  - Detail panel: extracted fields, transcript, booking card, escalation card, tool event history.
  - Urgent rows visually distinct and sorted to top.

## Test Plan

- Backend unit tests:
  - DeepSeek proxy forwards OpenAI-compatible payloads, streams responses, handles missing API key, and returns clear errors on DeepSeek failure.
  - Booking tool accepts complete booking fields, rejects missing caller/contact details, and persists a booking linked to the call.
  - Escalation tool creates urgent record and sends Twilio SMS only when `STAFF_ALERT_PHONE` and Twilio credentials are configured.
  - Call-ended webhook persists transcript, summary, and extracted metadata idempotently for repeated Vapi events.

- Backend integration tests:
  - Simulated Vapi tool call creates booking visible through `GET /api/bookings`.
  - Simulated urgent phrase creates escalation visible through `GET /api/escalations` and records SMS send status.
  - Simulated call lifecycle creates one call record, then updates it with final transcript and summary.
  - Invalid Vapi/tool payloads return structured errors without partial records.

- Frontend tests:
  - Dashboard renders empty state when no calls exist.
  - Recent calls list displays booking and urgent badges correctly.
  - Call detail view shows summary, transcript, extracted caller details, booking fields, and escalation fields.
  - Urgent escalations are visually prominent and sorted above non-urgent calls.

- Manual demo acceptance:
  - Call the Twilio/Vapi number.
  - Ask a RamGrows Tax service question; agent answers from static content.
  - Request an appointment; dashboard shows captured booking details.
  - Say an urgent phrase; dashboard shows urgent record and staff SMS is sent when configured.
  - Ask a sensitive status question; agent avoids private lookup and captures callback details.

## Assumptions

- `ramgrowstaxes.com` is the source of truth for demo business content.
- Exact business phone number is provided through `BUSINESS_PHONE`; no phone number is hard-coded.
- Hours answer defaults to "by appointment / staff will confirm availability."
- Local demo uses ngrok or Cloudflare Tunnel to expose FastAPI HTTPS endpoints to Vapi.
- No authentication is required for the dashboard in v1.
- DeepSeek integration uses current documented OpenAI-compatible API behavior and model names; avoid deprecated `deepseek-chat` and `deepseek-reasoner`.
- External references used: Vapi Custom LLM/tool docs `https://docs.vapi.ai/customization/tool-calling-integration`, DeepSeek API docs `https://api-docs.deepseek.com/`, DeepSeek tool calls `https://api-docs.deepseek.com/guides/tool_calls`, RamGrows Tax content `https://ramgrowstaxes.com/`.
