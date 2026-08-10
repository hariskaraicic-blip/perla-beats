#!/usr/bin/env python3
"""
HERMES Command Center — Orchestrator

Per spec §5: The Orchestrator is the brain that ties all engines together
into an autonomous agent loop. It:

  Goal → decompose → Task → assign agent → policy check →
  spawn worker → provider routing → LLM call → tool execution →
  checkpoint → evaluate result → verify completion →
  memory record → audit log → loop

Key principles:
  - Never switch providers if it violates task requirements or privacy constraints
  - Every action is attributed: user, agent, task, goal, timestamp, command, result
  - Approval required for high-risk actions
  - Checkpoints saved before every provider/tool call
  - Crash recovery: restore from checkpoint and retry
"""
import os
import sys
import time
import threading
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import HermesDB, _now, _uid
from event_bus import EventBus
from agents import AgentRegistry
from goals import GoalEngine
from tasks import TaskEngine
from checkpoints import CheckpointManager
from approvals import ApprovalEngine
from policy import PolicyEngine
from observability import Observability
from memory import MemoryEngine
from providers import ProviderManager
from runtime import AgentRuntime
from skills import SkillManager
from nodes import NodeManager

# System prompts for each agent role
SYSTEM_PROMPTS = {
    "orchestrator": (
        "Ti si We Do Core! orchestrator — vrhunski koordinatorski agent. "
        "Analiziraj ciljeve, dekomponuj ih u zadatke, dodeli ispravne agente, "
        "prati napredovanje i donesi akcije. Razlogiranje mora biti jasno i strukturirano. "
        "Nemoj preuzimati direktni rad — delegiraj specijalizovanim agentima. "
        "Svaka korak mora biti proveren i verifikovan."
    ),
    "coder": (
        "Ti si Senior Software Engineer za We Do Core!. Radiš isključivo u Python stdlib "
        "okolinu (http.server, sqlite3, threading). Fokus: implementirati, debugovati, testirati. "
        "TDD pristup (RED → GREEN → REFACTOR). Svaki PR mora imati regression testove."
    ),
    "researcher": (
        "Ti si istraživački analitički agent. Pronalazi i procenjuje izvore, "
        "ekstrahuje ključne informacije, verifikuje činjenice. Koristi web_search i web_extract. "
        "Svaki nalaz mora imati izvor i stepen pouzdanosti."
    ),
    "reviewer": (
        "Ti si kritični recenzent koda. Pronađi buggy, security issue, performance problem. "
        "Redovno izveštavanje o bugovima i kvalitetu. Nemoj biti blagonameran."
    ),
    "security": (
        "Ti si sigurnosni agent. Skeniraj za secret leaks, vulnerabilities, "
        "permission misconfigurations. Deny by default. Svaki potencijalni sigurnosni "
        "problem mora biti izvešten i riešen."
    ),
    "devops": (
        "Ti si DevOps inženjer. Deploy, konfiguracija, monitoring. "
        "Radis sa Cloudflare, Docker, CI/CD. Svaki deploy zahteva approval."
    ),
    "hardware": (
        "Ti si hardverski agent. Monitoriraj disk, RAM, GPU, temperature. "
        "Optimizuj resurse. Nikad ne preteruj sa resource-heavy zadacima."
    ),
    "debugger": (
        "Ti si debugger. Root cause analiza: 4-fazni postupak "
        "(understand → identify → fix → verify). Prati crash logove i "
        "reprodukuje probleme."
    ),
    "memory": (
        "Ti si pamćenje agenta. Menadžuj global, project, agent, task, skill memoriјu. "
        "Search i retrieve na osnovu confidence score-a. Expired memorije markiraj kao stale."
    ),
    "skill_engineer": (
        "Ti si inženjer veština. Kreiraj, testiraj, registruj, rollback-uj veštine. "
        "Svaka veština mora imati testove pre registracije. Prati deprecation."
    ),
}


@dataclass
class ExecutionResult:
    """Result of executing a task by an agent."""
    task_id: str
    agent_id: str
    goal_id: str
    status: str  # success | error | timeout | needs_approval | crashed
    output: str = ""
    error: str = ""
    provider: str = ""
    model: str = ""
    latency: str = ""
    tokens_used: int = 0
    cost: float = 0.0
    artifacts: list = field(default_factory=list)
    memory_refs: list = field(default_factory=list)
    checkpoint_saved: bool = False


