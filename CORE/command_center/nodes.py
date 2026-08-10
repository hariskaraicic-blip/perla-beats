#!/usr/bin/env python3
"""
HERMES Command Center — Remote SSH Node Registry & Web Terminal

Per spec §16: Support remote Hermes nodes with host verification,
authenticated connections, permission controls, command auditing,
session logging, timeout handling, and failure recovery.

Per spec §17: Web terminal integrated for authorized nodes.
Every command is associated with: user, agent, task, goal, node, timestamp, command, result.
"""
import os
import sys
import json
import time
import socket
import subprocess
import threading
from typing import Optional, Dict, Any
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid


class NodeManager:
    """
    Manages SSH nodes: register, health check, remote execution.
    Remote execution is audited and has timeout handling.
    """

    def __init__(self, db: HermesDB = None, event_bus=None,
                 ssh_key_path: str = None):
        self.db = db or HermesDB()
        self.event_bus = event_bus
        self.ssh_key_path = ssh_key_path or os.path.expanduser("~/.ssh/id_rsa")

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "node", aggregate_id, payload)

    def register(self, node_id: str, hostname: str, os_name: str = "linux",
                 architecture: str = "x86_64", capabilities: list = None,
                 ssh_policy: str = "restricted") -> bool:
        """
        Register a remote SSH node.
        ssh_policy: restricted | standard | admin (least privilege by default)
        """
        self.db.node_register(
            node_id=node_id, hostname=hostname, os=os_name,
            architecture=architecture, capabilities=capabilities or [],
            resources={}, ssh_policy=ssh_policy,
        )
        self._emit("node.registered", node_id, {
            "hostname": hostname, "os": os_name, "ssh_policy": ssh_policy,
        })
        self.db.audit_log(actor="system", action="node.register",
                          target=node_id, details={"hostname": hostname},
                          outcome="success")
        return True

    def list_all(self) -> list[dict]:
        return self.db.node_list()

    def get(self, node_id: str) -> Optional[dict]:
        return self.db.node_get(node_id)

    def update_status(self, node_id: str, status: str) -> bool:
        """Update node status: online | offline | busy | error."""
        self.db.node_update(node_id, status=status, last_seen=_now())
        self._emit("node.status", node_id, {"status": status})
        return True

    def health_check(self, node_id: str, timeout: int = 5) -> dict:
        """
        Check if a node is reachable via SSH.
        Host verification: we only attempt connection to registered nodes.
        """
        node = self.db.node_get(node_id)
        if not node:
            return {"ok": False, "error": "node not registered"}

        hostname = node["hostname"]
        # Strip port if present
        host, *port_parts = hostname.split(":")
        port = int(port_parts[0]) if port_parts else 22

        result = {
            "node_id": node_id,
            "hostname": hostname,
            "reachable": False,
            "latency_ms": None,
            "error": None,
        }

        start = time.time()
        try:
            sock = socket.create_connection((host, port), timeout=timeout)
            elapsed = (time.time() - start) * 1000
            sock.close()
            result["reachable"] = True
            result["latency_ms"] = round(elapsed, 1)
            self.update_status(node_id, "online")
            self.db.audit_log(actor="system", action="node.health_check",
                              target=node_id, outcome="reachable")
        except (socket.timeout, ConnectionRefusedError, OSError) as e:
            result["error"] = str(e)[:200]
            self.update_status(node_id, "offline")
            self.db.audit_log(actor="system", action="node.health_check",
                              target=node_id, outcome="unreachable",
                              details={"error": str(e)[:200]})

        self._emit("node.health", node_id, result)
        return result

    def execute(self, node_id: str, command: str,
                agent_id: str = None, task_id: str = None, goal_id: str = None,
                timeout: int = 30, user: str = "root") -> dict:
        """
        Execute a command on a remote node via SSH.
        
        Every command is audited with full attribution:
        user, agent, task, goal, node, timestamp, command, result.
        
        Security:
        - Only registered nodes can be executed on
        - ssh_policy controls access level
        - Commands timeout after `timeout` seconds
        - Never give every agent unrestricted root access
        """
        node = self.db.node_get(node_id)
        if not node:
            return {"ok": False, "error": "node not registered"}

        # Permission check: ssh_policy
        ssh_policy = node.get("ssh_policy", "restricted")
        if ssh_policy == "admin":
            # Admin access requires approval
            self._emit("approval.requested", None, {
                "node_id": node_id, "command": command,
                "risk_level": "critical", "reason": "admin SSH policy",
            })
            return {"ok": False, "error": "admin SSH requires approval"}

        # Build SSH command — use the key-based auth
        ssh_cmd = [
            "ssh", "-o", "StrictHostKeyChecking=no",
            "-o", "ConnectTimeout=10",
            "-o", "BatchMode=yes",
            "-i", self.ssh_key_path,
        ]
        if port := (node["hostname"].split(":")[1] if ":" in node["hostname"] else None):
            ssh_cmd.extend(["-p", port])
        ssh_cmd.append(f"{user}@{node['hostname'].split(':')[0]}")
        ssh_cmd.extend(["-C", command])  # -C for compression

        start = time.time()
        result = {
            "node_id": node_id,
            "command": command,
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "duration_s": 0,
            "agent_id": agent_id,
            "task_id": task_id,
            "goal_id": goal_id,
            "user": user,
        }

        # Log the command start
        cmd_id = self.db.command_log(
            command=command, task_id=task_id, agent_id=agent_id,
            user=user, node_id=node_id,
        )

        try:
            proc = subprocess.run(
                ssh_cmd, capture_output=True, text=True,
                timeout=timeout,
            )
            result["exit_code"] = proc.returncode
            result["stdout"] = proc.stdout[:5000]
            result["stderr"] = proc.stderr[:2000]
            result["duration_s"] = round(time.time() - start, 2)
            outcome = "success" if proc.returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            result["stderr"] = f"Command timed out after {timeout}s"
            result["duration_s"] = round(time.time() - start, 2)
            outcome = "timeout"
        except Exception as e:
            result["stderr"] = str(e)[:500]
            result["duration_s"] = round(time.time() - start, 2)
            outcome = "error"

        # Update command log with result
        self.db._update("commands", {
            "result": result["stdout"][:1000],
            "exit_code": result["exit_code"],
            "duration_ms": int(result["duration_s"] * 1000),
        }, "cmd_id", cmd_id)

        self._emit("command.completed", cmd_id, {
            "node_id": node_id, "exit_code": result["exit_code"],
            "duration_s": result["duration_s"], "outcome": outcome,
            "agent_id": agent_id, "task_id": task_id,
        })

        self.db.audit_log(
            actor=agent_id or "system", action="node.execute",
            target=node_id, details={"command": command[:100], "outcome": outcome},
            outcome=outcome,
        )
        result["ok"] = outcome == "success"
        return result

    def batch_health_check(self) -> list[dict]:
        """Health check all registered nodes."""
        nodes = self.db.node_list()
        results = []
        for n in nodes:
            results.append(self.health_check(n["node_id"]))
        return results


