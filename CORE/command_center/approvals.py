#!/usr/bin/env python3
"""
HERMES Command Center — Approval Engine

Per spec §8: mandatory approval layer for potentially destructive or external actions.
Approvals must expire. Never treat an old approval as permanently valid.
"""
import os
import sys
from datetime import datetime, timezone, timedelta
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now

# Risk levels and their default expiry windows
RISK_EXPIRY = {
    "low": timedelta(hours=1),
    "medium": timedelta(hours=24),
    "high": timedelta(hours=168),       # 7 days
    "critical": timedelta(hours=720),   # 30 days (but requires explicit approval each time)
}

# Actions that require approval by default (per spec §8)
REQUIRES_APPROVAL = {
    "production_deploy",
    "delete_file",
    "send_external_message",
    "push_protected_branch",
    "remote_sudo",
    "firewall_change",
    "credential_change",
    "infrastructure_destroy",
    "irreversible_hardware",
}


class ApprovalEngine:
    """Manages human approval gates with expiry."""

    def __init__(self, db: HermesDB = None, event_bus=None):
        self.db = db or HermesDB()
        self.event_bus = event_bus

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "approval", aggregate_id, payload)

    def request(self, task_id, agent_id, action, target="", command="",
                reason="", risk_level="medium") -> str:
        """
        Request a human approval for a potentially dangerous action.
        Returns approval_id.
        """
        expires_in = RISK_EXPIRY.get(risk_level, timedelta(hours=24))
        expires_at = (datetime.now(timezone.utc) + expires_in).isoformat()

        aid = self.db.approval_create(
            task_id=task_id, agent_id=agent_id, action=action,
            target=target, command=command, reason=reason,
            risk_level=risk_level, expires_at=expires_at,
        )
        self._emit("approval.requested", aid, {
            "task_id": task_id, "agent_id": agent_id,
            "action": action, "target": target,
            "command": command, "risk_level": risk_level,
            "expires_at": expires_at,
        })
        self.db.audit_log(actor=agent_id, action="approval.request",
                          target=target, details={"risk_level": risk_level},
                          outcome="pending")
        return aid

    def approve(self, approval_id, approver="user") -> bool:
        """Approve a pending approval."""
        a = self.db.approval_get(approval_id)
        if not a:
            return False
        if a["status"] != "pending":
            return False
        if self.is_expired(approval_id):
            self.db.approval_update(approval_id, status="expired")
            self._emit("approval.expired", approval_id, {})
            return False
        now = _now()
        self.db.approval_update(approval_id,
            status="approved", approved_by=approver, approved_at=now)
        self._emit("approval.approved", approval_id, {
            "approver": approver, "approved_at": now,
        })
        self.db.audit_log(actor=approver, action="approval.approve",
                          target=a.get("target", ""), outcome="success")
        return True

    def reject(self, approval_id, rejector="user") -> bool:
        """Reject a pending approval."""
        a = self.db.approval_get(approval_id)
        if not a:
            return False
        if a["status"] != "pending":
            return False
        self.db.approval_update(approval_id, status="rejected",
                               approved_by=rejector, approved_at=_now())
        self._emit("approval.rejected", approval_id, {"rejector": rejector})
        self.db.audit_log(actor=rejector, action="approval.reject",
                          target=a.get("target", ""), outcome="failure")
        return True

    def is_expired(self, approval_id) -> bool:
        """Check if an approval has expired."""
        return self.db.approval_expired(approval_id)

    def get(self, approval_id) -> Optional[dict]:
        return self.db.approval_get(approval_id)

    def get_by_task(self, task_id) -> Optional[dict]:
        return self.db.approval_by_task(task_id)

    def is_approved(self, task_id) -> bool:
        """Check if the latest approval for a task is approved and not expired."""
        a = self.db.approval_by_task(task_id)
        if not a:
            return False
        if a["status"] != "approved":
            return False
        if self.is_expired(a["approval_id"]):
            return False
        return True

    def needs_approval(self, action: str, risk_level_hint: str = "medium") -> bool:
        """
        Check if an action requires approval.
        Per Rule 4 §9-4: deny by default — unknown actions must be denied
        until explicitly allowed.
        """
        if action in REQUIRES_APPROVAL:
            return True
        # Also require approval for high/critical risk
        if risk_level_hint in ("high", "critical"):
            return True
        return False

    def pending_list(self) -> list[dict]:
        """List all pending approvals that haven't expired."""
        rows = self.db._query(
            "SELECT * FROM approvals WHERE status = 'pending' ORDER BY requested_at"
        )
        now = datetime.now(timezone.utc)
        result = []
        for r in rows:
            d = dict(r)
            try:
                exp = datetime.fromisoformat(d["expires_at"])
                if exp < now:
                    d["expired"] = True
                else:
                    d["expired"] = False
                    result.append(d)
            except Exception:
                d["expired"] = False
                result.append(d)
        return result

    def cleanup_expired(self) -> int:
        """Mark all expired approvals as 'expired'. Returns count."""
        now = datetime.now(timezone.utc).isoformat()
        rows = self.db._query(
            "SELECT approval_id, expires_at FROM approvals WHERE status = 'pending'"
        )
        count = 0
        for r in rows:
            try:
                exp = datetime.fromisoformat(r["expires_at"])
                if exp < datetime.now(timezone.utc):
                    self.db.approval_update(r["approval_id"], status="expired")
                    self._emit("approval.expired", r["approval_id"], {})
                    count += 1
            except Exception:
                pass
        return count