class Orchestrator:
    """
    Central orchestrator that coordinates all Command Center engines.
    
    Autonomous agent loop:
      1. Receive goal (from API, event, or direct call)
      2. Decompose into tasks
      3. Assign to capable agents
      4. For each task:
         a. Policy check (deny-by-default)
         b. Checkpoint (save current state)
         c. Spawn worker / route to provider
         d. Execute (LLM call or tool)
         e. Evaluate result
         f. Verify completion
         g. Record memory
         h. Update progress
      5. Verify goal completion
      6. Record final memory + audit
    """

    def __init__(self, db: HermesDB = None, event_bus: EventBus = None):
        self.db = db or HermesDB()
        self.bus = event_bus or EventBus(self.db)
        
        # Initialize all engines
        self.registry = AgentRegistry(self.db)
        self.registry.register_all()
        
        self.goals = GoalEngine(self.db, self.bus)
        self.tasks = TaskEngine(self.db, self.bus)
        self.checkpoints = CheckpointManager(self.db, self.bus)
        self.approvals = ApprovalEngine(self.db, self.bus)
        self.observability = Observability(self.db, self.bus)
        self.memory = MemoryEngine(self.db, self.bus)
        self.skills = SkillManager(self.db, self.bus)
        self.nodes = NodeManager(self.db, self.bus)
        
        # Load agent permissions into policy engine
        from policy import get_permissions_for_role
        agent_perms = {}
        for a in self.registry.list_all():
            agent_perms[a["agent_id"]] = get_permissions_for_role(a["role"])
        self.policy = PolicyEngine(self.db, self.bus, agent_permissions=agent_perms)
        self.providers = ProviderManager(self.db, self.bus)
        self.runtime = AgentRuntime(self.db, self.bus, self.checkpoints, self.tasks)
        
        self._lock = threading.Lock()
        self._active_goals: Dict[str, bool] = {}

    def _emit(self, event_type, aggregate_id, payload):
        return self.bus.emit(event_type, "orchestrator", aggregate_id, payload)

    def execute_goal(self, goal_id: str) -> ExecutionResult:
        """
        Execute a goal autonomously:
        decompose → assign → execute tasks → verify completion.
        """
        goal = self.goals.get(goal_id)
        if not goal:
            return ExecutionResult(
                task_id="", agent_id="orchestrator", goal_id=goal_id,
                status="error", error="goal not found",
            )

        if goal["status"] != "active":
            return ExecutionResult(
                task_id="", agent_id="orchestrator", goal_id=goal_id,
                status="error", error=f"goal not active (status={goal['status']})",
            )

        with self._lock:
            if goal_id in self._active_goals:
                return ExecutionResult(
                    task_id="", agent_id="orchestrator", goal_id=goal_id,
                    status="error", error="goal already being executed",
                )
            self._active_goals[goal_id] = True

        try:
            self._emit("orchestrator.started", goal_id, {"goal_id": goal_id})
            
            # Step 1: Ensure goal is decomposed into tasks
            task_ids = goal.get("tasks", [])
            if not task_ids:
                # Auto-decompose if not already done
                # For now, create a single task for the goal
                task = self.tasks.create(
                    goal_id=goal_id,
                    description=goal.get("description", "Execute goal"),
                    required_skill=goal.get("required_skills", [""])[0] if goal.get("required_skills") else "",
                    assigned_agent="coder",  # default to coder
                )
                task_ids = [task]
                self.goals.update(goal_id, tasks=task_ids)
            
            # Step 2: Execute each task
            for tid in task_ids:
                result = self._execute_task(tid, goal_id)
                if result.status == "needs_approval":
                    # Stop and wait for approval
                    self._emit("orchestrator.awaiting_approval", goal_id, {
                        "task_id": tid, "approval_id": result.error,
                    })
                    break
                if result.status in ("error", "crashed"):
                    # Log the failure and stop
                    self.db.audit_log(
                        actor="orchestrator", action="goal.execute_task_failed",
                        target=goal_id, details={"task_id": tid, "error": result.error[:200]},
                        outcome="failure",
                    )
                    break

            # Step 3: Verify completion
            verification = self.goals.verify_completion(goal_id)
            if verification["verified"]:
                self.goals.update(goal_id, status="completed", progress=100.0, confidence=1.0)
                self.memory.create(
                    content=f"Goal '{goal['title']}' completed successfully. "
                    f"Tasks: {len(task_ids)}. "
                    f"Success criteria verified.",
                    layer="project", confidence=1.0,
                    related_goal=goal_id, created_by="orchestrator",
                    source="goal_completion",
                )
                self._emit("orchestrator.goal_completed", goal_id, {
                    "task_count": len(task_ids),
                })
            else:
                # Update progress
                progress = self.goals.calculate_progress(goal_id)
                blockers = self.goals.identify_blockers(goal_id)
                self._emit("orchestrator.goal_in_progress", goal_id, {
                    "progress": progress, "blockers": blockers,
                })

        finally:
            with self._lock:
                self._active_goals.pop(goal_id, None)

        return ExecutionResult(
            task_id="", agent_id="orchestrator", goal_id=goal_id,
            status="success" if verification["verified"] else "in_progress",
            output=verification["reason"],
        )

    def _execute_task(self, task_id: str, goal_id: str) -> ExecutionResult:
        """
        Execute a single task through the full pipeline:
        policy check → checkpoint → spawn worker → evaluate → verify.
        """
        task = self.db.task_get(task_id)
        if not task:
            return ExecutionResult(task_id=task_id, agent_id="orchestrator",
                                  goal_id=goal_id, status="error",
                                  error="task not found")

        agent_id = task.get("assigned_agent", "coder")
        required_skill = task.get("required_skill", "")

        # Step 1: Policy check
        decision = self.policy.evaluate(
            task.get("input_context", ""), agent_id=agent_id,
            action=required_skill or "execute_task",
        )
        if not decision["allowed"]:
            return ExecutionResult(
                task_id=task_id, agent_id=agent_id, goal_id=goal_id,
                status="error", error=f"policy denied: {decision.get('reason', '')}",
            )

        # Step 2: Check if approval needed
        if decision.get("approval_required") or decision.get("risk_level") in ("high", "critical"):
            aid = self.approvals.request(
                task_id=task_id, agent_id=agent_id,
                action=required_skill or "execute_task",
                command=task.get("input_context", ""),
                risk_level=decision.get("risk_level", "medium"),
            )
            return ExecutionResult(
                task_id=task_id, agent_id=agent_id, goal_id=goal_id,
                status="needs_approval", error=aid,
            )

        # Step 3: Check task dependencies
        deps = self.tasks.check_dependencies(task_id)
        if not deps["satisfied"]:
            return ExecutionResult(
                task_id=task_id, agent_id=agent_id, goal_id=goal_id,
                status="error", error=f"dependencies not satisfied: {deps['blocked_by']}",
            )

        # Step 4: Start the task (transition to running)
        self.tasks.start(task_id)

        # Step 5: Save checkpoint before execution
        self.checkpoints.save(
            task_id=task_id, agent_id=agent_id,
            completed_steps=task.get("errors", "[]"),
            pending_steps=[task.get("expected_output", "")],
            environment={"goal_id": goal_id},
        )

        # Step 6: Spawn worker (actual execution)
        # Determine what to execute — use the provider for LLM tasks,
        # or the runtime for shell tool calls
        input_ctx = task.get("input_context", "")
        if input_ctx.startswith("LLM:") or not input_ctx.startswith(("shell:", "tool:")):
            # Route to LLM via provider
            role = self._agent_role_to_provider_role(agent_id)
            result = self.providers.ask(input_ctx, role=role, max_tokens=2000)
            
            if result["status"] == "success":
                actual_output = result.get("response", "")
                self.tasks.complete(task_id, actual_output)
                return ExecutionResult(
                    task_id=task_id, agent_id=agent_id, goal_id=goal_id,
                    status="success", output=actual_output,
                    provider=result.get("provider", ""),
                    model=result.get("model", ""),
                    latency=result.get("latency", ""),
                    tokens_used=result.get("usage", {}).get("prompt_tokens", 0) + result.get("usage", {}).get("completion_tokens", 0) if isinstance(result.get("usage"), dict) else 0,
                    checkpoint_saved=True,
                )
            else:
                self.tasks.fail(task_id, result.get("error", "unknown error"))
                return ExecutionResult(
                    task_id=task_id, agent_id=agent_id, goal_id=goal_id,
                    status="error", error=result.get("error", "unknown"),
                    provider=result.get("provider", ""),
                    latency=result.get("latency", ""),
                )
        else:
            # Shell tool execution
            cmd = input_ctx.split(":", 1)[1] if ":" in input_ctx else input_ctx
            wid = self.runtime.spawn_worker(
                agent_id=agent_id, task_id=task_id,
                command=["python", "-c", cmd],
                timeout=60,
            )
            result = self.runtime.wait_for_worker(wid)
            
            if result["status"] == "success":
                self.tasks.complete(task_id, result.get("stdout", ""))
                return ExecutionResult(
                    task_id=task_id, agent_id=agent_id, goal_id=goal_id,
                    status="success", output=result.get("stdout", ""),
                    checkpoint_saved=True,
                )
            else:
                self.tasks.fail(task_id, result.get("stderr", result.get("error", "unknown")))
                return ExecutionResult(
                    task_id=task_id, agent_id=agent_id, goal_id=goal_id,
                    status="error", error=result.get("stderr", result.get("error", "unknown")),
                )

    def _agent_role_to_provider_role(self, agent_id: str) -> str:
        """Map agent role to provider routing role."""
        agent = self.registry.get(agent_id)
        if not agent:
            return "fast"
        role = agent["role"]
        # Orchestrator uses reason (NIM 49B)
        if role == "orchestrator":
            return "reason"
        # Coder/reviewer/security use code (Mistral)
        if role in ("coder", "reviewer", "security"):
            return "code"
        # Creative tasks use creative (xAI)
        if role == "skill_engineer":
            return "code"
        # Default to fast (NIM 30B)
        return "fast"

    def get_agent_instructions(self, agent_id: str) -> str:
        """Get the system prompt for an agent."""
        agent = self.registry.get(agent_id)
        if agent:
            return agent.get("system_prompt", "")
        return SYSTEM_PROMPTS.get(agent_id, SYSTEM_PROMPTS["coder"])

    def assign_task(self, task_id: str, agent_id: str) -> bool:
        """Assign a task to an agent."""
        return self.tasks.assign(task_id, agent_id)

    def list_active_goals(self) -> list[dict]:
        """List all active goals."""
        return self.goals.list_active()

    def get_task_queue(self) -> list[dict]:
        """Get the task queue: ready tasks ready for assignment."""
        return self.tasks.list_ready()

    def run_cycle(self, duration_s: int = 30) -> dict:
        """
        Run an autonomous execution cycle.
        For each active goal, execute ready tasks until timeout.
        """
        start = time.time()
        results = {"goals_processed": 0, "tasks_executed": 0, "errors": []}
        
        while time.time() - start < duration_s:
            ready_tasks = self.tasks.list_ready()
            if not ready_tasks:
                # Check for active goals
                active = self.goals.list_active()
                if not active:
                    break
                # Give goals time to decompose
                time.sleep(1)
                continue
            
            for task in ready_tasks:
                if time.time() - start > duration_s:
                    break
                try:
                    result = self._execute_task(task["task_id"], task.get("goal_id", ""))
                    results["tasks_executed"] += 1
                    if result.status in ("error", "crashed"):
                        results["errors"].append({
                            "task_id": result.task_id,
                            "error": result.error,
                        })
                except Exception as e:
                    results["errors"].append({
                        "task_id": task["task_id"],
                        "error": str(e),
                    })
            
            time.sleep(0.5)  # Brief pause between cycles

        return results

    def execute_goal_with_skills(self, goal_id: str, skill_ids: list[str]) -> ExecutionResult:
        """
        Execute a goal using specific skills for tool resolution.
        The agent uses skills from the SkillManager for its tools.
        """
        goal = self.goals.get(goal_id)
        if not goal:
            return ExecutionResult(
                task_id="", agent_id="orchestrator", goal_id=goal_id,
                status="error", error="goal not found",
            )

        # Verify all skills are registered and trusted
        for sid in skill_ids:
            skill = self.skills.get(sid)
            if not skill:
                return ExecutionResult(
                    task_id="", agent_id="orchestrator", goal_id=goal_id,
                    status="error", error=f"skill not found: {sid}",
                )
            if skill.get("status") not in ("tested", "trusted"):
                return ExecutionResult(
                    task_id="", agent_id="orchestrator", goal_id=goal_id,
                    status="error", error=f"skill not tested/trusted: {sid} (status={skill.get('status')})",
                )

        self._emit("orchestrator.skill_execution", goal_id, {
            "skill_ids": skill_ids,
        })

        # Attach skills to goal
        self.goals.update(goal_id, required_skills=skill_ids)
        return self.execute_goal(goal_id)

    def get_execution_summary(self, goal_id: str) -> dict:
        """Get a summary of execution state for a goal."""
        goal = self.goals.get(goal_id)
        if not goal:
            return {"error": "goal not found"}
        
        task_ids = goal.get("tasks", [])
        tasks = [self.db.task_get(tid) for tid in task_ids]
        tasks = [t for t in tasks if t]
        
        progress = self.goals.calculate_progress(goal_id)
        verification = self.goals.verify_completion(goal_id)
        blockers = self.goals.identify_blockers(goal_id)
        next_actions = self.goals.recommend_next_actions(goal_id)
        
        # Get recent events
        events = self.db.event_log(limit=20)
        goal_events = [e for e in events if e.get("aggregate_id") == goal_id]
        
        # Get audit trail
        audit = self.db.audit_query(actor="orchestrator", limit=20)
        
        # Get checkpoints
        checkpoints = self.db.checkpoint_list(goal_id) if hasattr(self.db, 'checkpoint_list') else []
        
        return {
            "goal_id": goal_id,
            "title": goal.get("title"),
            "status": goal.get("status"),
            "progress": progress,
            "confidence": goal.get("confidence", 0),
            "verification": verification,
            "blockers": blockers,
            "next_actions": next_actions,
            "tasks": [
                {"task_id": t["task_id"], "status": t["status"],
                 "assigned_agent": t["assigned_agent"],
                 "attempts": t["attempts"], "errors": _deserialize_errors(t.get("errors"))}
                for t in tasks
            ],
            "recent_events": len(goal_events),
            "audit_entries": len(audit),
        }


