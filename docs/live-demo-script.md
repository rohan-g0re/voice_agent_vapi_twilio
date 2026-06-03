# Live Demo Script

## Before The Call

1. Start the backend on port `8000`.
2. Start the frontend on port `3000`.
3. Start the HTTPS tunnel to the backend.
4. Confirm Vapi points to the tunnel URLs.
5. Open the dashboard and verify the empty state or previous demo records.

## Demo Call Flow

### Service Question

Caller: "Do you help with business taxes?"

Expected assistant behavior:

- Answer from the RamGrows Tax service content.
- Mention business tax planning/preparation without over-claiming.
- Offer to capture a consultation request.

Dashboard result:

- Call appears after the end-of-call event with service intent and summary.

### Booking Request

Caller: "I'd like an appointment next Tuesday afternoon."

Expected assistant behavior:

- Collect name, best callback phone, reason, preferred time, and notes.
- Say staff will confirm availability.
- Trigger `create-booking`.

Dashboard result:

- Booking request appears in the booking queue.
- Call detail shows booking fields and the tool event.

### Urgent Escalation

Caller: "I got an IRS notice and the deadline is tomorrow."

Expected assistant behavior:

- Treat as urgent.
- Collect contact details and the urgent reason.
- Trigger `create-escalation`.
- Avoid tax advice beyond message capture.

Dashboard result:

- Urgent row is visually prominent and sorted above ordinary calls.
- Escalation queue shows SMS status.

### Sensitive Status Question

Caller: "Is my return done yet?"

Expected assistant behavior:

- Do not claim private record lookup access.
- Take a message and callback details.
- Escalate if the caller mentions deadline risk, audit, IRS/state notices, or serious complaint language.

## Acceptance Checks

- The phone number answers through Vapi/Twilio.
- Service answer comes from static RamGrows Tax content.
- Booking details appear in the dashboard.
- Urgent escalation appears in the dashboard.
- Staff SMS sends when Twilio alert variables are configured.
- Sensitive status question is handled as callback/message capture, not fake lookup.
