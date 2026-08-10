#!/usr/bin/env python3
"""
HERMES Command Center — Checkpoint & Recovery System

Per spec §10: long-running tasks must be recoverable.
Checkpoints contain: task_state, agent_state, completed_steps, pending_steps,
artifacts, tool_results, important_decisions, environment, errors, timestamp.

Crash flow:
  CRASH → SAVE ERROR → SAVE CHECKPOINT → MARK INTERRUPTED
  → RESTART WORKER → RESTORE CHECKPOINT → CONTINUE
"""
import os
import sys
from datetime import datetime, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _serialize, _deserialize


class CheckpointManager:
    """Manages task checkpoints for crash recovery."""

    def __init__(self, db: HermesDB = None, event_bus=None):
        self.db = db or HermesDB()
        self.event_bus = event_bus

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "checkpoint", aggregate_id, payload)

    def save(self, task_id: str, agent_id: str = None,
             task_state: dict = None, agent_state: dict = None,
             completed_steps: list = None, pending_steps: list = None,
             artifacts: list = None, tool_results: list = None,
             important_decisions: list = None, environment: dict = None,
             errors: list = None) -> str:
        """Save a checkpoint for a task."""
        # Auto-capture current task state if not provided
        if task_state is None:
            task = self.db.task_get(task_id)
            if task:
                task_state = {
                    "status": task["status"],
                    "attempts": task["attempts"],
                    "actual_output": task["actual_output"],
                }
        if agent_state is None:
            agent_state = {}
        if completed_steps is None:
            completed_steps = []
        if pending_steps is None:
            pending_steps = []
        if artifacts is None:
            artifacts = []
        if tool_results is None:
            tool_results = []
        if important_decisions is None:
            important_decisions = []
        if environment is None:
            environment = {}
        if errors is None:
            errors = []

        cid = self.db.checkpoint_save(
            task_id=task_id, agent_id=agent_id,
            task_state=task_state, agent_state=agent_state,
            completed_steps=completed_steps, pending_steps=pending_steps,
            artifacts=artifacts, tool_results=tool_results,
            important_decisions=important_decisions, environment=environment,
            errors=errors,
        )
        self._emit("checkpoint.saved", cid, {
            "task_id": task_id, "agent_id": agent_id,
        })
        return cid

    def restore(self, task_id: str) -> Optional[dict]:
        """
        Restore the latest checkpoint for a task.
        Returns the checkpoint dict, or None if no checkpoint exists.
        """
        ckpt = self.db.checkpoint_latest(task_id)
        if not ckpt:
            return None
        self._emit("checkpoint.restored", ckpt["checkpoint_id"], {
            "task_id": task_id,
        })
        return ckpt

    def list_for_task(self, task_id: str) -> list[dict]:
        """List all checkpoints for a task (summary view)."""
        return self.db.checkpoint_list(task_id)

    def crash_handler(self, task_id: str, agent_id: str, error: str,
                      task_state: dict = None, agent_state: dict = None,
                      completed_steps: list = None, pending_steps: list = None,
                      important_decisions: list = None,
                      artifacts: list = None, tool_results: list = None) -> str:
        """
        Handle an agent crash: SAVE ERROR → SAVE CHECKPOINT → MARK INTERRUPTED.
        Returns the checkpoint_id.
        """
        # Save error to task
        task = self.db.task_get(task_id)
        if task:
            errors = _deserialize(task.get("errors", "[]"))
            if not isinstance(errors, list):
                errors = []
            errors.append(f"CRASH: {error}")
            self.db.task_update(task_id, status="failed", errors=_serialize(errors),
                               completed_at=_now())

        # Save checkpoint
        cid = self.save(
            task_id=task_id, agent_id=agent_id,
            task_state=task_state or {"status": "crashed"},
            agent_state=agent_state or {},
            completed_steps=completed_steps or [],
            pending_steps=pending_steps or [],
            important_decisions=important_decisions or [],
            artifacts=artifacts or [],
            tool_results=tool_results or [],
            errors=[f"CRASH: {error}"] + (errors or []),
        )
        self._emit("agent.crashed", agent_id, {
            "task_id": task_id, "error": error, "checkpoint_id": cid,
        })
        self.db.audit_log(actor=agent_id, action="agent.crash",
                          target=task_id, details={"error": error, "checkpoint": cid},
                          outcome="failure")
        return cid

    def can_recover(self, task_id: str) -> bool:
        """Check if a checkpoint exists to recover from."""
        return self.db.checkpoint_latest(task_id) is not None

    def clear_failed_to_retry(self, task_id: str) -> bool:
        """
        Reset a crashed/failed task to 'ready' state for retry.
        Preserves the checkpoint for audit but clears the error state.
        """
        task = self.db.task_get(task_id)
        if not task:
            return False
        if task["status"] not in ("failed", "running"):
            return False
        # Reset to backlog for re-queueing
        self.db.task_update(task_id, status="backlog", updated_at=_now())
        self._emit("task.retrying", task_id, {
            "from_checkpoint": self.db.checkpoint_list(task_id)[-1]["checkpoint_id"]
            if self.db.checkpoint_list(task_id) else None,
        })
        return True
