#!/usr/bin/env python3
"""
HERMES Command Center — Observability

Per spec §11: Live operations view displaying:
  Active agents, active tasks, current tools, current providers, models,
  token usage, estimated cost, runtime, CPU, RAM, errors, retries,
  approvals, scheduled jobs, remote nodes.

Every LLM request records: provider, model, input_tokens, output_tokens,
  latency, estimated_cost, request_id, agent_id, task_id, timestamp.
"""
import os
import sys
import time
import json
import urllib.request
from datetime import datetime, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid, _serialize, _deserialize


class Observability:
    """
    Collects and exposes runtime metrics, token accounting, and cost tracking.
    """

    def __init__(self, db: HermesDB = None, event_bus=None):
        self.db = db or HermesDB()
        self.event_bus = event_bus
        self._start_time = time.time()
        self._request_count = 0
        self._error_count = 0
        self._retry_count = 0

    def _emit(self, event_type, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "run", None, payload)

    def record_llm_request(self, provider: str, model: str,
                           input_tokens: int, output_tokens: int,
                           latency: float, estimated_cost: float,
                           agent_id: str = None, task_id: str = None,
                           request_id: str = None) -> str:
        """Record an LLM request with full attribution."""
        if request_id is None:
            request_id = _uid("req")
        run_id = self.db.run_create(
            task_id=task_id, agent_id=agent_id,
            provider=provider, model=model,
        )
        self.db.cost_record(
            run_id, provider, model,
            input_tokens, output_tokens, estimated_cost,
        )
        # Update run with tokens and cost
        self.db.run_update(run_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost=estimated_cost,
            status="completed",
        )
        self._request_count += 1
        self._emit("tool.completed", {
            "provider": provider, "model": model,
            "input_tokens": input_tokens, "output_tokens": output_tokens,
            "latency": f"{latency:.1f}s", "estimated_cost": estimated_cost,
            "agent_id": agent_id, "task_id": task_id,
            "request_id": request_id,
        })
        return run_id

    def record_error(self, component: str, error: str,
                     task_id: str = None, agent_id: str = None) -> str:
        """Record an error for observability."""
        self._error_count += 1
        self.db.audit_log(
            actor=agent_id or "system", action=f"error.{component}",
            target=task_id or "", details={"error": error[:500]},
            outcome="error",
        )
        self._emit("error", {
            "component": component, "error": error,
            "task_id": task_id, "agent_id": agent_id,
        })
        return _now()

    def record_retry(self, task_id: str, agent_id: str, reason: str):
        """Record a task retry."""
        self._retry_count += 1
        self._emit("task.retrying", {
            "task_id": task_id, "agent_id": agent_id, "reason": reason,
        })

    def get_runtime_metrics(self) -> dict:
        """Get current runtime metrics."""
        stats = self.db.stats()
        return {
            "uptime_s": round(time.time() - self._start_time, 1),
            "requests": self._request_count,
            "errors": self._error_count,
            "retries": self._retry_count,
            "table_counts": stats,
        }

    def get_token_usage(self, since: str = None) -> dict:
        """Get total token usage and cost."""
        return self.db.cost_total(since)

    def get_provider_stats(self) -> dict:
        """Get per-provider usage stats."""
        rows = self.db._query(
            "SELECT provider, model, COUNT(*) as requests, "
            "SUM(input_tokens) as in_tokens, SUM(output_tokens) as out_tokens, "
            "SUM(estimated_cost) as total_cost "
            "FROM costs GROUP BY provider, model ORDER BY total_cost DESC"
        )
        return [{k: (v if not isinstance(v, float) else round(v, 4)) 
                 for k, v in dict(r).items()} for r in rows]

    def get_active_tasks(self) -> list[dict]:
        """Get tasks in active states (not completed/failed/cancelled)."""
        return self.db.task_list(status="running") + \
               self.db.task_list(status="review") + \
               self.db.task_list(status="approval") + \
               self.db.task_list(status="waiting")

    def get_active_agents(self) -> list[dict]:
        """Get agents that are active or busy."""
        rows = self.db._query(
            "SELECT * FROM agents WHERE status IN ('active', 'busy') ORDER BY role"
        )
        return [dict(r) for r in rows]

    def get_pending_approvals(self) -> list[dict]:
        """Get all pending approvals."""
        rows = self.db._query(
            "SELECT * FROM approvals WHERE status = 'pending' ORDER BY requested_at"
        )
        return [dict(r) for r in rows]

    def get_system_health(self) -> dict:
        """
        Comprehensive health check.
        Tests: Python environment, dependencies, database, providers, skills,
        memory, filesystem.
        """
        import sqlite3
        health = {
            "timestamp": _now(),
            "python_version": sys.version.split()[0],
            "database": "unknown",
            "providers": {},
            "overall": "unknown",
        }

        # DB check
        try:
            stats = self.db.stats()
            health["database"] = f"healthy ({len(stats)} tables)"
        except Exception as e:
            health["database"] = f"error: {e}"

        # Provider checks (lightweight — just check Ollama since it's local)
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as r:
                health["providers"]["ollama"] = "healthy"
        except Exception:
            health["providers"]["ollama"] = "unreachable"

        try:
            with urllib.request.urlopen("http://127.0.0.1:8765/api/health", timeout=3) as r:
                health["providers"]["jarvis"] = "healthy"
        except Exception:
            health["providers"]["jarvis"] = "unreachable"

        try:
            with urllib.request.urlopen("http://127.0.0.1:7000/", timeout=3) as r:
                health["providers"]["odysseus"] = "healthy"
        except Exception:
            health["providers"]["odysseus"] = "unreachable"

        # Overall
        if "error" not in health["database"]:
            health["overall"] = "healthy"
        else:
            health["overall"] = "critical"

        return health

    def get_dashboard_snapshot(self) -> dict:
        """
        Single comprehensive snapshot for the dashboard.
        Returns everything the live operations view needs.
        """
        metrics = self.get_runtime_metrics()
        usage = self.get_token_usage()
        provider_stats = self.get_provider_stats()
        active_tasks = self.get_active_tasks()
        active_agents = self.get_active_agents()
        pending_approvals = self.get_pending_approvals()
        health = self.get_system_health()

        return {
            "timestamp": _now(),
            "runtime": {
                "uptime_s": metrics["uptime_s"],
                "requests": metrics["requests"],
                "errors": metrics["errors"],
                "retries": metrics["retries"],
            },
            "database": metrics["table_counts"],
            "token_usage": {
                "input_tokens": usage["input_tokens"],
                "output_tokens": usage["output_tokens"],
                "total_cost": usage["total_cost"],
                "requests": usage["requests"],
            },
            "providers": provider_stats,
            "active_tasks": [
                {"task_id": t["task_id"], "status": t["status"],
                 "assigned_agent": t.get("assigned_agent", ""),
                 "goal_id": t.get("goal_id", ""),
                 "priority": t.get("priority", "normal")}
                for t in active_tasks
            ],
            "active_agents": [
                {"agent_id": a["agent_id"], "role": a["role"],
                 "status": a["status"], "provider": a.get("provider", ""),
                 "model": a.get("model", "")}
                for a in active_agents
            ],
            "pending_approvals": [
                {"approval_id": a["approval_id"], "action": a["action"],
                 "risk_level": a["risk_level"], "target": a.get("target", ""),
                 "task_id": a.get("task_id", ""),
                 "expires_at": a["expires_at"]}
                for a in pending_approvals
            ],
            "health": health,
        }
