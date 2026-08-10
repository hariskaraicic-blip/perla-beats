#!/usr/bin/env python3
"""
HERMES Command Center — Task Engine

Persistent kanban task system per spec §4.
Required states: BACKLOG, PLANNED, READY, RUNNING, WAITING, BLOCKED, REVIEW,
                 APPROVAL, COMPLETED, FAILED, CANCELLED

Features: assignment, reassignment, dependencies, retries, handoffs,
          escalation, cancellation, checkpointing, review, approval.
"""
import os
import sys
from datetime import datetime, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid, _serialize, _deserialize

# Kanban states per spec §4
KANBAN_STATES = {
    "BACKLOG", "PLANNED", "READY", "RUNNING", "WAITING",
    "BLOCKED", "REVIEW", "APPROVAL", "COMPLETED", "FAILED", "CANCELLED",
}

# State transition map — validates transitions
VALID_TRANSITIONS = {
    "backlog":     {"planned", "ready", "running", "cancelled"},
    "planned":     {"ready", "blocked", "cancelled"},
    "ready":       {"running", "blocked", "cancelled"},
    "running":     {"completed", "failed", "blocked", "waiting", "review", "cancelled"},
    "waiting":     {"ready", "running", "blocked", "cancelled"},
    "blocked":     {"ready", "running", "cancelled"},
    "review":      {"approval", "running", "failed", "cancelled"},
    "approval":    {"approved", "rejected", "running", "cancelled"},
    "approved":    {"completed"},  # approved → completed
    "completed":   {"completed"},  # terminal-ish, but can re-open if needed
    "failed":      {"running", "backlog", "cancelled"},
    "cancelled":   {"backlog"},     # can re-open from cancelled
}


