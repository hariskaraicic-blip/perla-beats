#!/usr/bin/env python3
"""
HERMES Command Center — Agent Runtime

Manages worker processes: spawn, monitor, health checks, timeouts,
crash detection, and checkpoint-based recovery.

Per spec §4: If an agent crashes:
  CRASH → SAVE ERROR → SAVE CHECKPOINT → MARK INTERRUPTED
  → RESTART WORKER → RESTORE CHECKPOINT → CONTINUE
"""
import os
import sys
import subprocess
import threading
import time
import signal
from datetime import datetime, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid
from checkpoints import CheckpointManager
from tasks import TaskEngine

# Python interpreters available (per AGENTS.md)
PYTHON_INTERPRETERS = {
    "jarvis": r"C:\Users\DT User\AppData\Roaming\uv\python\cpython-3.11.15-windows-x86_64-none\python.exe",
    "core": r"C:\Users\DT User\AppData\Roaming\uv\python\cpython-3.11.15-windows-x86_64-none\python.exe",
    "odysseus": r"C:\Users\DT User\AppData\Local\Python\pythoncore-3.14-64\python.exe",
    "default": sys.executable,
}


class WorkerProcess:
    """Represents a running worker process."""

    def __init__(self, worker_id, agent_id, task_id, pid, process):
        self.worker_id = worker_id
        self.agent_id = agent_id
        self.task_id = task_id
        self.pid = pid
        self.process = process
        self.started_at = time.time()
        self.last_heartbeat = time.time()
        self.timeout = 120  # seconds default
        self.status = "running"

    def is_alive(self) -> bool:
        return self.process.poll() is None

    def elapsed(self) -> float:
        return time.time() - self.started_at

    def heartbeat(self):
        self.last_heartbeat = time.time()


