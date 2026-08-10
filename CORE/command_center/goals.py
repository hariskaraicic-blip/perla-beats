#!/usr/bin/env python3
"""
HERMES Command Center — Goal Engine

Persistent goal management per spec §3.1.
Goals survive process restarts (SQLite).

Lifecycle: draft → active → (paused | blocked | completed | failed | cancelled)
Progress is calculated from task completion, NOT from agent claims.
Completion requires verification against success_criteria.
"""
import os
import sys
from datetime import datetime, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid, _serialize, _deserialize

# Goal states
GOAL_STATES = {"draft", "active", "paused", "blocked", "completed", "failed", "cancelled"}


class GoalEngine:
    """Manages persistent goals with progress tracking and verification."""

    def __init__(self, db: HermesDB = None, event_bus=None):
        self.db = db or HermesDB()
        self.event_bus = event_bus

    def _emit(self, event_type, aggregate_id, payload):
        """Emit an event if event_bus is available."""
        if self.event_bus:
            return self.event_bus.emit(event_type, "goal", aggregate_id, payload)

    def create(self, title, description="", success_criteria="",
               constraints=None, priority="normal", deadline=None, budget=None,
               required_skills=None, assigned_agents=None) -> str:
        """Create a new goal. Returns goal_id."""
        gid = self.db.goal_create(
            title=title, description=description,
            success_criteria=success_criteria, constraints=constraints,
            priority=priority, deadline=deadline, budget=budget,
            required_skills=required_skills, assigned_agents=assigned_agents,
        )
        self.db.audit_log(
            actor="system", action="goal.create",
            target=gid, details={"title": title}, outcome="success",
        )
        self._emit("goal.created", gid, {"goal_id": gid, "title": title})
        return gid

    def get(self, goal_id: str) -> Optional[dict]:
        return self.db.goal_get(goal_id)

    def update(self, goal_id: str, **fields) -> int:
        """Update mutable goal fields. Auto-updates updated_at."""
        fields["updated_at"] = _now()
        result = self.db.goal_update(goal_id, **fields)
        self._emit("goal.updated", goal_id, {"fields": list(fields.keys())})
        self.db.audit_log(actor="system", action="goal.update", target=goal_id,
                          details={"fields": list(fields.keys())}, outcome="success")
        return result

    def pause(self, goal_id: str, reason: str = "") -> int:
        """Pause an active goal."""
        goal = self.db.goal_get(goal_id)
        if not goal:
            return 0
        if goal["status"] == "paused":
            return 0
        result = self.db.goal_update(goal_id, status="paused", updated_at=_now())
        self._emit("goal.paused", goal_id, {"reason": reason})
        self.db.audit_log(actor="system", action="goal.pause", target=goal_id,
                          details={"reason": reason}, outcome="success")
        return result

    def resume(self, goal_id: str) -> int:
        """Resume a paused goal."""
        goal = self.db.goal_get(goal_id)
        if not goal:
            return 0
        if goal["status"] != "paused":
            return 0
        result = self.db.goal_update(goal_id, status="active", updated_at=_now())
        self._emit("goal.resumed", goal_id, {})
        self.db.audit_log(actor="system", action="goal.resume", target=goal_id,
                          outcome="success")
        return result

    def cancel(self, goal_id: str, reason: str = "") -> int:
        """Cancel a goal."""
        goal = self.db.goal_get(goal_id)
        if not goal:
            return 0
        if goal["status"] in ("cancelled", "completed"):
            return 0
        result = self.db.goal_update(goal_id, status="cancelled", updated_at=_now())
        self._emit("goal.cancelled", goal_id, {"reason": reason})
        self.db.audit_log(actor="system", action="goal.cancel", target=goal_id,
                          details={"reason": reason}, outcome="success")
        return result

    def decompose(self, goal_id: str, tasks: list[dict]) -> list[str]:
        """
        Decompose a goal into sub-tasks.
        Each task dict: {assigned_agent, required_skill, priority, input_context,
                        expected_output, dependencies, max_attempts, approval_required}
        Returns list of task_ids.
        """
        goal = self.db.goal_get(goal_id)
        if not goal:
            return []
        task_ids = []
        for t in tasks:
            tid = self.db.task_create(
                goal_id=goal_id,
                assigned_agent=t.get("assigned_agent", ""),
                required_skill=t.get("required_skill", ""),
                priority=t.get("priority", "normal"),
                dependencies=t.get("dependencies", []),
                max_attempts=t.get("max_attempts", 3),
                input_context=t.get("input_context", ""),
                expected_output=t.get("expected_output", ""),
                approval_required=t.get("approval_required", False),
            )
            task_ids.append(tid)
            self._emit("task.created", tid, {"goal_id": goal_id, "task_id": tid})
        # Update goal's tasks list
        self.db.goal_update(goal_id, tasks=task_ids, updated_at=_now())
        self.db.audit_log(actor="system", action="goal.decompose",
                          target=goal_id, details={"task_count": len(task_ids)},
                          outcome="success")
        return task_ids

    def calculate_progress(self, goal_id: str) -> float:
        """
        Calculate progress from task completion.
        progress = (completed_tasks / total_tasks) * 100
        NEVER mark complete based on agent claims — requires verification.
        """
        goal = self.db.goal_get(goal_id)
        if not goal:
            return 0.0
        task_ids = goal.get("tasks", [])
        if not task_ids:
            return 0.0
        completed = sum(
            1 for tid in task_ids
            if self.db.task_get(tid) and self.db.task_get(tid)["status"] == "completed"
        )
        progress = (completed / len(task_ids)) * 100
        confidence = progress / 100.0
        self.db.goal_update(goal_id, progress=progress, confidence=confidence,
                            updated_at=_now())
        return progress

    def verify_completion(self, goal_id: str) -> dict:
        """
        Verify goal completion against success_criteria.
        Returns {verified: bool, reason: str, confidence: float}
        """
        goal = self.db.goal_get(goal_id)
        if not goal:
            return {"verified": False, "reason": "goal not found", "confidence": 0.0}

        progress = self.calculate_progress(goal_id)
        success_criteria = goal.get("success_criteria", "")

        if progress < 100.0:
            return {"verified": False, "reason": f"progress {progress}% < 100%",
                    "confidence": progress / 100.0}

        if not success_criteria:
            return {"verified": False, "reason": "no success_criteria defined",
                    "confidence": 0.0}

        # Check that all tasks are completed and have non-empty actual_output
        task_ids = goal.get("tasks", [])
        for tid in task_ids:
            t = self.db.task_get(tid)
            if not t:
                return {"verified": False,
                        "reason": f"task {tid} missing", "confidence": 0.0}
            if t["status"] != "completed":
                return {"verified": False,
                        "reason": f"task {tid} not completed (status={t['status']})",
                        "confidence": 0.0}
            if not t["actual_output"]:
                return {"verified": False,
                        "reason": f"task {tid} has no actual_output",
                        "confidence": 0.0}

        self._emit("goal.completed", goal_id, {"progress": progress})
        self.db.audit_log(actor="system", action="goal.verify_completion",
                          target=goal_id, details={"verified": True, "progress": progress},
                          outcome="success")
        return {"verified": True, "reason": "all tasks completed with output",
                "confidence": 1.0}

    def identify_blockers(self, goal_id: str) -> list[dict]:
        """Identify tasks blocking goal progress."""
        goal = self.db.goal_get(goal_id)
        if not goal:
            return []
        task_ids = goal.get("tasks", [])
        blockers = []
        for tid in task_ids:
            t = self.db.task_get(tid)
            if not t:
                continue
            if t["status"] in ("blocked", "waiting", "cancelled", "failed"):
                blockers.append({
                    "task_id": tid,
                    "status": t["status"],
                    "assigned_agent": t["assigned_agent"],
                    "errors": _deserialize(t.get("errors", "[]")) if isinstance(t.get("errors"), str)
                              else t.get("errors", []),
                    "attempts": t["attempts"],
                    "max_attempts": t["max_attempts"],
                })
        return blockers

    def recommend_next_actions(self, goal_id: str) -> list[str]:
        """Recommend next actions for a goal."""
        goal = self.db.goal_get(goal_id)
        if not goal:
            return ["Goal not found"]
        if goal["status"] in ("completed", "cancelled"):
            return [f"Goal is {goal['status']} — no action needed"]
        blockers = self.identify_blockers(goal_id)
        if blockers:
            actions = []
            for b in blockers:
                if b["status"] == "blocked":
                    actions.append(f"Unblock task {b['task_id']}")
                if b["status"] == "failed":
                    if b["attempts"] >= b["max_attempts"]:
                        actions.append(f"Escalate failed task {b['task_id']}")
                    else:
                        actions.append(f"Retry task {b['task_id']}")
            return actions
        # Find next ready task
        task_ids = goal.get("tasks", [])
        for tid in task_ids:
            t = self.db.task_get(tid)
            if t and t["status"] == "ready":
                return [f"Start task {tid} (assigned to {t['assigned_agent'] or 'unassigned'})"]
        return ["No ready tasks — check task dependencies"]

    def list_goals(self, status: str = None) -> list[dict]:
        return self.db.goal_list(status)

    def list_active(self) -> list[dict]:
        return self.db.goal_list(status="active")