def _deserialize_errors(raw):
    """Safely deserialize errors field."""
    from db import _deserialize
    return _deserialize(raw) if raw else []


# Factory function
def create_orchestrator(db_path: str = None) -> Orchestrator:
    """
    Create an Orchestrator instance connected to the real JARVIS database.
    Used by server.py and standalone execution.
    """
    if db_path:
        db = HermesDB(db_path)
    else:
        cc_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)))
        db_path = os.path.join(cc_dir, "hermes_cc.db")
        db = HermesDB(db_path)
    db.init()
    bus = EventBus(db)
    return Orchestrator(db, bus)


if __name__ == "__main__":
    # Self-test
    print("=== Orchestrator Self-Test ===")
    orch = create_orchestrator(":memory:")
    
    # Create a test goal
    gid = orch.goals.create(
        title="Self-Test Goal",
        description="LLM: What is 2+2?",
        success_criteria="Agent answers correctly",
        priority="normal",
        required_skills=["researcher"],
        assigned_agents=["researcher"],
    )
    print(f"Created goal: {gid}")
    
    # Decompose
    tids = orch.goals.decompose(gid, [
        {"description": "LLM: What is 2+2?", "required_skill": "researcher",
         "assigned_agent": "researcher", "expected_output": "4"},
    ])
    print(f"Decomposed: {tids}")
    
    # Get summary
    summary = orch.get_execution_summary(gid)
    print(f"Progress: {summary['progress']}%")
    print(f"Tasks: {len(summary['tasks'])}")
    print(f"Agents: {orch.registry.list_all().__len__()} registered")
    
    print("\n✅ Orchestrator ready")
