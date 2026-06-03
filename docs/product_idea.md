# RamGrows AI — Product Concept
## System 4: "The Front Desk"
*The English telephonic voice agent. The phone line that currently rings into the void becomes an agent that answers every call, handles the routine, and only interrupts a human when it genuinely matters.*

---

### Framing

The Front Desk is built standalone for the demo and can be **called live in the room.** Where it would normally write a call outcome into Monday.com, it instead runs a real endpoint that logs the Monday.com-shaped payload locally — the seam is built, the credentials are the only thing missing. **Demo-first, production-seamed.**

### The one-line architecture

**Twilio carries the call, Vapi runs the conversation, Claude is the brain, FastAPI is the hands — and the hands are the same ones System 1 already built.** The Front Desk is not a separate product; it is **System 1's backend reachable by voice.** The knowledge that answers a website chat question is the same knowledge that answers a phone question. The endpoint the website form books through is the same one the voice agent books through.

---

## The product story

RamGrows has phone numbers everywhere and not enough humans to answer them — so calls go unanswered, leads leak, and clients feel ignored, especially during tax season when the phone never stops. Hiring seasonal receptionists is expensive and they still can't cover 24/7 or multiple languages.

The Front Desk answers **every** inbound call instantly, around the clock. It handles the predictable questions and bookings end-to-end, and escalates only a genuine emergency — a **"P-zero"** — to a person. It makes a tiny family firm sound like it has a fully staffed front office.

---

## What a call actually sounds like (the caller journey)

> **Ring →** Agent: *"Thank you for calling RamGrows, this is the front desk — how can I help?"*
> **Caller:** *"Hi, do you guys do business taxes?"*
> **Agent:** *(answers from the same service knowledge the website chatbot uses)* "Yes — we handle business filings including 1120 and 1065 returns. Would you like to book a consultation?"
> **Caller:** *"Yeah, sometime next week."*
> **Agent:** *(books the slot, confirms)* "Done — you're set for Tuesday at 2pm, you'll get a confirmation by text."
> **Caller:** *"Also, is my refund back yet?"*
> **Agent:** *(recognizes this needs an authenticated lookup or a human)* "I can have someone check that and call you right back — is this the best number?"

One call: a service question answered, an appointment booked, and a sensitive question correctly handed off. No human touched it until the one moment a human was actually needed.

---

## The query types it handles (the demo workflow)

The agent is configured around a set of **intents**, each a branch in the conversation:

1. **Service questions** (*"do you do X?"*) — answered from the **same Supabase service catalog** the System 1 chatbot uses. One knowledge base, two channels.
2. **Hours / location / general info** — answered directly.
3. **Booking** — captures name, reason, and preferred time; writes the appointment; confirms by text.
4. **Status questions** (*"is my return done?", "did you get my documents?"*) — these require client data; in the demo the agent either reads from the **same FastAPI/Supabase backend** for a known demo client, or takes a message and flags for callback.
5. **P-zero escalation** — an IRS deadline notice, a frozen refund, anything matching the firm's emergency rubric → warm transfer to a human or an urgent flagged message.
6. **Fallback** — when confused, it **gracefully takes a message rather than guessing.**

> **Product note:** Defining the P-zero rubric is a **product decision, not a coding one.** An agent that escalates everything is just a voicemail; one that escalates nothing is a liability. This rubric must come from the founder — what genuinely counts as an emergency for a tax firm.

---

## Where the stack lives

| Piece | Role |
|---|---|
| **Twilio** | Owns the phone number and the carrier connection — the actual telephony. We don't build a phone network. |
| **Vapi** | Orchestration layer that ties the call together, manages the real-time loop, and handles turn-taking / interruption — the genuinely hard parts of voice. Lets us swap each component independently. |
| **Deepgram** | Speech-to-text (caller's words → text), chosen for low-latency streaming. |
| **ElevenLabs** | Text-to-speech (agent's words → natural voice). |
| **Claude** | The brain: decides intent, forms the response, follows the escalation rules. |
| **FastAPI** | The agent's **hands.** Every time the agent needs to *do* something real — look up a service, book a slot, check a client's status, log the call, fire the Monday.com seam — Vapi calls a **FastAPI tool endpoint**: the very same endpoints System 1 uses. |

**The pipeline:** Twilio receives the call → audio streams to Vapi → Deepgram transcribes → Claude (with retrieved context from FastAPI/Supabase) decides what to say and do → ElevenLabs speaks it → for any real action, Vapi calls a FastAPI tool endpoint → response flows back into the conversation.

---

## English now, Georgian-ready (the honest framing — say it before they ask)

The demo agent runs in **English**, because English is the lowest-latency, best-supported path and it proves the engine end-to-end cleanly.

But RamGrows' callers mostly speak **Georgian** — so the positioning is exact and honest:

> *"This is the engine, validated in English. Georgian is the same architecture with the STT and TTS providers swapped to Georgian-capable ones — and I'd prove the latency and accuracy on a live test call before we put Georgian in front of real clients, because Georgian real-time speech is the one piece that has to be **heard, not assumed.**"*

Text-to-speech in Georgian is well supported; real-time Georgian speech-to-text is the piece to validate on an actual call. **Demo English, promise Georgian-with-a-tested-caveat. Never claim Georgian quality unheard.**

---

## The Monday.com seam

Same pattern as System 1: when a call ends, `logCallToCRM(call)` runs — locally in the demo, Monday.com later. A booked appointment or a P-zero flag is built to the Monday.com item shape, ready to sync.

---

## Why this is System 1's backend with a phone attached

The strongest architectural point to make in the room: **the Front Desk shares System 1's spine.** FastAPI is the single brain; Supabase is the single memory.

- The service knowledge that answers a website chat question is the **same** knowledge that answers a phone question.
- The booking endpoint the website form calls is the **same** one the voice agent calls.
- The Monday.com seams are the **same** pattern in both.

Build the backend once, and the website and the phone line are two interfaces onto it. That's what lets a tiny firm look like it has a 24/7 staffed front office.

---

## Demo moments that win the room

- **Call the number live in the room.** It answers in under a second and handles a service question, a booking, and a graceful "I'll have someone call you back" — all in one call.
- Show that the voice agent's service answer and the website chatbot's service answer come from the **same Supabase knowledge base.** *"One brain, two doors."*
- Trigger a **P-zero phrase** and show the escalation fire.

---

## Open decisions before build

- Get the **P-zero escalation rubric** from the founder (the emergency definition).
- Confirm the **Twilio number** provisioning and the Vapi account for the demo.
- Decide which **demo client record** the agent can read for a live "status" lookup.

---

## Roadmap line

The Front Desk runs standalone and callable today, in English. The two things not yet live are the Monday.com call-logging (real endpoint, logged payload, real schema) and the Georgian voice path (architected, swap-ready, to be live-tested). Everything else is real. That's the difference between *"we'll build a voice agent"* and *"call this number right now."*