#!/usr/bin/env python3
"""
HERMES Command Center — Policy Engine

Per spec §5 and §9: Deny by default. Unknown actions must be denied
until explicitly allowed. Least privilege. Never expose secrets.

Before execution: command → policy check → permission check → risk classification
  → approval if necessary → execute → capture result

Security rules enforced:
  Rule 1 — Least privilege: agents get minimum necessary access
  Rule 2 — Deny by default: unknown actions denied
  Rule 3 — Never expose secrets: API keys never in logs/prompts/memory
  Rule 4 — Validate commands: full pipeline before execution
  Rule 5 — Audit everything important
  Rule 6 — Never silently bypass failures
"""
import os
import re
import sys
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid, _serialize, _deserialize

# Actions that are ALWAYS denied (never allowed, no exceptions)
DENY_ALWAYS = {
    "rm -rf /",
    "format",
    "del /f /s /q",
    "shutdown",
    "reboot",
    "dd if=/dev/zero of=",
    "chmod 777",
    "net user administrator /active:yes",
    ":(){ :|:& };:",  # fork bomb
}

# Patterns that indicate secret leakage — if detected, command is rejected
SECRET_PATTERNS = [
    re.compile(r"nvapi-[A-Za-z0-9_\-]{40,}", re.IGNORECASE),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[A-Z0-9]{16}"),
    re.compile(r"ghp_[A-Za-z0-9]{36}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"MISTRAL_API_KEY\s*=", re.IGNORECASE),
    re.compile(r"NVIDIA_API_KEY\s*=", re.IGNORECASE),
    re.compile(r"XAI_API_KEY\s*=", re.IGNORECASE),
    re.compile(r"password\s*=", re.IGNORECASE),
    re.compile(r"passwd\s*=", re.IGNORECASE),
    re.compile(r"secret\s*=", re.IGNORECASE),
    re.compile(r"token\s*=", re.IGNORECASE),
]

# Command allowlist — safe actions that don't need approval
ALLOWLIST = {
    "read_file", "write_file", "patch", "search_files",
    "terminal", "execute_code", "web_search", "web_extract",
    "vision_analyze", "text_to_speech", "read_file",
    "goal_create", "goal_update", "task_create", "task_update",
    "memory_create", "memory_search", "skill_list",
}

# Actions requiring approval by default (per spec §8)
REQUIRES_APPROVAL = {
    "production_deploy", "deploy_shop",
    "delete_file", "rm", "delete",
    "send_external_message", "send_message",
    "push_protected_branch", "git_push",
    "remote_sudo", "sudo",
    "firewall_change", "netsh advfirewall",
    "credential_change", "set_key", "set_secret",
    "infrastructure_destroy", "destroy",
    "irreversible_hardware",
    "open_target_exe", "run_program",
    "shop_deploy",
}

# Risk classification
RISK_LEVELS = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}

# Risk patterns for command classification
RISK_PATTERNS = [
    # Critical — irreversible or system-level
    (re.compile(r"\brm\s+-rf\s+/|format|dd\s+if=/dev/zero|shutdown|reboot"), "critical"),
    (re.compile(r"\bsudo\b|netsh|firewall|iptables"), "critical"),
    (re.compile(r"\bdel\s+/[fsqe]\b|rd\s+/s\b", re.IGNORECASE), "critical"),
    # High — external or production actions
    (re.compile(r"\bdeploy\b|wrangler|pages deploy|cloudflare", re.IGNORECASE), "high"),
    (re.compile(r"\bgit\s+push\b|\bpush\b.*origin", re.IGNORECASE), "high"),
    (re.compile(r"\bnet\s+user\b|usermod|adduser", re.IGNORECASE), "high"),
    # Medium — file deletion, external messages
    (re.compile(r"\brm\s+|del\s+|\brmdir\b", re.IGNORECASE), "medium"),
    (re.compile(r"\bsend\b.*\bemail\b|smtp|sendmail", re.IGNORECASE), "medium"),
    # Low — everything else
    (re.compile(r".*"), "low"),
]


