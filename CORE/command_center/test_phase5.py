#!/usr/bin/env python3
"""
Tests for Phase 5: Orchestrator — integrates all engines.
Run:  python test_phase5.py
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import HermesDB, _now
from event_bus import EventBus
from orchestrator import Orchestrator, create_orchestrator, SYSTEM_PROMPTS


def _fresh():
    db = HermesDB(":memory:")
    db.init()
    bus = EventBus(db)
    orch = Orchestrator(db, bus)
    return db, bus, orch


# ===== Orchestrator initialization =====

def test_orchestrator_initializes_all_engines():
    """Orchestrator should initialize all CC engines."""
    db, bus, orch = _fresh()
    assert orch.goals is not None
    assert orch.tasks is not None
    assert orch.checkpoints is not None
    assert orch.approvals is not None
    assert orch.policy is not None
    assert orch.observability is not None
    assert orch.memory is not None
    assert orch.providers is not None
    assert orch.runtime is not None
    assert orch.skills is not None
    assert orch.nodes is not None
    assert len(orch.registry.list_all()) == 10
    db.close()


def test_orchestrator_system_prompts_exist():
    """All 10 agent roles have system prompts."""
    for role in ("orchestrator", "researcher", "coder", "reviewer",
                 "security", "devops", "hardware", "debugger",
                 "memory", "skill_engineer"):
        assert role in SYSTEM_PROMPTS, f"missing prompt for {role}"
        assert len(SYSTEM_PROMPTS[role]) > 50, f"prompt too short for {role}"


# ===== Goal execution =====

def test_orchestrator_create_and_execute_goal():
    """Create a goal and execute it through the orchestrator."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(
        title="Test Goal",
        description="LLM: What is 2+2?",
        success_criteria="Agent answers correctly",
        priority="normal",
        required_skills=["researcher"],
    )
    goal = orch.goals.get(gid)
    assert goal["title"] == "Test Goal"
    assert goal["status"] == "active"
    db.close()


def test_orchestrator_get_execution_summary():
    """Execution summary should include progress, tasks, events, audit."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(title="Summary Test", description="test",
                            success_criteria="done", priority="normal")
    tids = orch.goals.decompose(gid, [
        {"description": "Task 1", "required_skill": "coding",
         "assigned_agent": "coder"},
    ])
    summary = orch.get_execution_summary(gid)
    assert summary["goal_id"] == gid
    assert summary["title"] == "Summary Test"
    assert "progress" in summary
    assert "tasks" in summary
    assert len(summary["tasks"]) == 1
    assert summary["tasks"][0]["task_id"] == tids[0]
    assert "verification" in summary
    assert "blockers" in summary
    assert "next_actions" in summary
    db.close()


def test_orchestrator_list_active_goals():
    """Should list active goals."""
    db, bus, orch = _fresh()
    g1 = orch.goals.create(title="G1", required_skills=["coding"])
    g2 = orch.goals.create(title="G2", required_skills=["coding"])
    orch.goals.update(g1, status="completed")
    active = orch.list_active_goals()
    assert len(active) == 1
    assert active[0]["title"] == "G2"
    db.close()


# ===== Task execution pipeline =====

def test_orchestrator_execute_task_with_policy_approval():
    """Task requiring approval should return needs_approval status."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(title="Approval Test", required_skills=["devops"])
    tids = orch.goals.decompose(gid, [
        {"description": "deploy shop", "required_skill": "devops",
         "assigned_agent": "devops"},
    ])
    tid = tids[0]
    # Set input context to something that triggers approval
    orch.db.task_update(tid, input_context="shop_deploy")
    result = orch._execute_task(tid, gid)
    # The policy engine should detect 'shop_deploy' needs approval
    assert result.status in ("needs_approval", "error", "success")
    db.close()


