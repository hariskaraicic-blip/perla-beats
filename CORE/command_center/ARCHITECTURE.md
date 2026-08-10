# HERMES Command Center — Architecture

> **Status**: Phase 1-6 complete. 113/113 tests passing. Live on JARVIS :8765.

## Overview

The Hermes Command Center is a persistent, multi-agent engineering system
that transforms difficult problems into verified working reality. It lives
as a Python module package inside `HERMES/CORE/command_center/` and is
integrated into the JARVIS dashboard server (`HERMES/jarvis/server.py` on
port 8765).

## Architecture Map

```
JARVIS Server (:8765, uv Python 3.11.15)
│
├── Existing endpoints (preserved)
│   ├── /api/health, /api/scan, /api/apps, /api/open, /api/run
│   ├── /api/project/state, /api/project/optimize, /api/project/execute
│   └── /api/voice (NeMo ASR + edge-tts TTS)
│
├── Command Center Integration (NEW — /api/cc/*)
│   ├── GET  /api/cc/status        — dashboard snapshot
│   ├── GET  /api/cc/agents        — 10 agent profiles
│   ├── GET  /api/cc/goals          — all goals
│   ├── GET  /api/cc/tasks          — all tasks (filter?status=)
│   ├── GET  /api/cc/approvals      — pending approvals
│   ├── GET  /api/cc/health        — system health check
│   ├── POST /api/cc/goal/create    — create goal
│   ├── POST /api/cc/goal/decompose — decompose goal → tasks
│   ├── POST /api/cc/task/transition — kanban state transition
│   └── POST /api/cc/approval/approve — approve/reject
│
└── Command Center Core (Python modules)
    ├── db.py                 — SQLite repository (18 tables)
    ├── event_bus.py          — in-process event bus + persistence
    ├── agents.py             — 10 specialized agent profiles
    ├── goals.py              — GoalEngine (lifecycle + progress)
    ├── tasks.py              — TaskEngine (11-state kanban + handoffs)
    ├── checkpoints.py        — crash recovery + restore
    ├── approvals.py          — approval engine (expiry + audit)
    ├── runtime.py            — AgentRuntime (spawn/monitor/crash recovery)
    ├── providers.py          — ProviderManager (NIM → xAI → Mistral → Ollama)
    ├── policy.py             — PolicyEngine (deny-by-default, secret scanning)
    ├── observability.py      — metrics, token/cost tracking, health
    ├── memory.py             — layered memory (global/project/agent/task/skill)
    ├── skills.py             — SkillManager (versioned, tested, rollbackable)
    └── nodes.py              — NodeManager + WebTerminal (SSH)
```

## Data Flow

```
Human
  ↓  (dashboard: /api/cc/* or direct API)
JARVIS Server (:8765)
  ↓
Command Center Modules
  ├── GoalEngine → goals table
  │   → decompose → TaskEngine → tasks table
  │   → assign → AgentRegistry → agents table
  │   → checkpoint → CheckpointManager → checkpoints table
  ├── PolicyEngine → audit_log table
  ├── EventBus → events table + in-memory subscribers
  ├── ApprovalEngine → approvals table (if risk > low)
  └── Observability → costs/runs tables + live metrics
```

## Component Design

### SQLite Repository (db.py)
- 18 tables: goals, tasks, agents, runs, events, approvals, artifacts,
  memories, skills, providers, models, nodes, commands, checkpoints,
  costs, audit_log, schedules, plugins
- Thread-safe: per-thread connections for file DBs, single shared
  connection for `:memory:` test instances
- Clean repository pattern — migration to PostgreSQL possible
- Schema migration support via `ALTER TABLE` in `init()`

### Event Bus (event_bus.py)
- In-process pub/sub with SQLite persistence
- All state changes emit events: `goal.created`, `task.started`,
  `approval.requested`, etc.
- Events survive process restarts (persisted in events table)

### Agent Profiles (agents.py)
10 specialized agents, each with distinct role, system prompt, skills,
tools, and permissions:
- orchestrator, researcher, coder, reviewer, security,
  devops, hardware, debugger, memory, skill_engineer

### Provider Chain (providers.py)
- Primary: NVIDIA NIM (free, 40 RPM)
- Fallback: xAI (grok) → Mistral → Ollama (local)
- Selection considers: availability, latency, capability, cost
- Provider failure triggers automatic fallback

### Policy Engine (policy.py)
- **Rule 1**: Least privilege — agents get minimum permissions
- **Rule 2**: Deny by default — unknown actions blocked
- **Rule 3**: Never expose secrets — API keys/secret patterns detected and blocked
- **Rule 4**: Command validation pipeline
- **Rule 5**: Audit everything
- **Rule 6**: Never silently bypass failures

## Integration Points

### Existing HERMES Stack
- **JARVIS** (:8765) — Dashboard + CC API gateway
- **Odysseus** (:7000) — Companion agent (unchanged)
- **Kimi WebBridge** (:10086) — Browser automation (unchanged)
- **Ollama** (:11434) — Local inference (4 models)
- **NVIDIA NIM** (cloud) — Free inference at `integrate.api.nvidia.com/v1`

### Existing Skills (39 categories)
All existing skills in `profiles/moj/skills/` remain available. The
SkillManager (`skills.py`) provides programmatic lifecycle management
for new skills created through the Command Center.

## Database

- **File**: `HERMES/CORE/command_center/hermes_cc.db`
- **Size**: 4KB (empty but initialized)
- **Migration**: `init()` includes `ALTER TABLE` migration for new columns
- **Backup**: Copy the .db file; WAL mode for concurrent access

## Running

```bash
# Start JARVIS with CC (from HERMES/jarvis/)
cd HERMES/jarvis && uv python server.py

# Or restart specifically:
taskkill /PID <pid on 8765> /F
cd HERMES/jarvis && uv python server.py

# Run tests
cd HERMES/CORE/command_center
python test_db.py        # 26 tests
python test_phase1.py    # 17 tests
python test_phase2.py    # 19 tests
python test_phase3.py    # 18 tests
python test_phase4.py    # 23 tests
python test_phase6.py    # 10 tests
```
