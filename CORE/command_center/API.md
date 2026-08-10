# HERMES Command Center — API Reference

## Server
JARVIS Command Center runs on `http://127.0.0.1:8765` (uv Python 3.11.15).

All Command Center endpoints are prefixed with `/api/cc/`.

## Endpoints

### GET /api/cc/status
Dashboard snapshot — single endpoint returning everything the live
operations view needs.

**Response:**
```json
{
  "ok": true,
  "snapshot": {
    "timestamp": "2026-08-10T04:08:51Z",
    "runtime": {
      "uptime_s": 9.0, "requests": 0, "errors": 0, "retries": 0
    },
    "database": {
      "goals": 2, "tasks": 3, "agents": 10, "events": 6,
      "audit_log": 5, ... (all 18 tables)
    },
    "token_usage": {
      "input_tokens": 0, "output_tokens": 0,
      "total_cost": 0.0, "requests": 0
    },
    "providers": [
      {"provider": "nvidia", "model": "nemotron-49b",
       "requests": 2, "in_tokens": 3000, "total_cost": 0.0}
    ],
    "active_tasks": [
      {"task_id": "task_xxx", "status": "running",
       "assigned_agent": "coder", "goal_id": "goal_xxx", "priority": "high"}
    ],
    "active_agents": [
      {"agent_id": "coder", "role": "coder", "status": "active",
       "provider": "mistral", "model": "mistral-large-latest"}
    ],
    "pending_approvals": [
      {"approval_id": "appr_xxx", "action": "shop_deploy",
       "risk_level": "high", "target": "perla-beats", "task_id": "task_xxx",
       "expires_at": "2026-08-11T04:08:51Z"}
    ],
    "health": {
      "timestamp": "...",
      "python_version": "3.11.15",
      "database": "healthy (18 tables)",
      "providers": {"ollama": "healthy", "jarvis": "healthy", "odysseus": "healthy"},
      "overall": "healthy"
    }
  }
}
```

### GET /api/cc/agents
List all 10 registered agent profiles.

**Response:** `200 {ok: true, agents: [...]}` — each agent has `agent_id`,
`role`, `system_prompt`, `skills`, `tools`, `permissions`, `provider`,
`model`.

### GET /api/cc/goals
List all goals with full metadata.

**Response:** `200 {ok: true, goals: [...]}` — each goal has `goal_id`,
`title`, `description`, `success_criteria`, `priority`, `status`,
`progress`, `confidence`, `tasks`, `dependencies`, `created_at`.

### GET /api/cc/tasks?status=<state>
List tasks. Optional `?status=` filter (backlog, running, review, etc.)

**Response:** `200 {ok: true, tasks: [...]}` — each task has `task_id`,
`goal_id`, `assigned_agent`, `status`, `attempts`, `max_attempts`,
`dependencies`, `created_at`, `updated_at`.

### GET /api/cc/approvals
List pending approvals.

**Response:** `200 {ok: true, approvals: [...]}` — each approval has
`approval_id`, `task_id`, `agent_id`, `action`, `target`, `risk_level`,
`expires_at`, `status`.

### GET /api/cc/health
System health check.

**Response:** `200 {ok: true, health: {overall, python_version, database, providers}}`

### POST /api/cc/goal/create
Create a new goal.

**Body:**
```json
{
  "title": "Deploy perla-beats",
  "description": "Improve landing page",
  "success_criteria": "Site returns 200",
  "priority": "high",
  "deadline": "2026-08-15",
  "required_skills": ["web-dev", "cloudflare"],
  "assigned_agents": ["coder", "devops"]
}
```

**Response:** `200 {ok: true, goal_id: "goal_xxx"}`

### POST /api/cc/goal/decompose
Decompose a goal into tasks.

**Body:**
```json
{
  "goal_id": "goal_xxx",
  "tasks": [
    {"description": "Write HTML", "required_skill": "web-dev"},
    {"description": "Deploy", "required_skill": "devops"}
  ]
}
```

**Response:** `200 {ok: true, task_ids: ["task_xxx", "task_yyy"]}`

### POST /api/cc/task/transition
Transition a task through the kanban state machine.

Valid transitions: backlog→planned→ready→running→review→approval→approved→completed

**Body:**
```json
{
  "task_id": "task_xxx",
  "status": "running",
  "actor": "system",
  "reason": "starting work"
}
```

**Response:** `200 {ok: true}`

### POST /api/cc/approval/approve
Approve a pending approval.

**Body:**
```json
{
  "approval_id": "appr_xxx",
  "approver": "user"
}
```

**Response:** `200 {ok: true}` (or `false` if expired/not found)

## Command Center Module APIs (Python)

For programmatic use from within `HERMES/CORE/` or `HERMES/jarvis/`:

```python
import sys
sys.path.insert(0, "HERMES/CORE/command_center")

from db import HermesDB
from event_bus import EventBus
from agents import AgentRegistry
from goals import GoalEngine
from tasks import TaskEngine
from checkpoints import CheckpointManager
from approvals import ApprovalEngine
from policy import PolicyEngine, validate_command, get_permissions_for_role
from observability import Observability
from memory import MemoryEngine
from skills import SkillManager
from nodes import NodeManager, WebTerminal

db = HermesDB("path/to/hermes_cc.db")
db.init()
bus = EventBus(db)

# All engines
gr = AgentRegistry(db); gr.register_all()
ge = GoalEngine(db, bus)
te = TaskEngine(db, bus)
cm = CheckpointManager(db, bus)
ae = ApprovalEngine(db, bus)
pe = PolicyEngine(db, bus, agent_permissions={})
obs = Observability(db, bus)
me = MemoryEngine(db, bus)
sm = SkillManager(db, bus)
nm = NodeManager(db, bus)
```

## Events (WebSocket-ready)

All state changes emit events to the EventBus, persisted in the `events` table.
Key event types:
- `goal.created`, `goal.updated`, `goal.completed`
- `task.created`, `task.started`, `task.completed`, `task.failed`, `task.retrying`
- `agent.started`, `agent.stopped`, `agent.crashed`
- `approval.requested`, `approval.approved`, `approval.rejected`, `approval.expired`
- `memory.created`, `memory.updated`
- `skill.created`, `skill.tested`, `skill.failed`