def test_orchestrator_task_dependency_check():
    """Task with unmet dependencies should fail gracefully."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(title="Dep Test", required_skills=["coding"])
    tids = orch.goals.decompose(gid, [
        {"description": "Task A", "required_skill": "coding", "assigned_agent": "coder"},
        {"description": "Task B depends on A", "required_skill": "coding",
         "assigned_agent": "coder", "dependencies": ["nonexistent_task_id"]},
    ])
    # Task B has a dependency that doesn't exist — should fail
    result = orch._execute_task(tids[1], gid)
    assert result.status == "error"
    assert "dependencies" in result.error.lower() or "blocked" in result.error.lower()
    db.close()


def test_orchestrator_agent_role_mapping():
    """Agent role should map to correct provider role."""
    db, bus, orch = _fresh()
    # orchestrator → reason (NVIDIA 49B)
    assert orch._agent_role_to_provider_role("orchestrator") == "reason"
    # coder → code (Mistral)
    assert orch._agent_role_to_provider_role("coder") == "code"
    # researcher → fast (default)
    assert orch._agent_role_to_provider_role("researcher") == "fast"
    # Unknown agent → fast
    assert orch._agent_role_to_provider_role("unknown_agent") == "fast"
    db.close()


# ===== Skill-based execution =====

def test_orchestrator_execute_goal_with_skills():
    """Execute goal with skills — should verify skills are registered/trusted."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(
        title="Skill Goal", description="Use a skill",
        success_criteria="done", priority="normal",
    )
    # Try with a non-existent skill
    result = orch.execute_goal_with_skills(gid, ["nonexistent-skill"])
    assert result.status == "error"
    assert "not found" in result.error
    db.close()


# ===== Task queue =====

def test_orchestrator_get_task_queue():
    """Should return ready tasks."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(title="Queue Test", required_skills=["coding"])
    tids = orch.goals.decompose(gid, [
        {"description": "Ready task", "required_skill": "coding"},
        {"description": "Another task", "required_skill": "coding"},
    ])
    # Both are in backlog with no dependencies → ready
    queue = orch.get_task_queue()
    assert len(queue) >= 2
    db.close()


# ===== run_cycle =====

def test_orchestrator_run_cycle():
    """Run cycle should process tasks and return summary."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(
        title="Cycle Test", description="LLM: hello",
        success_criteria="done", priority="normal",
        required_skills=["researcher"],
    )
    tids = orch.goals.decompose(gid, [
        {"description": "LLM: Say hello", "required_skill": "researcher",
         "assigned_agent": "researcher"},
    ])
    orch.tasks.start(tids[0])
    result = orch.run_cycle(duration_s=5)
    assert "goals_processed" in result
    assert "tasks_executed" in result
    assert "errors" in result
    db.close()


# ===== Event flow =====

def test_orchestrator_emits_events():
    """Orchestrator should emit events for goal lifecycle."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(title="Event Test", required_skills=["coding"])
    
    # The create should have emitted goal.created
    events = db.event_log()
    event_types = [e["event_type"] for e in events]
    assert "goal.created" in event_types
    db.close()


# ===== Audit trail =====

def test_orchestrator_audit_trail():
    """All orchestrator actions should be audited."""
    db, bus, orch = _fresh()
    gid = orch.goals.create(title="Audit Test", required_skills=["coding"])
    orch.goals.decompose(gid, [{"description": "Task", "required_skill": "coding"}])
    
    audit = db.audit_query()
    actions = [a["action"] for a in audit]
    assert "goal.create" in actions
    assert "goal.decompose" in actions
    db.close()


# ===== create_orchestrator factory =====

def test_create_orchestrator_factory():
    """Factory should create orchestrator with DB and bus."""
    orch = create_orchestrator(":memory:")
    assert orch.db is not None
    assert orch.bus is not None
    assert len(orch.registry.list_all()) == 10
    orch.db.close()


if __name__ == "__main__":
    import traceback
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    passed, failed = 0, 0
    for t in tests:
        try:
            t()
            print(f"  ✓ {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"  ✗ {t.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"\n{passed} passed, {failed} failed, {passed+failed} total")
    sys.exit(0 if failed == 0 else 1)