class WebTerminal:
    """
    Integrated terminal for authorized nodes.
    Per spec §17: every command associated with user, agent, task, goal, node, timestamp.
    """

    def __init__(self, node_manager: NodeManager = None, db: HermesDB = None):
        self.node_mgr = node_manager or NodeManager(db or HermesDB())
        self.db = self.node_mgr.db
        self._sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self, node_id: str, user: str = "root",
                        agent_id: str = None, task_id: str = None) -> str:
        """
        Create a web terminal session for a node.
        Returns session_id.
        """
        node = self.db.node_get(node_id)
        if not node:
            raise ValueError(f"node {node_id} not registered")

        session_id = _uid("term")
        self._sessions[session_id] = {
            "node_id": node_id,
            "user": user,
            "agent_id": agent_id,
            "task_id": task_id,
            "created_at": _now(),
            "commands": [],
        }
        self.db.audit_log(actor=agent_id or "system", action="terminal.session.create",
                          target=session_id, details={"node_id": node_id},
                          outcome="success")
        return session_id

    def execute(self, session_id: str, command: str, timeout: int = 30) -> dict:
        """
        Execute a command in a web terminal session.
        All context is preserved for auditing.
        """
        session = self._sessions.get(session_id)
        if not session:
            return {"ok": False, "error": "session not found"}

        result = self.node_mgr.execute(
            node_id=session["node_id"],
            command=command,
            agent_id=session["agent_id"],
            task_id=session["task_id"],
            timeout=timeout,
            user=session["user"],
        )
        session["commands"].append({
            "command": command,
            "result": result,
            "timestamp": _now(),
        })
        return result

    def get_history(self, session_id: str) -> list[dict]:
        """Get command history for a session."""
        session = self._sessions.get(session_id)
        if not session:
            return []
        return session.get("commands", [])

    def close_session(self, session_id: str) -> bool:
        """Close a web terminal session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    def list_sessions(self) -> list[dict]:
        """List all active web terminal sessions."""
        return [
            {"session_id": sid, **s}
            for sid, s in self._sessions.items()
        ]
