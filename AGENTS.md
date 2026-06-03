# AGENTS.md

## Purpose

This file is the repo-level operating guide for coding agents working on the RamGrows Voice Front Desk system. Treat it as durable project guidance, not as product documentation. The product source of truth lives in `docs/` and `plans/`.

Reference practices used to shape this file:
- AGENTS.md open format: https://agents.md/
- Codex AGENTS.md guidance: https://developers.openai.com/codex/guides/agents-md.md
- Codex skills guidance: https://developers.openai.com/codex/skills.md
- Codex subagents guidance: https://developers.openai.com/codex/subagents.md

## Project Context

- Product: a live-demo AI phone front desk for RamGrows Tax.
- Current active plan: `plans/2026-06-02-001-feat-voice-front-desk-plan.md`.
- Product narrative: `docs/product_idea.md`.
- If the active plan and product narrative conflict, follow the active plan for implementation.
- Current planned stack: FastAPI backend, SQLite persistence, Next.js operator dashboard, Vapi/Twilio inbound call path, DeepSeek via FastAPI Custom LLM proxy.
- Current planned directories: `backend/`, `frontend/`, `content/`, and `docs/`.
- Current plan explicitly says no System 1 dependency, no Monday.com, and no CRM code for v1, even though the product narrative discusses those future integrations.

## Work Rules

- Read the active plan before implementation work.
- Inspect existing files before inventing structure.
- Keep demo scope tight: prove answering, understanding, booking capture, urgent escalation, transcript/summary storage, and dashboard visibility.
- Never hard-code secrets, phone numbers, API keys, tunnel URLs, or business credentials.
- Use environment variables for external credentials and document required names.
- Do not put real customer data, tax records, call recordings, `.env*`, SQLite runtime databases, or private transcripts into generated knowledge graphs or committed docs.
- For sensitive tax-status questions, preserve the planned behavior: take a message or escalate; do not pretend to access private records unless a demo fixture explicitly exists.
- Use `ramgrowstaxes.com` as the planned business-content source when building seed content.
- Update tests or add focused tests for changed behavior once implementation files exist.
- If package scripts or test commands are missing, inspect the relevant `package.json`, `pyproject.toml`, `requirements.txt`, or local docs before choosing commands.

## Expected Architecture Boundaries

- `backend/`: FastAPI app, Vapi webhooks/tool endpoints, DeepSeek proxy, SQLite models, Twilio SMS alert service, backend tests.
- `frontend/`: Next.js operator dashboard, call list, detail panel, booking queue, urgent queue, frontend tests.
- `content/`: editable business seed content: services, FAQs, hours policy, escalation rubric.
- `docs/`: setup guides, live-demo script, checkpoint notes, external-provider notes.
- `plans/`: planning docs; do not silently rewrite plan decisions during implementation.

## Dynamic Sub-Agent Policy

Use dynamic sub-agents aggressively for modular parallel work, but keep the fan-out controlled. "Aggressive" here means parallelizing independent slices early; it does not mean spawning agents for every small task or allowing recursive delegation.

### When To Spawn

Spawn dynamic agents when at least two slices can progress independently:
- Backend endpoint/model/test slice.
- Frontend dashboard/component/test slice.
- Content/docs/setup slice.
- Provider-docs research slice.
- Code review slices such as correctness, security, tests, and data integrity.
- Knowledge-graph extraction or graph audit slices.

Do not spawn for:
- Single-file edits.
- Immediate blockers that the main agent needs before it can proceed.
- Tasks with overlapping write ownership.
- Work that would require agents to guess missing requirements.
- Recursive fan-out unless the user explicitly asks for it.

### Fan-Out Defaults

- Default implementation wave: 2-4 agents.
- Default review/research wave: 3-6 agents.
- Hard cap: 6 concurrent agents unless the user explicitly asks for more.
- Keep write sets disjoint. One owner per file or module per wave.
- The main agent owns orchestration, conflict resolution, final verification, and user-facing summary.

### Dynamic Agent Packet

Create agents from the task shape, not from preconfigured personas. Each agent gets a packet with:

```text
Role:
Goal:
Source context:
Owned files or modules:
Forbidden files or modules:
Expected output:
Verification command or evidence:
Handoff format:
```

