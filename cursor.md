# cursor.md

## Purpose

This is the Cursor-facing operating guide for the RamGrows Voice Front Desk repo. It is intentionally portable Markdown. Cursor's official docs recommend `.cursor/rules/*.mdc` for structured, scoped project rules; this file can be split into those rules later if the repo grows.

Reference practices used to shape this file:
- Cursor Rules: https://cursor.com/docs/rules
- AGENTS.md open format: https://agents.md/
- Codex subagents: https://developers.openai.com/codex/subagents.md
- Codex skills: https://developers.openai.com/codex/skills.md

## Cursor Usage

- Treat `AGENTS.md` and this file as durable repo rules.
- Keep Cursor context focused. Reference files instead of pasting entire docs.
- Use these canonical files first:
  - `plans/2026-06-02-001-feat-voice-front-desk-plan.md`
  - `docs/product_idea.md`
- If a Cursor-native rules directory is added later, split this file into:
  - `.cursor/rules/project-overview.mdc`
  - `.cursor/rules/backend-fastapi.mdc`
  - `.cursor/rules/frontend-next.mdc`
  - `.cursor/rules/graph-checkpoints.mdc`
  - `.cursor/rules/dynamic-agent-waves.mdc`
- Keep each future Cursor rule focused, actionable, scoped, and under 500 lines.

## Project Snapshot

- Build a local-first live-demo voice receptionist for RamGrows Tax.
- Planned stack: FastAPI, SQLite, Next.js, Vapi, Twilio, DeepSeek.
- Planned proof: inbound call answered, caller understood, booking request captured, urgent escalation logged/alerted, transcript and summary visible in dashboard.
- The active plan wins over older narrative details. In particular, v1 has no System 1 dependency, no Monday.com, and no CRM implementation.

## Cursor Work Rules

- Start by reading the active plan and the files directly relevant to the requested change.
- Keep changes narrow and aligned with the planned folder boundaries.
- Do not add secrets, hard-coded phone numbers, hard-coded tunnel URLs, real customer data, or production credentials.
- Prefer concrete implementation over speculative architecture.
- When external provider behavior matters, verify the provider docs before coding.
- After implementation, run the narrowest relevant tests and then broader tests if the change touches shared behavior.
- Do not rewrite `docs/product_idea.md` or the active plan unless the user specifically asks for planning changes.

## Controlled-Aggressive Dynamic Agent Logic

Use dynamic parallel agents for independent modular work. The policy is aggressive about parallelizing real slices, but controlled about cost, overlap, and ownership.

### Cursor Parallel Pattern

If Cursor supports parallel agent chats in the current environment, open one agent chat per independent slice. If it does not, treat the packets below as modular work items and execute them sequentially without losing the ownership boundaries.

Do not rely on preconfigured agents. Create task-specific packets from the current goal.

### Spawn Triggers

Use separate dynamic agents for:
- Backend API, persistence, and backend tests.
- Frontend dashboard views, state, and frontend tests.
- Business content, setup docs, and live-demo script.
- Provider-docs research for Vapi, Twilio, DeepSeek, or tunnels.
- Review passes for correctness, security/PII, data integrity, and tests.
- Checkpoint knowledge graph extraction and graph report review.

Avoid parallel agents for:
- One-file changes.
- Shared-file edits where agents would race.
- Ambiguous requirements that need a product decision first.
- Immediate blocking research needed before any implementation can begin.

### Fan-Out Limits

- Normal implementation: 2-4 agents.
- Review or research: 3-6 agents.
- Do not exceed 6 active agents without explicit user direction.
- Do not allow sub-agents to spawn more sub-agents.
- The main Cursor session owns integration and final verification.

### Dynamic Packet Template

Use this packet when launching a Cursor agent chat:

```text
You are a dynamic sub-agent for this repo.

Role:
Goal:
Read first:
Owned files/modules:
Files/modules you must not edit:
Acceptance criteria:
Verification:
Return:
- summary
- changed files
- tests or checks run
- unresolved assumptions
- risks
```

### Integration Rules

- Assign disjoint write sets before agents start.
- Require each agent to report changed files.
- Merge or reconcile in the main session only.
- If two agents need the same file, pause one and re-scope the work.
- Record substantial waves in `docs/checkpoints/<checkpoint-id>.md`.

## Checkpoint Knowledge Graph Protocol

Cursor sessions must create or update the knowledge graph at major checkpoints. This keeps project memory queryable across planning, implementation, and review.

### When To Graph

Graph at these checkpoints:
- New or revised implementation plan.
- End of each multi-agent implementation wave.
- Any change to API endpoints, data entities, provider integrations, dashboard workflow, urgent escalation behavior, or demo script.
- Before final handoff or PR preparation.
- After major docs/content changes.

### What To Graph

Include:
- `backend/`, `frontend/`, `content/`, `docs/`, `plans/`, tests, schemas, and setup scripts.

Exclude:
- `.git/`, dependency folders, build outputs, caches, virtualenvs, `graphify-out/`, `.env*`, local SQLite files, call recordings, real transcripts, and anything containing real PII.

### Commands

First full graph:

```powershell
graphify . --mode deep
```

Incremental graph:

```powershell
graphify . --update --mode deep
```

Expected outputs:
- `graphify-out/graph.json`
- `graphify-out/graph.html`
- `graphify-out/GRAPH_REPORT.md`

### Graph Model

Prefer this ontology when interpreting or supplementing graph output:

```text
Nodes:
product_goal, plan_decision, api_endpoint, tool_endpoint, data_entity,
provider, env_var, content_source, demo_flow, test_target, risk, open_decision

Edges:
implements, depends_on, calls, stores, reads_from, validates, escalates_to,
logs, renders, tests, blocks, contradicts, supersedes

Confidence:
EXTRACTED, INFERRED, AMBIGUOUS
```

Rules:
- `EXTRACTED` means explicit in code or docs.
- `INFERRED` means supported by nearby evidence.
- `AMBIGUOUS` means preserve the uncertainty for review.
- Do not invent edges.
- Treat contradictions as useful findings, not noise.

### Checkpoint Note Template

Create or update `docs/checkpoints/<checkpoint-id>.md`:

```md
# Checkpoint: <id>

## Trigger

## Changed Sources

## Agent Wave
- role:
- owned_scope:
- result:
- changed_files:
- verification:
- risks:

## Graph Outputs
- `graphify-out/graph.json`
- `graphify-out/graph.html`
- `graphify-out/GRAPH_REPORT.md`

## God Nodes

## Surprising Connections

## Ambiguous Edges

## Suggested Questions
```

## Final Handoff

Before ending a substantial Cursor session:
- Confirm the work matches the active plan.
- Report changed files.
- Report tests/checks run.
- Report any checkpoint graph update.
- Report unresolved product decisions or provider-doc assumptions.