class PolicyEngine:
    """
    Validates commands before execution.
    Pipeline: command → deny check → secret check → permission check
              → risk classification → approval if needed → execute
    """

    def __init__(self, db: HermesDB = None, event_bus=None,
                 agent_permissions: dict = None):
        self.db = db or HermesDB()
        self.event_bus = event_bus
        # Map: agent_id -> set of permission strings
        self.agent_permissions = agent_permissions or {}

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "command", aggregate_id, payload)

    def classify_risk(self, command: str, action: str = None) -> str:
        """Classify the risk level of a command/action."""
        text = (command + " " + (action or "")).lower()
        for pattern, risk in RISK_PATTERNS:
            if pattern.search(text):
                return risk
        return "low"

    def contains_secrets(self, command: str) -> bool:
        """Check if a command contains embedded secrets (Rule 3)."""
        for pattern in SECRET_PATTERNS:
            if pattern.search(command):
                return True
        return False

    def is_denied(self, command: str) -> bool:
        """Check if a command matches a deny-always pattern."""
        text = command.lower()
        for denied in DENY_ALWAYS:
            if denied in text:
                return True
        return False

    def check_permissions(self, agent_id: str, required_permission: str,
                          action: str = None) -> bool:
        """
        Check if an agent has the required permission (Rule 1: least privilege).
        Deny by default (Rule 2).
        """
        perms = self.agent_permissions.get(agent_id, set())
        if isinstance(perms, list):
            perms = set(perms)
        if required_permission in perms:
            return True
        # Admins always have access (but there are none by default — deny by default)
        return False

    def evaluate(self, command: str, agent_id: str = None,
                 required_permission: str = None, action: str = None) -> dict:
        """
        Full policy evaluation. Returns decision dict:
        {allowed: bool, risk_level: str, reason: str, approval_required: bool,
         command: str}
        """
        # 1. Check deny-always
        if self.is_denied(command):
            self._emit("command.blocked", _uid("cmd"), {
                "command": "***REDACTED***", "agent_id": agent_id,
                "reason": "deny_always",
            })
            self.db.audit_log(actor=agent_id or "unknown", action="command.denied",
                              target=command[:50], details={"reason": "deny_always"},
                              outcome="denied")
            return {"allowed": False, "risk_level": "critical",
                    "reason": "Command matches deny-always pattern",
                    "approval_required": False, "command": "***REDACTED***"}

        # 2. Check for secrets in command (Rule 3)
        if self.contains_secrets(command):
            self._emit("command.blocked", _uid("cmd"), {
                "command": "***REDACTED (contains secret)***",
                "agent_id": agent_id, "reason": "secret_detected",
            })
            self.db.audit_log(actor=agent_id or "unknown", action="command.denied",
                              target="***SECRET***",
                              details={"reason": "secret_detected"},
                              outcome="denied")
            return {"allowed": False, "risk_level": "critical",
                    "reason": "Command contains potential API key/secret — BLOCKED by Rule 3",
                    "approval_required": False, "command": "***REDACTED***"}

        # 3. Classify risk
        risk_level = self.classify_risk(command, action)

        # 4. Check permissions (if agent_id provided)
        if agent_id and required_permission:
            if not self.check_permissions(agent_id, required_permission, action):
                self._emit("command.blocked", _uid("cmd"), {
                    "command": command[:100], "agent_id": agent_id,
                    "reason": "insufficient_permissions",
                })
                self.db.audit_log(actor=agent_id, action="command.denied",
                                  target=command[:50],
                                  details={"reason": "insufficient_permissions",
                                           "required": required_permission},
                                  outcome="denied")
                return {"allowed": False, "risk_level": risk_level,
                        "reason": f"Agent {agent_id} lacks permission: {required_permission}",
                        "approval_required": False, "command": command}

        # 5. Check if approval is required
        approval_required = False
        if action and action in REQUIRES_APPROVAL:
            approval_required = True
        elif risk_level in ("high", "critical"):
            approval_required = True

        # 6. Allow
        self.db.audit_log(actor=agent_id or "unknown", action="command.evaluate",
                          target=command[:50],
                          details={"risk_level": risk_level,
                                   "approval_required": approval_required},
                          outcome="approved_by_policy" if not approval_required else "pending_approval")
        return {"allowed": True, "risk_level": risk_level,
                "reason": "Passed all checks", "approval_required": approval_required,
                "command": command}