class AgentRuntime:
    """
    Manages agent worker processes with lifecycle management,
    health checks, timeouts, crash detection, and checkpoint recovery.
    """

    def __init__(self, db: HermesDB = None, event_bus=None,
                 checkpoint_mgr: CheckpointManager = None,
                 task_engine: TaskEngine = None):
        self.db = db or HermesDB()
        self.event_bus = event_bus
        self.checkpoint_mgr = checkpoint_mgr or CheckpointManager(self.db, event_bus)
        self.task_engine = task_engine or TaskEngine(self.db, event_bus)
        self._workers: dict[str, WorkerProcess] = {}
        self._lock = threading.Lock()
        self._monitor_thread: Optional[threading.Thread] = None
        self._monitor_running = False

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "run", aggregate_id, payload)

    def spawn_worker(self, agent_id: str, task_id: str, 
                     command: list[str] = None, timeout: int = 120) -> str:
        """
        Spawn a worker process for an agent to execute a task.
        Returns worker_id.
        """
        worker_id = _uid("worker")
        python = PYTHON_INTERPRETERS.get("default", sys.executable)

        # Default command if not provided
        if command is None:
            command = [python, "-c", "print('worker ready')"]

        try:
            proc = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        except Exception as e:
            # Record failed spawn as a checkpoint for recovery
            self.checkpoint_mgr.crash_handler(
                task_id=task_id, agent_id=agent_id,
                error=f"spawn_failed: {e}",
            )
            self._emit("agent.crashed", agent_id, {
                "task_id": task_id, "error": str(e),
            })
            return worker_id

        worker = WorkerProcess(worker_id, agent_id, task_id, proc.pid, proc)
        worker.timeout = timeout

        with self._lock:
            self._workers[worker_id] = worker

        # Create run record
        run_id = self.db.run_create(
            task_id=task_id, agent_id=agent_id,
            provider="", model="",
        )

        self.db.task_update(task_id, status="running",
                           started_at=_now(), updated_at=_now())
        self._emit("agent.started", agent_id, {
            "task_id": task_id, "worker_id": worker_id,
            "pid": proc.pid, "run_id": run_id,
        })
        self.db.audit_log(actor=agent_id, action="agent.spawn",
                          target=task_id, details={"worker_id": worker_id,
                          "pid": proc.pid, "command": command}, outcome="success")

        return worker_id

    def wait_for_worker(self, worker_id: str, timeout: float = None) -> dict:
        """
        Wait for a worker to complete. Returns result dict.
        If timeout is exceeded, terminates and saves checkpoint.
        """
        with self._lock:
            worker = self._workers.get(worker_id)
        if not worker:
            return {"status": "error", "error": "worker not found"}

        effective_timeout = timeout if timeout else worker.timeout
        try:
            stdout, stderr = worker.process.communicate(timeout=effective_timeout)
            exit_code = worker.process.returncode

            if exit_code == 0:
                result = {"status": "success", "stdout": stdout.strip(),
                          "stderr": stderr.strip(), "exit_code": 0}
                self.db.task_update(worker.task_id, status="review",
                                   actual_output=stdout.strip(), updated_at=_now())
            elif exit_code is None:
                # Still running — shouldn't happen after communicate
                result = {"status": "timeout", "error": "process still running"}
            else:
                result = {"status": "error", "stdout": stdout.strip(),
                          "stderr": stderr.strip(), "exit_code": exit_code}
                # Crash: save checkpoint
                self.checkpoint_mgr.crash_handler(
                    task_id=worker.task_id, agent_id=worker.agent_id,
                    error=f"exit_code={exit_code}: {stderr[:200]}",
                )
                self.db.task_update(worker.task_id, status="failed", updated_at=_now())

            self._emit("agent.stopped", worker.agent_id, {
                "task_id": worker.task_id, "worker_id": worker_id,
                "exit_code": exit_code, "status": result["status"],
            })
            self.db.audit_log(actor=worker.agent_id, action="agent.complete",
                              target=worker.task_id,
                              details={"exit_code": exit_code},
                              outcome="success" if exit_code == 0 else "failure")

            with self._lock:
                self._workers.pop(worker_id, None)

            return result

        except subprocess.TimeoutExpired:
            worker.process.kill()
            stdout, stderr = worker.process.communicate()
            result = {"status": "timeout", "error": f"exceeded {effective_timeout}s"}
            self.checkpoint_mgr.crash_handler(
                task_id=worker.task_id, agent_id=worker.agent_id,
                error=f"timeout: {effective_timeout}s exceeded",
            )
            self.db.task_update(worker.task_id, status="failed", updated_at=_now())
            with self._lock:
                self._workers.pop(worker_id, None)
            return result

    def kill_worker(self, worker_id: str) -> bool:
        """Terminate a worker process."""
        with self._lock:
            worker = self._workers.get(worker_id)
        if not worker:
            return False
        try:
            worker.process.terminate()
            worker.process.wait(timeout=5)
        except Exception:
            worker.process.kill()
        self.db.audit_log(actor=worker.agent_id, action="agent.kill",
                          target=worker.task_id, outcome="manual")
        with self._lock:
            self._workers.pop(worker_id, None)
        return True

    def restore_and_retry(self, task_id: str) -> bool:
        """
        Restore a crashed task from checkpoint and mark for retry.
        Returns True if recovery is possible.
        """
        if not self.checkpoint_mgr.can_recover(task_id):
            return False
        ckpt = self.checkpoint_mgr.restore(task_id)
        # Reset task for retry
        self.checkpoint_mgr.clear_failed_to_retry(task_id)
        self._emit("task.handoff", task_id, {
            "from": "crash_recovery", "restored_from_checkpoint": ckpt["checkpoint_id"],
            "completed_steps": ckpt["completed_steps"],
        })
        self.db.audit_log(actor="system", action="task.recover",
                          target=task_id, details={"checkpoint": ckpt["checkpoint_id"]},
                          outcome="success")
        return True

    def list_workers(self) -> list[dict]:
        """List all active workers."""
        with self._lock:
            return [
                {"worker_id": w.worker_id, "agent_id": w.agent_id,
                 "task_id": w.task_id, "pid": w.pid,
                 "elapsed_s": round(w.elapsed(), 1),
                 "status": w.status,
                 "is_alive": w.is_alive()}
                for w in self._workers.values()
            ]

    def start_monitor(self, interval: int = 5):
        """Start background health monitoring thread."""
        if self._monitor_running:
            return
        self._monitor_running = True

        def monitor():
            while self._monitor_running:
                with self._lock:
                    workers = list(self._workers.values())
                now = time.time()
                for w in workers:
                    # Check timeout
                    if now - w.started_at > w.timeout:
                        w.status = "timeout"
                        self.checkpoint_mgr.crash_handler(
                            task_id=w.task_id, agent_id=w.agent_id,
                            error=f"timeout: {w.timeout}s exceeded",
                        )
                        w.process.kill()
                        self.db.task_update(w.task_id, status="failed", updated_at=_now())
                        with self._lock:
                            self._workers.pop(w.worker_id, None)
                    # Check liveness (process died without communicate)
                    elif not w.is_alive() and w.status == "running":
                        w.status = "crashed"
                        self.checkpoint_mgr.crash_handler(
                            task_id=w.task_id, agent_id=w.agent_id,
                            error="process died unexpectedly",
                        )
                        with self._lock:
                            self._workers.pop(w.worker_id, None)
                time.sleep(interval)

        self._monitor_thread = threading.Thread(target=monitor, daemon=True)
        self._monitor_thread.start()

    def stop_monitor(self):
        """Stop the background health monitoring thread."""
        self._monitor_running = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)
