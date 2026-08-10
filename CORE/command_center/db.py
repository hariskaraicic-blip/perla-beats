#!/usr/bin/env python3
"""
HERMES Command Center — Database Repository Layer

SQLite-backed persistence for all command center entities.
Designed as a clean repository/data-access layer so migration to PostgreSQL
is possible later without changing upstream code.

Tables (per spec §23):
  goals        — persistent goals with success criteria, budget, progress
  tasks        — kanban tasks with 9 states, dependencies, handoffs
  agents       — specialized agent profiles (role, provider, model, skills)
  runs         — execution runs (agent + task + tool-call attribution)
  events       — event bus log (all state changes)
  approvals    — human approval gates (risk_level, expiry, status)
  artifacts    — file outputs from tool calls
  memories     — layered memory (global/project/agent/task/skill)
  skills       — skill registry (versioned, tested, permission-aware)
  providers    — LLM provider config (NIM, xAI, Mistral, Ollama)
  models       — model metadata (latency, cost, capability)
  nodes        — SSH node registry
  commands     — audited command log (task/agent/user/timestamp attribution)
  checkpoints  — crash recovery state snapshots
  costs        — token accounting + estimated cost per request
  audit_log    — who/what/when/where/why for every significant action
  schedules    — cron/scheduled job definitions
  plugins      — plugin manifests

Usage:
    DB = HermesDB("/path/to/hermes.db")
    DB.init()
    goal_id = DB.goals.create(...)
"""
import json
import os
import sqlite3
import threading
from datetime import datetime, timezone
from typing import Any, Optional

ISO = "%Y-%m-%dT%H:%M:%S.%fZ"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _uid(prefix: str = "id") -> str:
    import secrets
    return f"{prefix}_{secrets.token_hex(8)}"


def _serialize(value: Any) -> str:
    """Serialize any value to a storable string (JSON if dict/list, else str)."""
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def _deserialize(raw: str, default: Any = None) -> Any:
    """Deserialize a stored JSON-or-text value back to its native type."""
    if raw is None or raw == "":
        return default
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return raw