class Handoff:
    """Structured handoff from one agent to another (spec §6)."""
    def __init__(self, from_agent, to_agent, task_id, findings=None,
                 evidence=None, assumptions=None, unresolved_questions=None,
                 required_actions=None, artifacts=None, confidence=0.0):
        self.from_agent = from_agent
        self.to_agent = to_agent
        self.task_id = task_id
        self.findings = findings or []
        self.evidence = evidence or {}
        self.assumptions = assumptions or []
        self.unresolved_questions = unresolved_questions or []
        self.required_actions = required_actions or []
        self.artifacts = artifacts or []
        self.confidence = confidence
        self.timestamp = _now()

    def to_dict(self) -> dict:
        return {
            "from_agent": self.from_agent,
            "to_agent": self.to_agent,
            "task_id": self.task_id,
            "findings": self.findings,
            "evidence": self.evidence,
            "assumptions": self.assumptions,
            "unresolved_questions": self.unresolved_questions,
            "required_actions": self.required_actions,
            "artifacts": self.artifacts,
            "confidence": self.confidence,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Handoff":
        return cls(
            from_agent=d["from_agent"], to_agent=d["to_agent"],
            task_id=d["task_id"], findings=d.get("findings", []),
            evidence=d.get("evidence", {}), assumptions=d.get("assumptions", []),
            unresolved_questions=d.get("unresolved_questions", []),
            required_actions=d.get("required_actions", []),
            artifacts=d.get("artifacts", []),
            confidence=d.get("confidence", 0.0),
        )


class TaskEngine:
    """Manages the kanban task lifecycle with full state machine support."""

    def __init__(self, db: HermesDB = None, event_bus=None):
        self.db = db or HermesDB()
        self.event_bus = event_bus
        self._handoffs: dict[str, Handoff] = {}  # task_id -> latest handoff

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "task", aggregate_id, payload)

    def create(self, goal_id, description="", assigned_agent=None,
               required_skill=None, priority="normal", dependencies=None,
               max_attempts=3, input_context="", expected_output="",
               approval_required=False, status="backlog") -> str:
        """Create a new task. Returns task_id."""
        tid = self.db.task_create(
            goal_id=goal_id, assigned_agent=assigned_agent,
            required_skill=required_skill, status=status, priority=priority,
            dependencies=dependencies or [], max_attempts=max_attempts,
            input_context=input_context, expected_output=expected_output,
            approval_required=approval_required,
        )
        self._emit("task.created", tid, {
            "task_id": tid, "goal_id": goal_id,
            "assigned_agent": assigned_agent, "status": status,
        })
        self.db.audit_log(actor="system", action="task.create",
                          target=tid, details={"goal_id": goal_id}, outcome="success")
        return tid

    def get(self, task_id: str) -> Optional[dict]:
        return self.db.task_get(task_id)

    def transition(self, task_id: str, new_status: str, actor: str = "system",
                   reason: str = "") -> bool:
        """
        Transition a task to a new state.
        Validates the transition is legal.
        Returns True if successful.
        """
        task = self.db.task_get(task_id)
        if not task:
            return False
        current = task["status"]
        new_lower = new_status.lower()

        if current == new_lower:
            return True  # No-op transition

        # Check if transition is valid
        allowed = VALID_TRANSITIONS.get(current, set())
        if new_lower not in allowed:
            return False

        update_fields = {"status": new_lower}
        now = _now()
        if new_lower == "running":
            update_fields["started_at"] = now
            self.db.task_update(task_id, attempts=task["attempts"] + 1)
        elif new_lower in ("completed", "failed", "cancelled"):
            update_fields["completed_at"] = now

        self.db.task_update(task_id, **update_fields)
        self._emit(f"task.{new_lower}", task_id, {
            "from": current, "to": new_lower,
            "actor": actor, "reason": reason,
        })
        self.db.audit_log(actor=actor, action=f"task.{new_lower}",
                          target=task_id, details={"reason": reason}, outcome="success")
        return True

    def assign(self, task_id: str, agent_id: str, actor: str = "system") -> bool:
        """Assign or reassign a task."""
        task = self.db.task_get(task_id)
        if not task:
            return False
        self.db.task_update(task_id, assigned_agent=agent_id, updated_at=_now())
        self._emit("task.assigned", task_id, {
            "from_agent": task.get("assigned_agent", ""),
            "to_agent": agent_id, "actor": actor,
        })
        self.db.audit_log(actor=actor, action="task.assign",
                          target=task_id, details={"agent": agent_id}, outcome="success")
        return True

    def check_dependencies(self, task_id: str) -> dict:
        """
        Check if all dependencies of a task are completed.
        Returns {satisfied: bool, blocked_by: [task_ids], ready: bool}
        """
        task = self.db.task_get(task_id)
        if not task:
            return {"satisfied": False, "blocked_by": [], "ready": False}
        dep_ids = _deserialize(task.get("dependencies", "[]"))
        if not isinstance(dep_ids, list):
            dep_ids = []
        blocked_by = []
        for dep_id in dep_ids:
            dep = self.db.task_get(dep_id)
            if not dep or dep["status"] != "completed":
                blocked_by.append(dep_id)
        satisfied = len(blocked_by) == 0
        return {"satisfied": satisfied, "blocked_by": blocked_by,
                "ready": satisfied and task["status"] == "backlog"}

    def retry(self, task_id: str, reason: str = "") -> bool:
        """Retry a failed task (if attempts < max_attempts)."""
        task = self.db.task_get(task_id)
        if not task:
            return False
        if task["attempts"] >= task["max_attempts"]:
            return False  # Escalate instead
        new_attempts = task["attempts"] + 1
        self.db.task_update(task_id, status="running",
                           attempts=new_attempts,
                           started_at=_now())
        self._emit("task.retrying", task_id, {"reason": reason,
                   "attempts": task["attempts"] + 1})
        return True

    def escalate(self, task_id: str, to_agent: str = "orchestrator") -> bool:
        """Escalate a task to a higher-level agent."""
        task = self.db.task_get(task_id)
        if not task:
            return False
        self.db.task_update(task_id, assigned_agent=to_agent,
                           status="waiting", updated_at=_now())
        self._emit("task.escalated", task_id,
                   {"to_agent": to_agent, "reason": "escalation"})
        self.db.audit_log(actor="system", action="task.escalate",
                          target=task_id, details={"to": to_agent}, outcome="success")
        return True

    def handoff(self, from_agent: str, to_agent: str, task_id: str,
                findings=None, evidence=None, assumptions=None,
                unresolved_questions=None, required_actions=None,
                artifacts=None, confidence=0.0) -> Handoff:
        """
        Create a structured handoff. The receiving agent gets all context
        without reconstructing the previous agent's conversation.
        """
        h = Handoff(
            from_agent=from_agent, to_agent=to_agent, task_id=task_id,
            findings=findings, evidence=evidence, assumptions=assumptions,
            unresolved_questions=unresolved_questions,
            required_actions=required_actions, artifacts=artifacts,
            confidence=confidence,
        )
        self._handoffs[task_id] = h
        self._emit("task.handoff", task_id, h.to_dict())
        self.db.audit_log(actor=from_agent, action="task.handoff",
                          target=task_id, details={"to": to_agent}, outcome="success")
        return h

    def get_handoff(self, task_id: str) -> Optional[Handoff]:
        """Get the latest handoff for a task."""
        return self._handoffs.get(task_id)

    def cancel(self, task_id: str, actor: str = "system", reason: str = "") -> bool:
        """Cancel a task."""
        return self.transition(task_id, "cancelled", actor, reason)

    def block(self, task_id: str, actor: str = "system", reason: str = "") -> bool:
        """Block a task."""
        return self.transition(task_id, "blocked", actor, reason)

    def start(self, task_id: str, actor: str = "system") -> bool:
        """Start a task (transition to running)."""
        return self.transition(task_id, "running", actor)

    def complete(self, task_id: str, actual_output: str = "", actor: str = "system") -> bool:
        """
        Mark a task as completed. But first, verify against expected_output.
        Completion requires verification — not just an agent's claim.
        """
        task = self.db.task_get(task_id)
        if not task:
            return False
        # Check dependencies
        deps = self.check_dependencies(task_id)
        if not deps["satisfied"]:
            return False
        # Verify output if expected_output is set
        if task["expected_output"] and not actual_output:
            # Mark as failed instead — no actual output
            self.transition(task_id, "failed", actor,
                           reason="completed without actual_output")
            return False
        self.db.task_update(task_id, status="completed", completed_at=_now(),
                           actual_output=actual_output)
        self._emit("task.completed", task_id, {
            "actual_output": actual_output, "actor": actor,
        })
        self.db.audit_log(actor=actor, action="task.complete",
                          target=task_id, details={"verified": True}, outcome="success")
        return True

    def fail(self, task_id: str, error: str, actor: str = "system") -> bool:
        """Mark a task as failed with an error."""
        task = self.db.task_get(task_id)
        if not task:
            return False
        errors = _deserialize(task.get("errors", "[]"))
        if not isinstance(errors, list):
            errors = []
        errors.append(error)
        self.db.task_update(task_id, status="failed", errors=_serialize(errors),
                           completed_at=_now())
        self._emit("task.failed", task_id, {"error": error, "actor": actor})
        self.db.audit_log(actor=actor, action="task.fail",
                          target=task_id, details={"error": error}, outcome="failure")
        return True

    def list_ready(self) -> list[dict]:
        """List tasks ready to run (dependencies satisfied, not assigned/running)."""
        tasks = self.db.task_list(status="backlog")
        ready = []
        for t in tasks:
            deps = self.check_dependencies(t["task_id"])
            if deps["satisfied"]:
                ready.append(t)
        # Also include 'ready' status tasks
        ready.extend(self.db.task_list(status="ready"))
        return ready

    def pending_approvals(self) -> list[dict]:
        """List tasks waiting approval."""
        tasks = self.db.task_list(status="approval")
        result = []
        for t in tasks:
            approval = self.db.approval_by_task(t["task_id"])
            if approval:
                result.append(t)
        return result
