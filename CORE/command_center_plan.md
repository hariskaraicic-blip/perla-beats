# HERMES Command Center — 48h Implementation Plan

## Status: Phase 1 Complete — Architecture Mapped & Schedule Set

### Existing Architecture (Inspected)

```
┌─────────────────────────────────────────────────────────────────────┐
│  L5 INTERFACE  —  JARVIS :8765 (Dashboard + API)                   │
│     server.py (stdlib ThreadingHTTPServer)                          │
│     dashboard.html (blue animated, JS)                              │
│     jarvis_voice.py (NeMo ASR + edge-tts, /api/voice)               │
│     ──> /api/health, /api/scan, /api/apps, /api/project/state       │
│     ──> /api/project/optimize (NIM fast), /api/project/execute       │
│     ──> /api/voice (start/stop/say/listen)                          │
│     ──> /api/open (Chrome Profile 1 OR Explorer folder)              │
├─────────────────────────────────────────────────────────────────────┤
│  L4 CORE (NEW — the unified kernel)                                  │
│     core.py        — health, router, state, ledger                  │
│     registry.json  — services, ports, tokens, start_cmds              │
│     state.json     — single source of truth (collected)               │
│     ledger.json    — revenue → 10% to foundation                      │
│     watchdog.py    — cron every 5min, restart dead services           │
│     daily_executor.py — 1 daily task via NIM + status report          │
│     orchestrator.py  — role-based delegation (reason/fast/creative/   │
│                        code/voice) → NIM / xAI / Mistral / NeMo      │
│     nim.py         — NVIDIA NIM API (40RPM free, integrate.api.nvidia)│
│     nim_integration.py — NimIntegration class, model routing          │
│     nim_router.py  — Cloudflare Worker routing                      │
│     worker_department.py — 25 AI workers (Strategy/Product/Growth/    │
│                        Finance Directors + Execution Workers)         │
│     ci_cd_pipeline.py — 5-phase CI/CD (Root Cause → Live Knowledge →  │
│                        New Ideas → Implementation → Optimize)        │
│     business_framework.py — 7 revenue pillars ($5.1M/year target)   │
│     ARHITEKTURA.md — Bosnian architecture doc                       │
├─────────────────────────────────────────────────────────────────────┤
│  L3 AGENTS                                                           │
│     Odysseus :7000 (project/active/odysseus/app.py, pyco re.14)       │
│     Ollama   :11434 (llama3.2:3b, qwen2.5-coder:3b, hermes3:3b)      │
│     Kimi WB  :10086 (browser control)                                │
│     ── PLUS: Claude Code, Codex, OpenCode (orchestration layer)       │
├─────────────────────────────────────────────────────────────────────┤
│  L2 SKILLS — 39 categories (platform-managed)                       │
│     local-ai-jarvis-voice, hermes-agent-skill-authoring,            │
│     cloudflare-pages-shop-deploy, local-ai-war-rig, etc.             │
├─────────────────────────────────────────────────────────────────────┤
│  L1 DATA                                                             │
│     C: 465GB SSD (74.9% full) — ready-for-work workspace              │
│     G: 465GB (76.1%) — future projects                                  │
│     H: 465GB (76.1%) — everything-to-be-saved                         │
│     projects/active: AIOS, atlas-os, atlas500, odysseus, OmniRoute,   │
│                       superpowers                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Live Services (verified via curl)
| Service   | Port | Health | Notes                     |
|-----------|------|--------|---------------------------|
| Odysseus  | 7000 | 200    | Local AI core             |
| JARVIS    | 8765 | 200    | Dashboard + voice ready   |
| Kimi WB   | 10086| 404    | Alive (root returns 404)  |
| Ollama    | 11434| 200    | 4 models loaded           |
| NIM       | cloud| 200    | nvapi-*** key working     |

### Key Findings
1. **Hermes desktop CLI already has**: kanban (SQLite task board), project, approvals, cron, checkpoints, skills, plugins, doctor/verify, state.db (15MB)
2. **The HERMES/CORE/ layer is the custom kernel** — stdlib Python, no pyproject/Makefile
3. **`open_target()` in server.py has a bug** — opens folders in Explorer for ALL non-http targets (never launches .exe). Needs fixing.
4. **4 worker agents needed immediately** — the user asked for "10 workers" but the prompt clarification was "specific skill 10 workers?" — the real ask is: specific skilled workers for the command center
5. **HARD PROBLEM**: Odysseus returns 401 (token `edc1f130` exists but isn't passed — noted in ARHITEKTURA.md FAZA 1)
6. **NeMo**: only `nemo_toolkit[asr]` works (pyopenjtalk needs cmake); TTS via edge-tts bs-BA-GoranNeural
7. **NeMo 3.0**: `transcribe()` returns list of `Hypothesis` objects → use `.text` not `.strip()`

### Existing Skills Inventory (relevant)
- `local-ai-jarvis-voice` — NeMo ASR + edge-tts voice
- `local-ai-war-rig` — boot/monitor/repair local AI stack
- `hermes-jarvis-dashboard` — blue dashboard design
- `local-web-server` — ThreadingHTTPServer trap guidance
- `cloudflare-pages-shop-deploy` — wrangler deploy
- `test-driven-development` — TDD workflow
- `systematic-debugging` — 4-phase root-cause debugging
- `local-ai-stack-ops` — repair local AI stack

## 48-Hour Schedule

### Hours 0–6: Control Plane Foundation (Day 1)
**Goal**: Build the SQLite-backed state engine + event bus + agent registry as a new CORE module.

- [ ] Create `HERMES/CORE/command_center/db.py` — SQLite repo layer (goals, tasks, agents, events, runs, costs)
- [ ] Create `HERMES/CORE/command_center/event_bus.py` — in-process event bus + WebSocket bridge
- [ ] Create `HERMES/CORE/command_center/agents.py` — AgentRegistry (10 specialized agent profiles)
- [ ] Create `HERMES/CORE/command_center/goals.py` — GoalEngine (create/pause/resume/cancel/deccompose)
- [ ] Tests: `test_db.py`, `test_event_bus.py`, `test_agents.py`, `test_goals.py`
- [ ] Verify: pytest pass + DB schema created

### Hours 6–12: Task Engine + Kanban (Day 1–2)
**Goal**: Persistent task system with full kanban lifecycle + dependencies + handoffs.

- [ ] Create `HERMES/CORE/command_center/tasks.py` — TaskEngine (all 9 states, dependencies, retries, handoffs)
- [ ] Integrate task events into event_bus
- [ ] Create `HERMES/CORE/command_center/checkpoints.py` — checkpoint save/restore
- [ ] Create `HERMES/CORE/command_center/approvals.py` — approval engine with expiry
- [ ] Tests: `test_tasks.py`, `test_checkpoints.py`, `test_approvals.py`
- [ ] Verify: full cycle test (create → assign → start → complete → verify)

### Hours 12–18: Agent Runtime (Day 2)
**Goal**: Worker management with process lifecycle + health checks + crash recovery.

- [ ] Create `HERMES/CORE/command_center/runtime.py` — AgentRuntime (spawn, monitor, restart, checkpoint restore)
- [ ] Create `HERMES/CORE/command_center/providers.py` — ProviderManager (NIM/xAI/Mistral/Ollama with fallback)
- [ ] Create 10 specialized agent profiles
- [ ] Tests: `test_runtime.py`, `test_providers.py`
- [ ] Verify: spawn agent, execute task, crash + recover from checkpoint

### Hours 18–24: Safety + Observability (Day 2–3)
**Goal**: Policy engine + live observability dashboard.

- [ ] Create `HERMES/CORE/command_center/policy.py` — PolicyEngine (deny by default, risk classification)
- [ ] Create `HERMES/CORE/command_center/observability.py` — metrics, token accounting, cost tracking
- [ ] Create `HERMES/CORE/command_center/memory.py` — layered memory system
- [ ] Tests: `test_policy.py`, `test_observability.py`, `test_memory.py`
- [ ] Verify: policy blocks unsafe command, costs tracked, memory round-trips

### Hours 24–30: Integration + Bug Fix (Day 3)
**Goal**: Fix the `open_target()` bug + integrate command center into JARVIS dashboard.

- [ ] Patch `jarvis/server.py` `open_target()` — handle .exe with subprocess.Popen
- [ ] Add `/api/command-center/*` routes to server.py
- [ ] Wire event bus WebSocket to dashboard
- [ ] Verify: JARVIS dashboard shows live task/agent status

### Hours 30–36: Memory + Skills (Day 3–4)
**Goal**: Full layered memory + skill manager.

- [ ] Create `HERMES/CORE/command_center/skills.py` — SkillManager (versioned, tested, rollbackable)
- [ ] Integrate platform skills directory
- [ ] Tests: `test_skills.py`
- [ ] Verify: skill load/test/deploy cycle

### Hours 36–42: Remote Infrastructure (Day 4)
**Goal**: SSH node registry + web terminal.

- [ ] Create `HERMES/CORE/command_center/nodes.py` — NodeRegistry + SSH bridge
- [ ] Create `HERMES/CORE/command_center/terminal.py` — web terminal with audit
- [ ] Tests: `test_nodes.py`, `test_terminal.py`
- [ ] Verify: node registration, terminal session logging

### Hours 42–48: Hardening + Documentation (Day 4)
**Goal**: Full system test + documentation.

- [ ] End-to-end test: Goal → Task → Agent → Tool → Approval → Verify → Memory → Audit
- [ ] Run `hermes doctor` equivalent diagnostics
- [ ] Write ARCHITECTURE.md, SECURITY.md, OPERATIONS.md, API.md
- [ ] Verify: all 28 Definition of Done criteria met

## 10 Specialized Agent Profiles

| # | Agent           | Role     | Provider | Model                                    | Skills                          |
|---|-----------------|----------|----------|------------------------------------------|---------------------------------|
| 1 | orchestrator    | reason   | NIM      | nvidia/llama-3.3-nemotron-super-49b-v1.5 | ci_cd, product_strategy         |
| 2 | researcher      | reason   | NIM      | nvidia/llama-3.3-nemotron-super-49b-v1.5 | market_analysis, competitor_intel|
| 3 | coder           | code     | Mistral  | mistral-large-latest                     | code_generation, review, debug  |
| 4 | reviewer        | code     | NIM      | nvidia/llama-3.3-nemotron-super-49b-v1.5 | security_audit, code_review     |
| 5 | security        | reason   | NIM      | nvidia/llama-3.3-nemotron-super-49b-v1.5 | vulnerability_scan, compliance  |
| 6 | devops          | fast     | NIM      | nvidia/nemotron-3-nano-30b-a3b            | ci_cd, deployment, monitoring   |
| 7 | hardware        | fast     | Ollama   | qwen2.5-coder:3b                         | disk_mgmt, system_repair        |
| 8 | debugger        | code     | Mistral  | mistral-large-latest                     | systematic_debugging, root_cause|
| 9 | memory          | reason   | NIM      | nvidia/llama-3.3-nemotron-super-49b-v1.5 | memory_management, provenance   |
| 10| skill_engineer  | reason   | NIM      | nvidia/llama-3.3-nemotron-super-49b-v1.5 | skill_authoring, testing        |

### Immediate Next Step
Start with `db.py` — the SQLite repository layer. All other components depend on it.