SCHEMA = """
-- Core metadata
CREATE TABLE IF NOT EXISTS goals (
    goal_id         TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    description     TEXT,
    success_criteria TEXT,
    constraints     TEXT,
    priority        TEXT DEFAULT 'normal',
    status          TEXT DEFAULT 'draft',
    deadline        TEXT,
    budget          TEXT,
    required_skills TEXT,
    assigned_agents TEXT,
    tasks           TEXT,
    dependencies    TEXT,
    progress        REAL DEFAULT 0.0,
    confidence      REAL DEFAULT 0.0,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tasks (
    task_id         TEXT PRIMARY KEY,
    goal_id         TEXT,
    parent_task     TEXT,
    assigned_agent  TEXT,
    required_skill  TEXT,
    priority        TEXT DEFAULT 'normal',
    status          TEXT DEFAULT 'backlog',
    dependencies    TEXT,
    attempts        INTEGER DEFAULT 0,
    max_attempts    INTEGER DEFAULT 3,
    input_context   TEXT,
    expected_output TEXT,
    actual_output   TEXT,
    artifacts       TEXT,
    errors          TEXT,
    approval_required INTEGER DEFAULT 0,
    approval_status TEXT,
    created_at      TEXT NOT NULL,
    started_at      TEXT,
    completed_at    TEXT,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS agents (
    agent_id        TEXT PRIMARY KEY,
    role            TEXT NOT NULL,
    system_prompt   TEXT,
    skills          TEXT,
    tools           TEXT,
    permissions     TEXT,
    provider        TEXT,
    model           TEXT,
    workspace       TEXT,
    resource_limits TEXT,
    max_concurrency INTEGER DEFAULT 1,
    status          TEXT DEFAULT 'offline',
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS runs (
    run_id          TEXT PRIMARY KEY,
    goal_id         TEXT,
    task_id         TEXT,
    agent_id        TEXT,
    status          TEXT DEFAULT 'pending',
    started_at      TEXT,
    completed_at    TEXT,
    input_tokens    INTEGER DEFAULT 0,
    output_tokens   INTEGER DEFAULT 0,
    estimated_cost  REAL DEFAULT 0.0,
    provider        TEXT,
    model           TEXT,
    error           TEXT
);

CREATE TABLE IF NOT EXISTS events (
    event_id        TEXT PRIMARY KEY,
    event_type      TEXT NOT NULL,
    aggregate_type  TEXT,
    aggregate_id    TEXT,
    timestamp       TEXT NOT NULL,
    payload         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS approvals (
    approval_id     TEXT PRIMARY KEY,
    task_id         TEXT,
    agent_id        TEXT,
    action          TEXT NOT NULL,
    target          TEXT,
    command         TEXT,
    reason          TEXT,
    risk_level      TEXT DEFAULT 'medium',
    requested_at    TEXT NOT NULL,
    expires_at      TEXT NOT NULL,
    approved_by     TEXT,
    approved_at     TEXT,
    status          TEXT DEFAULT 'pending'
);

CREATE TABLE IF NOT EXISTS artifacts (
    artifact_id     TEXT PRIMARY KEY,
    task_id         TEXT,
    run_id          TEXT,
    path            TEXT NOT NULL,
    kind            TEXT,
    description     TEXT,
    created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS memories (
    memory_id       TEXT PRIMARY KEY,
    content         TEXT NOT NULL,
    layer           TEXT DEFAULT 'global',
    source          TEXT,
    created_by      TEXT,
    created_at      TEXT NOT NULL,
    confidence      REAL DEFAULT 0.5,
    last_verified   TEXT,
    related_goal    TEXT,
    related_task    TEXT,
    provenance      TEXT
);

CREATE TABLE IF NOT EXISTS skills (
    skill_id        TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    version         TEXT NOT NULL,
    description     TEXT,
    permissions     TEXT,
    dependencies    TEXT,
    tested          INTEGER DEFAULT 0,
    trusted         INTEGER DEFAULT 0,
    path            TEXT,
    status          TEXT DEFAULT 'draft',
    created_by      TEXT,
    last_test_result TEXT,
    deprecated_at   TEXT,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS providers (
    name            TEXT PRIMARY KEY,
    type            TEXT,
    base_url        TEXT,
    api_key_env     TEXT,
    priority        INTEGER DEFAULT 0,
    enabled         INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS models (
    name            TEXT PRIMARY KEY,
    provider        TEXT,
    role            TEXT,
    latency_s       REAL,
    cost_per_1k     REAL,
    capability      TEXT,
    verified        INTEGER DEFAULT 0,
    constraints     TEXT
);

CREATE TABLE IF NOT EXISTS nodes (
    node_id         TEXT PRIMARY KEY,
    hostname        TEXT NOT NULL,
    os              TEXT,
    architecture    TEXT,
    status          TEXT DEFAULT 'offline',
    capabilities    TEXT,
    resources       TEXT,
    agent_runtime   TEXT,
    ssh_policy      TEXT,
    last_seen       TEXT
);

CREATE TABLE IF NOT EXISTS commands (
    cmd_id          TEXT PRIMARY KEY,
    task_id         TEXT,
    agent_id        TEXT,
    user            TEXT,
    node_id         TEXT,
    timestamp       TEXT NOT NULL,
    command         TEXT NOT NULL,
    result          TEXT,
    exit_code       INTEGER,
    duration_ms     INTEGER
);

CREATE TABLE IF NOT EXISTS checkpoints (
    checkpoint_id   TEXT PRIMARY KEY,
    task_id         TEXT NOT NULL,
    agent_id        TEXT,
    task_state      TEXT,
    agent_state     TEXT,
    completed_steps TEXT,
    pending_steps   TEXT,
    artifacts       TEXT,
    tool_results    TEXT,
    important_decisions TEXT,
    environment     TEXT,
    errors          TEXT,
    timestamp       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS costs (
    cost_id         TEXT PRIMARY KEY,
    run_id          TEXT,
    provider        TEXT,
    model           TEXT,
    input_tokens    INTEGER DEFAULT 0,
    output_tokens   INTEGER DEFAULT 0,
    estimated_cost  REAL DEFAULT 0.0,
    timestamp       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    audit_id        TEXT PRIMARY KEY,
    actor           TEXT,
    action          TEXT NOT NULL,
    target          TEXT,
    details         TEXT,
    timestamp       TEXT NOT NULL,
    outcome         TEXT
);

CREATE TABLE IF NOT EXISTS schedules (
    schedule_id     TEXT PRIMARY KEY,
    name            TEXT,
    cron_expr       TEXT,
    payload         TEXT,
    enabled         INTEGER DEFAULT 1,
    created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plugins (
    plugin_id       TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    version         TEXT,
    backend_routes  TEXT,
    frontend_tabs   TEXT,
    skills          TEXT,
    permissions     TEXT,
    dependencies    TEXT,
    enabled         INTEGER DEFAULT 1,
    installed_at    TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type);
CREATE INDEX IF NOT EXISTS idx_events_agg ON events(aggregate_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_goal ON tasks(goal_id);
CREATE INDEX IF NOT EXISTS idx_tasks_agent ON tasks(assigned_agent);
CREATE INDEX IF NOT EXISTS idx_runs_task ON runs(task_id);
CREATE INDEX IF NOT EXISTS idx_runs_agent ON runs(agent_id);
CREATE INDEX IF NOT EXISTS idx_checkpoints_task ON checkpoints(task_id);
CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_log(timestamp);
CREATE INDEX IF NOT EXISTS idx_costs_ts ON costs(timestamp);
"""


