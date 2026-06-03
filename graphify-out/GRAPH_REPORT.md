# Graph Report - .  (2026-06-03)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 120 nodes · 160 edges · 15 communities (14 shown, 1 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 13 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 9|Community 9]]

## God Nodes (most connected - your core abstractions)
1. `create_escalation()` - 9 edges
2. `first_present()` - 8 edges
3. `create_booking()` - 8 edges
4. `RamGrows Voice Front Desk Technical Plan` - 8 edges
5. `TwilioSmsService` - 6 edges
6. `fetchDashboardData()` - 6 edges
7. `create_app()` - 5 edges
8. `Settings` - 4 edges
9. `load_json()` - 4 edges
10. `call_id_from_payload()` - 4 edges

## Surprising Connections (you probably didn't know these)
- `Repo Operating Guide` --references--> `RamGrows Voice Front Desk Technical Plan`  [EXTRACTED]
  AGENTS.md → plans/2026-06-02-001-feat-voice-front-desk-plan.md
- `Active Plan Takes Priority Over Product Narrative` --rationale_for--> `RamGrows Voice Front Desk Technical Plan`  [EXTRACTED]
  AGENTS.md → plans/2026-06-02-001-feat-voice-front-desk-plan.md
- `Checkpoint Knowledge Graph Protocol` --semantically_similar_to--> `Controlled Dynamic Agent Policy`  [EXTRACTED] [semantically similar]
  AGENTS.md → cursor.md
- `FastAPI` --references--> `RamGrows Voice Front Desk Technical Plan`  [EXTRACTED]
  backend/requirements.txt → plans/2026-06-02-001-feat-voice-front-desk-plan.md
- `HTTPX` --conceptually_related_to--> `DeepSeek OpenAI-Compatible Proxy`  [INFERRED]
  backend/requirements.txt → docs/provider-notes.md

## Communities (15 total, 1 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.11
Nodes (24): Active Plan Takes Priority Over Product Narrative, Checkpoint Knowledge Graph Protocol, No Secrets Or PII In Code Or Graphs, Codex Semantic Graph Extraction Fallback, Voice Front Desk Implementation Checkpoint, Controlled Dynamic Agent Policy, Booking Request Demo Flow, Live Demo Script (+16 more)

### Community 1 - "Community 1"
Cohesion: 0.2
Nodes (7): get_call(), load_json(), build_system_prompt(), deepseek_headers(), make_http_client(), prepare_deepseek_payload(), proxy_chat_completion()

### Community 2 - "Community 2"
Cohesion: 0.22
Nodes (8): Home(), formatDate(), latestTime(), refresh(), selectCall(), fetchCallDetail(), fetchDashboardData(), getJson()

### Community 3 - "Community 3"
Cohesion: 0.18
Nodes (5): load_settings(), Settings, create_app(), client(), test_deepseek_proxy_reports_missing_api_key()

### Community 4 - "Community 4"
Cohesion: 0.47
Nodes (11): call_ended(), call_id_from_payload(), caller_name_from_payload(), caller_phone_from_payload(), create_booking(), create_escalation(), extract_tool_call(), first_present() (+3 more)

### Community 5 - "Community 5"
Cohesion: 0.22
Nodes (3): TwilioSmsService, RecordingSmsService, test_escalation_tool_creates_record_and_sends_sms_when_configured()

### Community 6 - "Community 6"
Cohesion: 0.36
Nodes (9): add_tool_event(), connect(), init_db(), json_dump(), row_to_dict(), rows_to_dicts(), transaction(), upsert_call() (+1 more)

### Community 7 - "Community 7"
Cohesion: 0.22
Nodes (10): Tight Live Demo Scope Rules, Repo Operating Guide, Cursor Operating Guide, Sensitive Status Question Demo Flow, Assistant Behavior Rules, Standalone V1 Without System 1 Monday.com Or CRM, System 4 The Front Desk Product Concept, Georgian Voice Path Must Be Live Tested (+2 more)

## Knowledge Gaps
- **9 isolated node(s):** `RamGrows Voice Front Desk backend package.`, `Active Plan Takes Priority Over Product Narrative`, `No Secrets Or PII In Code Or Graphs`, `Cursor Operating Guide`, `Controlled Dynamic Agent Policy` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TwilioSmsService` connect `Community 5` to `Community 3`, `Community 4`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Why does `RamGrows Voice Front Desk Technical Plan` connect `Community 0` to `Community 7`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Why does `create_escalation()` connect `Community 4` to `Community 5`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `TwilioSmsService` (e.g. with `Settings` and `create_app()`) actually correct?**
  _`TwilioSmsService` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RamGrows Voice Front Desk backend package.`, `Active Plan Takes Priority Over Product Narrative`, `No Secrets Or PII In Code Or Graphs` to the rest of the system?**
  _9 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.11 - nodes in this community are weakly interconnected._