Agents must report changed files, assumptions, unresolved risks, and verification results. Agents must not revert edits made by others.

### Wave Log

For substantial work, record waves in `docs/checkpoints/<checkpoint-id>.md`:

```md
## Agent Wave
- checkpoint_id:
- parent_task:
- agents:
  - role:
    owned_scope:
    result:
    changed_files:
    verification:
    open_risks:
```

## Checkpoint Knowledge Graph Protocol

Create or update a graph at meaningful checkpoints so future agents can reason over the repo instead of rediscovering relationships.

### Checkpoint Triggers

Run the graph protocol:
- After creating or materially changing an implementation plan.
- After each multi-agent implementation wave.
- Before a PR or final handoff.
- After changing architecture, data models, public API shapes, provider integrations, or demo flow.
- After adding or changing major docs in `docs/`, `plans/`, or `content/`.

Skip only for tiny edits that do not change behavior, architecture, docs, or tests.

### Corpus Rules

Include:
- Source code under `backend/` and `frontend/`.
- Project docs under `docs/`, `plans/`, and `content/`.
- Test files and API schemas.

Exclude:
- `.git/`, `node_modules/`, `.next/`, `dist/`, `build/`, `.venv/`, `venv/`, `__pycache__/`, `.pytest_cache/`, `coverage/`, `graphify-out/`.
- `.env*`, secrets, local databases, recordings, call transcripts with real PII, generated tunnel logs, and customer data.

### Graph Commands

First full checkpoint:

```powershell
graphify . --mode deep
```

Subsequent checkpoints:

```powershell
graphify . --update --mode deep
```

If the CLI is missing, install the local graphify package/tooling before proceeding and document the install step in the checkpoint note. Keep generated outputs in `graphify-out/`.

### Graph Ontology

Use these node types when reviewing or manually augmenting graph output:
- `product_goal`
- `plan_decision`
- `api_endpoint`
- `tool_endpoint`
- `data_entity`
- `provider`
- `env_var`
- `content_source`
- `demo_flow`
- `test_target`
- `risk`
- `open_decision`

Use these edge relations:
- `implements`
- `depends_on`
- `calls`
- `stores`
- `reads_from`
- `validates`
- `escalates_to`
- `logs`
- `renders`
- `tests`
- `blocks`
- `contradicts`
- `supersedes`

Every edge must carry one confidence label:
- `EXTRACTED`: explicit in code or docs.
- `INFERRED`: defensible from adjacent evidence.
- `AMBIGUOUS`: uncertain and needs review.

Never invent an edge to make the graph look complete.

### Checkpoint Report

After graph generation:
- Open `graphify-out/GRAPH_REPORT.md`.
- Copy the important findings into `docs/checkpoints/<checkpoint-id>.md`.
- Include god nodes, surprising connections, unresolved ambiguous edges, and suggested next questions.
- Link the checkpoint to the implementation wave or plan section that caused it.

Minimum checkpoint note:

```md
# Checkpoint: <id>

## Why This Checkpoint Exists

## Changed Sources

## Graph Outputs
- `graphify-out/graph.json`
- `graphify-out/graph.html`
- `graphify-out/GRAPH_REPORT.md`

## God Nodes

## Surprising Connections

## Ambiguous Or Risky Edges

## Suggested Questions

## Agent Wave Log
```

## Review Expectations

Before finishing substantial work:
- Re-read the active plan and verify the implementation still matches it.
- Run relevant tests or explain exactly why tests could not be run.
- Check that no secrets or PII were introduced.
- If a checkpoint trigger fired, update the knowledge graph and checkpoint note.
- Summarize changed files, verification, and remaining risks.

## graphify

This project has a graphify knowledge graph at graphify-out/.

Rules:
- Before answering architecture or codebase questions, read graphify-out/GRAPH_REPORT.md for god nodes and community structure
- If graphify-out/wiki/index.md exists, navigate it instead of reading raw files
- For cross-module "how does X relate to Y" questions, prefer `graphify query "<question>"`, `graphify path "<A>" "<B>"`, or `graphify explain "<concept>"` over grep — these traverse the graph's EXTRACTED + INFERRED edges instead of scanning files
- After modifying code files in this session, run `graphify update .` to keep the graph current (AST-only, no API cost)