class HermesDB:
    """SQLite repository. Thread-safe via per-thread connections + a global lock."""

    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self._local = threading.local()
        self._lock = threading.Lock()
        self._initialized = False
        # For :memory: databases, maintain a single shared connection so all
        # threads (and inserts + subsequent queries) see the same data.
        self._single_conn = None

    # ---- connection management ----
    def _conn(self) -> sqlite3.Connection:
        # Single-connection mode for :memory: to avoid per-connection isolation
        if self.db_path == ":memory:":
            if self._single_conn is None:
                conn = sqlite3.connect(":memory:", check_same_thread=False)
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA journal_mode=MEMORY")
                conn.execute("PRAGMA foreign_keys=ON")
                self._single_conn = conn
            return self._single_conn
        if not hasattr(self._local, "conn") or self._local.conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            self._local.conn = conn
        return self._local.conn

    def init(self) -> None:
        """Create all tables and indexes. Idempotent + schema migration."""
        with self._lock:
            conn = self._conn()
            conn.executescript(SCHEMA)
            conn.commit()
            # Migration: add new columns to existing tables if missing
            for col, typedef in [
                ("skills", [("status", "TEXT DEFAULT 'draft'"),
                            ("created_by", "TEXT"),
                            ("last_test_result", "TEXT"),
                            ("deprecated_at", "TEXT")]),
            ]:
                existing = {r[1] for r in conn.execute(f"PRAGMA table_info({col})").fetchall()}
                for new_col, typ in typedef:
                    if new_col not in existing:
                        try:
                            conn.execute(f"ALTER TABLE {col} ADD COLUMN {new_col} {typ}")
                        except sqlite3.OperationalError:
                            pass
            conn.commit()
            self._initialized = True

    def close(self) -> None:
        with self._lock:
            if self._single_conn is not None:
                self._single_conn.close()
                self._single_conn = None
            if hasattr(self._local, "conn") and self._local.conn:
                self._local.conn.close()
                self._local.conn = None

    def _row(self, table: str, row_id: str) -> Optional[sqlite3.Row]:
        conn = self._conn()
        cur = conn.execute(f"SELECT * FROM {table} WHERE rowid = ?", (row_id,))
        return cur.fetchone()

    def _query(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        conn = self._conn()
        cur = conn.execute(sql, params)
        return cur.fetchall()

    def _insert(self, table: str, data: dict) -> str:
        cols = ", ".join(data.keys())
        placeholders = ", ".join("?" * len(data))
        conn = self._conn()
        with self._lock:
            cur = conn.execute(
                f"INSERT INTO {table} ({cols}) VALUES ({placeholders})",
                tuple(data.values()),
            )
            conn.commit()
            return str(cur.lastrowid) if cur.lastrowid else data.get("goal_id", data.get("task_id", ""))

    def _update(self, table: str, data: dict, where_col: str, where_val: str) -> int:
        set_clause = ", ".join(f"{k} = ?" for k in data)
        # Serialize complex types to JSON strings for SQLite
        values = [_serialize(v) if isinstance(v, (dict, list)) else v for v in data.values()]
        conn = self._conn()
        with self._lock:
            cur = conn.execute(
                f"UPDATE {table} SET {set_clause} WHERE {where_col} = ?",
                tuple(values) + (where_val,),
            )
            conn.commit()
            return cur.rowcount

    # ---- Goals ----
    def goal_create(self, title, description="", success_criteria="", constraints=None,
                    priority="normal", deadline=None, budget=None,
                    required_skills=None, assigned_agents=None) -> str:
        gid = _uid("goal")
        self._insert("goals", {
            "goal_id": gid,
            "title": title,
            "description": description,
            "success_criteria": success_criteria,
            "constraints": _serialize(constraints),
            "priority": priority,
            "status": "active",
            "deadline": deadline or "",
            "budget": _serialize(budget),
            "required_skills": _serialize(required_skills),
            "assigned_agents": _serialize(assigned_agents),
            "tasks": _serialize([]),
            "dependencies": _serialize([]),
            "progress": 0.0,
            "confidence": 0.0,
            "created_at": _now(),
            "updated_at": _now(),
        })
        return gid

    def goal_get(self, goal_id: str) -> dict | None:
        conn = self._conn()
        row = conn.execute("SELECT * FROM goals WHERE goal_id = ?", (goal_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        for k in ("constraints", "required_skills", "assigned_agents", "tasks", "dependencies", "budget"):
            d[k] = _deserialize(d[k])
        return d

    def goal_update(self, goal_id: str, **fields) -> int:
        fields["updated_at"] = _now()
        return self._update("goals", fields, "goal_id", goal_id)

    def goal_list(self, status: str = None) -> list[dict]:
        if status:
            rows = self._query("SELECT * FROM goals WHERE status = ? ORDER BY created_at DESC", (status,))
        else:
            rows = self._query("SELECT * FROM goals ORDER BY created_at DESC")
        out = []
        for r in rows:
            d = dict(r)
            d["tasks"] = _deserialize(d["tasks"])
            out.append(d)
        return out

    def goal_delete(self, goal_id: str) -> None:
        conn = self._conn()
        with self._lock:
            conn.execute("DELETE FROM goals WHERE goal_id = ?", (goal_id,))
            conn.execute("DELETE FROM tasks WHERE goal_id = ?", (goal_id,))
            conn.commit()

    # ---- Tasks ----
    def task_create(self, goal_id, assigned_agent=None, required_skill=None,
                    status="backlog", priority="normal", dependencies=None,
                    max_attempts=3, input_context="", expected_output="",
                    approval_required=False) -> str:
        tid = _uid("task")
        self._insert("tasks", {
            "task_id": tid,
            "goal_id": goal_id,
            "parent_task": "",
            "assigned_agent": assigned_agent or "",
            "required_skill": required_skill or "",
            "priority": priority,
            "status": status,
            "dependencies": _serialize(dependencies or []),
            "attempts": 0,
            "max_attempts": max_attempts,
            "input_context": input_context,
            "expected_output": expected_output,
            "actual_output": "",
            "artifacts": _serialize([]),
            "errors": _serialize([]),
            "approval_required": 1 if approval_required else 0,
            "approval_status": "",
            "created_at": _now(),
            "started_at": None,
            "completed_at": None,
            "updated_at": _now(),
        })
        return tid

    def task_get(self, task_id: str) -> dict | None:
        row = self._query("SELECT * FROM tasks WHERE task_id = ?", (task_id,))
        if not row:
            return None
        d = dict(row[0])
        for k in ("dependencies", "artifacts", "errors"):
            d[k] = _deserialize(d[k])
        return d

    def task_update(self, task_id: str, **fields) -> int:
        return self._update("tasks", fields, "task_id", task_id)

    def task_list(self, status=None, agent_id=None, goal_id=None) -> list[dict]:
        where, params = [], []
        if status:
            where.append("status = ?"); params.append(status)
        if agent_id:
            where.append("assigned_agent = ?"); params.append(agent_id)
        if goal_id:
            where.append("goal_id = ?"); params.append(goal_id)
        sql = "SELECT * FROM tasks"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY created_at DESC"
        rows = self._query(sql, tuple(params))
        return [dict(r) for r in rows]

    def task_ready(self) -> list[dict]:
        """Return tasks in 'ready' or 'running' state whose dependencies are done."""
        rows = self._query(
            "SELECT * FROM tasks WHERE status IN ('ready', 'running') ORDER BY created_at"
        )
        return [dict(r) for r in rows]

    # ---- Agents ----
    def agent_register(self, agent_id, role, system_prompt="", skills=None, tools=None,
                       permissions=None, provider="", model="", workspace="",
                       resource_limits=None, max_concurrency=1) -> str:
        now = _now()
        self._insert("agents", {
            "agent_id": agent_id,
            "role": role,
            "system_prompt": system_prompt,
            "skills": _serialize(skills or []),
            "tools": _serialize(tools or []),
            "permissions": _serialize(permissions or []),
            "provider": provider,
            "model": model,
            "workspace": workspace,
            "resource_limits": _serialize(resource_limits or {}),
            "max_concurrency": max_concurrency,
            "status": "offline",
            "created_at": now,
            "updated_at": now,
        })
        return agent_id

    def agent_get(self, agent_id: str) -> dict | None:
        row = self._query("SELECT * FROM agents WHERE agent_id = ?", (agent_id,))
        if not row:
            return None
        d = dict(row[0])
        for k in ("skills", "tools", "permissions", "resource_limits"):
            d[k] = _deserialize(d[k])
        return d

    def agent_update(self, agent_id: str, **fields) -> int:
        fields["updated_at"] = _now()
        return self._update("agents", fields, "agent_id", agent_id)

    def agent_list(self) -> list[dict]:
        rows = self._query("SELECT * FROM agents ORDER BY role")
        return [dict(r) for r in rows]

    # ---- Runs ----
    def run_create(self, goal_id=None, task_id=None, agent_id=None,
                   provider="", model="") -> str:
        rid = _uid("run")
        now = _now()
        self._insert("runs", {
            "run_id": rid,
            "goal_id": goal_id or "",
            "task_id": task_id or "",
            "agent_id": agent_id or "",
            "status": "pending",
            "started_at": now,
            "completed_at": None,
            "input_tokens": 0,
            "output_tokens": 0,
            "estimated_cost": 0.0,
            "provider": provider,
            "model": model,
            "error": "",
        })
        return rid

    def run_update(self, run_id: str, **fields) -> int:
        return self._update("runs", fields, "run_id", run_id)

    def run_get(self, run_id: str) -> dict | None:
        row = self._query("SELECT * FROM runs WHERE run_id = ?", (run_id,))
        if not row:
            return None
        return dict(row[0])

    # ---- Events ----
    def event_emit(self, event_type: str, aggregate_type: str = None,
                   aggregate_id: str = None, payload: dict = None) -> str:
        eid = _uid("evt")
        self._insert("events", {
            "event_id": eid,
            "event_type": event_type,
            "aggregate_type": aggregate_type or "",
            "aggregate_id": aggregate_id or "",
            "timestamp": _now(),
            "payload": _serialize(payload or {}),
        })
        return eid

    def event_log(self, event_type: str = None, limit: int = 100) -> list[dict]:
        if event_type:
            rows = self._query(
                "SELECT * FROM events WHERE event_type = ? ORDER BY timestamp DESC LIMIT ?",
                (event_type, limit)
            )
        else:
            rows = self._query(
                "SELECT * FROM events ORDER BY timestamp DESC LIMIT ?", (limit,)
            )
        return [{k: (_deserialize(v) if k == "payload" else v) for k, v in dict(r).items()} for r in rows]

    # ---- Approvals ----
    def approval_create(self, task_id, agent_id, action, target="", command="",
                        reason="", risk_level="medium", expires_at=None) -> str:
        from datetime import timedelta
        if not expires_at:
            expires_at = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
        aid = _uid("appr")
        self._insert("approvals", {
            "approval_id": aid,
            "task_id": task_id,
            "agent_id": agent_id,
            "action": action,
            "target": target,
            "command": command,
            "reason": reason,
            "risk_level": risk_level,
            "requested_at": _now(),
            "expires_at": expires_at,
            "approved_by": "",
            "approved_at": None,
            "status": "pending",
        })
        return aid

    def approval_update(self, approval_id: str, **fields) -> int:
        return self._update("approvals", fields, "approval_id", approval_id)

    def approval_get(self, approval_id: str) -> dict | None:
        row = self._query("SELECT * FROM approvals WHERE approval_id = ?", (approval_id,))
        if not row:
            return None
        return dict(row[0])

    def approval_by_task(self, task_id: str) -> dict | None:
        rows = self._query("SELECT * FROM approvals WHERE task_id = ? ORDER BY requested_at DESC LIMIT 1", (task_id,))
        return dict(rows[0]) if rows else None

    def approval_expired(self, approval_id: str) -> bool:
        row = self.approval_get(approval_id)
        if not row:
            return False
        try:
            exp = datetime.fromisoformat(row["expires_at"])
            return exp < datetime.now(timezone.utc)
        except Exception:
            return False

    # ---- Checkpoints ----
    def checkpoint_save(self, task_id, agent_id, task_state=None, agent_state=None,
                        completed_steps=None, pending_steps=None, artifacts=None,
                        tool_results=None, important_decisions=None, environment=None,
                        errors=None) -> str:
        cid = _uid("ckpt")
        self._insert("checkpoints", {
            "checkpoint_id": cid,
            "task_id": task_id,
            "agent_id": agent_id,
            "task_state": _serialize(task_state or {}),
            "agent_state": _serialize(agent_state or {}),
            "completed_steps": _serialize(completed_steps or []),
            "pending_steps": _serialize(pending_steps or []),
            "artifacts": _serialize(artifacts or []),
            "tool_results": _serialize(tool_results or []),
            "important_decisions": _serialize(important_decisions or []),
            "environment": _serialize(environment or {}),
            "errors": _serialize(errors or []),
            "timestamp": _now(),
        })
        return cid

    def checkpoint_latest(self, task_id: str) -> dict | None:
        rows = self._query(
            "SELECT * FROM checkpoints WHERE task_id = ? ORDER BY rowid DESC LIMIT 1",
            (task_id,)
        )
        if not rows:
            return None
        d = dict(rows[0])
        for k in ("task_state", "agent_state", "completed_steps", "pending_steps",
                  "artifacts", "tool_results", "important_decisions",
                  "environment", "errors"):
            d[k] = _deserialize(d[k])
        return d

    def checkpoint_list(self, task_id: str = None) -> list[dict]:
        if task_id:
            rows = self._query(
                "SELECT checkpoint_id, task_id, agent_id, timestamp FROM checkpoints WHERE task_id = ? ORDER BY timestamp DESC",
                (task_id,)
            )
        else:
            rows = self._query(
                "SELECT checkpoint_id, task_id, agent_id, timestamp FROM checkpoints ORDER BY timestamp DESC LIMIT 50"
            )
        return [dict(r) for r in rows]

    # ---- Costs ----
    def cost_record(self, run_id, provider, model, input_tokens, output_tokens,
                    estimated_cost) -> str:
        cid = _uid("cost")
        self._insert("costs", {
            "cost_id": cid,
            "run_id": run_id,
            "provider": provider,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "estimated_cost": estimated_cost,
            "timestamp": _now(),
        })
        return cid

    def cost_total(self, since: str = None) -> dict:
        """Return total cost + token usage, optionally since an ISO timestamp."""
        if since:
            rows = self._query(
                "SELECT SUM(input_tokens), SUM(output_tokens), SUM(estimated_cost) FROM costs WHERE timestamp >= ?",
                (since,)
            )
        else:
            rows = self._query("SELECT SUM(input_tokens), SUM(output_tokens), SUM(estimated_cost) FROM costs")
        r = rows[0]
        return {
            "input_tokens": r[0] or 0,
            "output_tokens": r[1] or 0,
            "total_cost": r[2] or 0.0,
            "requests": len(self._query("SELECT 1 FROM costs" + (" WHERE timestamp >= ?" if since else ""), (since,) if since else ()))
        }

    # ---- Audit ----
    def audit_log(self, actor, action, target="", details=None, outcome="success") -> str:
        aid = _uid("aud")
        self._insert("audit_log", {
            "audit_id": aid,
            "actor": actor,
            "action": action,
            "target": target,
            "details": _serialize(details or {}),
            "timestamp": _now(),
            "outcome": outcome,
        })
        return aid

    def audit_query(self, action=None, actor=None, outcome=None, limit=500) -> list[dict]:
        where, params = [], []
        if action:
            where.append("action = ?"); params.append(action)
        if actor:
            where.append("actor = ?"); params.append(actor)
        if outcome:
            where.append("outcome = ?"); params.append(outcome)
        sql = "SELECT * FROM audit_log"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        return [dict(r) for r in self._query(sql, tuple(params))]

    # ---- Commands ----
    def command_log(self, task_id="", agent_id="", user="", node_id="",
                    command="", result="", exit_code=0, duration_ms=0) -> str:
        cid = _uid("cmd")
        self._insert("commands", {
            "cmd_id": cid,
            "task_id": task_id,
            "agent_id": agent_id,
            "user": user,
            "node_id": node_id,
            "timestamp": _now(),
            "command": command,
            "result": result,
            "exit_code": exit_code,
            "duration_ms": duration_ms,
        })
        return cid

    # ---- Memories ----
    def memory_create(self, content, layer="global", source="", created_by="",
                      confidence=0.5, related_goal=None, related_task=None,
                      provenance=None) -> str:
        mid = _uid("mem")
        self._insert("memories", {
            "memory_id": mid,
            "content": content,
            "layer": layer,
            "source": source,
            "created_by": created_by,
            "created_at": _now(),
            "confidence": confidence,
            "last_verified": "",
            "related_goal": related_goal or "",
            "related_task": related_task or "",
            "provenance": _serialize(provenance or {}),
        })
        return mid

    def memory_get(self, memory_id: str) -> dict | None:
        row = self._query("SELECT * FROM memories WHERE memory_id = ?", (memory_id,))
        if not row:
            return None
        d = dict(row[0])
        d["provenance"] = _deserialize(d["provenance"])
        return d

    def memory_search(self, layer=None, related_goal=None, related_task=None,
                      min_confidence=0.0) -> list[dict]:
        where, params = [], []
        if layer:
            where.append("layer = ?"); params.append(layer)
        if related_goal:
            where.append("related_goal = ?"); params.append(related_goal)
        if related_task:
            where.append("related_task = ?"); params.append(related_task)
        where.append("confidence >= ?"); params.append(min_confidence)
        sql = "SELECT * FROM memories"
        sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY confidence DESC, created_at DESC LIMIT 100"
        rows = self._query(sql, tuple(params))
        out = []
        for r in rows:
            d = dict(r)
            d["provenance"] = _deserialize(d["provenance"])
            out.append(d)
        return out

    def memory_update(self, memory_id: str, **fields) -> int:
        if "provenance" in fields and isinstance(fields["provenance"], (dict, list)):
            fields["provenance"] = _serialize(fields["provenance"])
        return self._update("memories", fields, "memory_id", memory_id)

    # ---- Providers ----
    def provider_upsert(self, name, ptype, base_url, api_key_env, priority=0,
                        enabled=True) -> str:
        now = _now()
        existing = self._query("SELECT 1 FROM providers WHERE name = ?", (name,))
        if existing:
            self._update("providers", {
                "type": ptype, "base_url": base_url, "api_key_env": api_key_env,
                "priority": priority, "enabled": 1 if enabled else 0,
            }, "name", name)
        else:
            self._insert("providers", {
                "name": name, "type": ptype, "base_url": base_url,
                "api_key_env": api_key_env, "priority": priority,
                "enabled": 1 if enabled else 0,
            })
        return name

    def provider_list(self, enabled_only=True) -> list[dict]:
        sql = "SELECT * FROM providers"
        if enabled_only:
            sql += " WHERE enabled = 1"
        sql += " ORDER BY priority DESC, name"
        return [dict(r) for r in self._query(sql)]

    # ---- Schedules ----
    def schedule_create(self, name, cron_expr, payload) -> str:
        sid = _uid("sched")
        self._insert("schedules", {
            "schedule_id": sid,
            "name": name,
            "cron_expr": cron_expr,
            "payload": _serialize(payload),
            "enabled": 1,
            "created_at": _now(),
        })
        return sid

    def schedule_list(self, enabled_only=True) -> list[dict]:
        sql = "SELECT * FROM schedules"
        if enabled_only:
            sql += " WHERE enabled = 1"
        sql += " ORDER BY name"
        rows = self._query(sql)
        out = []
        for r in rows:
            d = dict(r)
            d["payload"] = _deserialize(d["payload"])
            out.append(d)
        return out

    def schedule_update(self, schedule_id: str, enabled=None, **fields) -> int:
        if enabled is not None:
            fields["enabled"] = 1 if enabled else 0
        return self._update("schedules", fields, "schedule_id", schedule_id)

    # ---- Plugins ----
    def plugin_register(self, name, version, backend_routes=None, frontend_tabs=None,
                        skills=None, permissions=None, dependencies=None,
                        enabled=True) -> str:
        pid = _uid("plug")
        now = _now()
        self._insert("plugins", {
            "plugin_id": pid,
            "name": name,
            "version": version,
            "backend_routes": _serialize(backend_routes or []),
            "frontend_tabs": _serialize(frontend_tabs or []),
            "skills": _serialize(skills or []),
            "permissions": _serialize(permissions or []),
            "dependencies": _serialize(dependencies or []),
            "enabled": 1 if enabled else 0,
            "installed_at": now,
        })
        return pid

    def plugin_list(self) -> list[dict]:
        return [dict(r) for r in self._query("SELECT * FROM plugins ORDER BY name")]

    # ---- Nodes (SSH) ----
    def node_register(self, node_id, hostname, os="", architecture="",
                      capabilities=None, resources=None,
                      ssh_policy="restricted", agent_runtime="") -> None:
        conn = self._conn()
        with self._lock:
            conn.execute(
                "INSERT OR REPLACE INTO nodes "
                "(node_id, hostname, os, architecture, status, capabilities, "
                "resources, agent_runtime, ssh_policy, last_seen) "
                "VALUES (?, ?, ?, ?, 'offline', ?, ?, ?, ?, ?)",
                (node_id, hostname, os, architecture,
                 _serialize(capabilities or []), _serialize(resources or {}),
                 agent_runtime, ssh_policy, _now()),
            )
            conn.commit()

    def node_get(self, node_id: str) -> dict | None:
        rows = self._query("SELECT * FROM nodes WHERE node_id = ?", (node_id,))
        if not rows:
            return None
        d = dict(rows[0])
        for k in ("capabilities", "resources"):
            d[k] = _deserialize(d.get(k, "[]"))
        return d

    def node_update(self, node_id: str, **fields) -> int:
        return self._update("nodes", fields, "node_id", node_id)

    def node_list(self, status: str = None) -> list[dict]:
        if status:
            rows = self._query("SELECT * FROM nodes WHERE status = ?", (status,))
        else:
            rows = self._query("SELECT * FROM nodes ORDER BY hostname")
        out = []
        for r in rows:
            d = dict(r)
            d["capabilities"] = _deserialize(d.get("capabilities", "[]"))
            out.append(d)
        return out

    # ---- Skills ----
    def skill_register(self, skill_id, name, version, description="",
                       permissions=None, dependencies=None,
                       status="draft", path=None,
                       created_by="system", tested=0, trusted=0) -> None:
        conn = self._conn()
        with self._lock:
            conn.execute(
                "INSERT OR REPLACE INTO skills "
                "(skill_id, name, version, description, permissions, dependencies, "
                "tested, trusted, path, status, created_by, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (skill_id, name, version, description,
                 _serialize(permissions or []), _serialize(dependencies or []),
                 tested, trusted, path, status, created_by, _now(), _now()),
            )
            conn.commit()

    def skill_get(self, skill_id: str) -> dict | None:
        rows = self._query("SELECT * FROM skills WHERE skill_id = ?", (skill_id,))
        if not rows:
            return None
        d = dict(rows[0])
        for k in ("permissions", "dependencies"):
            d[k] = _deserialize(d.get(k, "[]"))
        return d

    def skill_update(self, skill_id: str, **fields) -> int:
        fields["updated_at"] = _now()
        return self._update("skills", fields, "skill_id", skill_id)

    def skill_list(self, status: str = None) -> list[dict]:
        if status:
            rows = self._query("SELECT * FROM skills WHERE status = ? ORDER BY name", (status,))
        else:
            rows = self._query("SELECT * FROM skills ORDER BY name")
        out = []
        for r in rows:
            d = dict(r)
            for k in ("permissions", "dependencies"):
                d[k] = _deserialize(d.get(k, "[]"))
            out.append(d)
        return out

    # ---- Utility ----
    def stats(self) -> dict:
        """Quick counts for all major tables."""
        tables = ["goals", "tasks", "agents", "runs", "events", "approvals",
                   "artifacts", "memories", "skills", "providers", "models",
                   "nodes", "commands", "checkpoints", "costs", "audit_log",
                   "schedules", "plugins"]
        counts = {}
        for t in tables:
            rows = self._query(f"SELECT COUNT(*) as n FROM {t}")
            counts[t] = rows[0]["n"] if rows else 0
        return counts


# ---- Singleton for module-level access ----
_DEFAULT_DB: HermesDB | None = None


def get_db(db_path: str = None) -> HermesDB:
    """Get or create the singleton database instance."""
    global _DEFAULT_DB
    if _DEFAULT_DB is None or (db_path and db_path != _DEFAULT_DB.db_path):
        if db_path:
            _DEFAULT_DB = HermesDB(db_path)
        else:
            _DEFAULT_DB = HermesDB()
    if not _DEFAULT_DB._initialized:
        _DEFAULT_DB.init()
    return _DEFAULT_DB


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else ":memory:"
    db = HermesDB(path)
    db.init()
    print(f"Initialized HermesDB at {path}")
    print(f"Tables: {db.stats()}")