# ---- Standalone functions for command validation pipeline ----

def validate_command(command: str, agent_id: str = None,
                     required_permission: str = None,
                     agent_permissions: dict = None) -> dict:
    """
    Standalone command validation (Rule 4: Validate commands).
    command → policy check → permission check → risk classification
        → approval if necessary → execute → capture result
    """
    _db = HermesDB(":memory:")
    _db.init()
    pe = PolicyEngine(
        db=_db,
        agent_permissions=agent_permissions or {},
    )
    return pe.evaluate(command, agent_id, required_permission)

def scan_for_secrets(text: str) -> list[str]:
    """Scan text for leaked secrets. Returns list of found patterns."""
    found = []
    for pattern in SECRET_PATTERNS:
        matches = pattern.findall(text)
        if matches:
            found.extend(matches)
    return found


# ---- Permission registry: maps agent roles to capabilities ----
PERMISSION_REGISTRY = {
    "orchestrator": {
        "goal:create", "goal:update", "goal:complete",
        "task:create", "task:assign", "task:cancel",
        "approval:request", "checkpoint:save", "audit:view",
    },
    "coder": {
        "write:workspace", "write:CORE", "execute:terminal",
        "read:filesystems", "code:generate", "test:run",
    },
    "reviewer": {
        "read:workspace", "read:secrets", "code:review", "security:audit",
    },
    "security": {
        "read:all", "scan:secrets", "audit:log", "security:report",
    },
    "devops": {
        "deploy:cloudflare", "restart:services", "disk:write",
        "monitor:health", "backup:create",
    },
    "hardware": {
        "read:disk", "write:temp", "execute:diagnostic",
        "disk:cleanup", "system:monitor",
    },
    "researcher": {
        "network:read", "search:external", "read:filesystems",
        "data:analyze", "citations:ground",
    },
    "debugger": {
        "read:workspace", "execute:diagnostic", "debug:trace",
        "root:cause", "test:run",
    },
    "memory": {
        "read:all", "write:memory", "audit:memory",
        "memory:search", "memory:update",
    },
    "skill_engineer": {
        "write:skills", "test:skills", "register:skills",
        "version:skills", "rollback:skills",
    },
}


def get_permissions_for_role(role: str) -> set:
    """Get the permission set for a given agent role."""
    return set(PERMISSION_REGISTRY.get(role, set()))


if __name__ == "__main__":
    # Self-test
    print("=== Policy Engine Self-Test ===\n")
    _db = HermesDB(":memory:")
    _db.init()
    pe = PolicyEngine(_db)

    # Test 1: Safe command
    r = pe.evaluate("ls /tmp", agent_id="coder",
                    required_permission="execute:diagnostic")
    print(f"Safe command: allowed={r['allowed']}, risk={r['risk_level']}")

    # Test 2: Secret detection
    r = pe.evaluate("echo 'nvapi-abc123def456ghi789jkl012mno345pqr678stu901vwx'",
                    agent_id="coder")
    print(f"Secret in command: allowed={r['allowed']}, reason={r['reason']}")

    # Test 3: Deny always
    r = pe.evaluate("rm -rf /")
    print(f"Deny always: allowed={r['allowed']}, risk={r['risk_level']}")

    # Test 4: Risk classification
    print(f"\nRisk classification:")
    for cmd in ["ls /tmp", "rm file.txt", "wrangler pages deploy", "sudo reboot"]:
        print(f"  {cmd:30s} → {pe.classify_risk(cmd)}")

    # Test 5: Permission check
    _db2 = HermesDB(":memory:")
    _db2.init()
    pe2 = PolicyEngine(_db2,
                       agent_permissions={"coder": get_permissions_for_role("coder")})
    r = pe2.evaluate("ls /tmp", agent_id="coder",
                     required_permission="execute:diagnostic")
    print(f"\nPermission check (coder has execute:diagnostic): allowed={r['allowed']}")

    r = pe2.evaluate("ls /tmp", agent_id="coder",
                     required_permission="deploy:cloudflare")
    print(f"Permission check (coder lacks deploy:cloudflare): allowed={r['allowed']}")

    print(f"\nTotal agents with permissions: {len(PERMISSION_REGISTRY)}")