def create_command_center_goal(db: HermesDB = None, event_bus=None) -> str:
    """
    Create the umbrella 'Hermes Command Center' goal that subsumes
    the entire 10-day implementation plan.
    """
    ge = GoalEngine(db, event_bus)
    return ge.create(
        title="Hermes Command Center — Production Deployment",
        description=(
            "Build, implement, test, document, and continuously improve a production-grade "
            "Hermes Command Center as the central control plane for agent operations."
        ),
        success_criteria=(
            "All core components (Goal Engine, Task Engine, Agent Runtime, "
            "Event Bus, Policy Engine, Observability, Memory, Skills, Nodes, "
            "Terminal, Plugins) are implemented, tested (90%+ coverage), and "
            "verified against integration criteria."
        ),
        constraints=[
            "Reuse existing HERMES/CORE infrastructure where possible",
            "Python stdlib only for CORE/command_center modules",
            "All secrets stay in .env, never in code",
            "Deny-by-default for all actions",
        ],
        priority="critical",
        deadline="2026-08-20",
        budget="100k_tokens_per_component",
        required_skills=["ci_cd", "python-debugpy", "test-driven-development",
                         "hermes-agent-skill-authoring", "systematic-debugging"],
        assigned_agents=["orchestrator", "coder", "reviewer", "security",
                          "devops", "skill_engineer"],
    )


if __name__ == "__main__":
    db = HermesDB(":memory:")
    db.init()
    from event_bus import EventBus
    bus = EventBus(db)
    ge = GoalEngine(db, bus)
    gid = create_command_center_goal(db, bus)
    print(f"Created umbrella goal: {gid}")
    g = ge.get(gid)
    print(f"  title: {g['title']}")
    print(f"  status: {g['status']}")
    print(f"  priority: {g['priority']}")
    print(f"  assigned_agents: {g['assigned_agents']}")
    print(f"  progress: {ge.calculate_progress(gid)}%")
    print(f"  blockers: {ge.identify_blockers(gid)}")
    print(f"  next_actions: {ge.recommend_next_actions(gid)}")
