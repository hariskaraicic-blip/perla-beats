#!/usr/bin/env python3
"""
Tests for EventBus + AgentRegistry + GoalEngine.
Run:  python test_phase1.py
"""
import sys, os, time, json, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import HermesDB, _now
from event_bus import EventBus, EVENT_TYPES
from agents import AgentRegistry, AGENT_PROFILES, bootstrap
from goals import GoalEngine, create_command_center_goal


def _fresh():
    db = HermesDB(":memory:")
    db.init()
    bus = EventBus(db)
    return db, bus


# ===== EventBus =====

def test_event_bus_persists_and_notifies():
    db, bus = _fresh()
    received = []
    bus.subscribe("goal.created", lambda e: received.append(e))
    bus.emit("goal.created", aggregate_type="goal", aggregate_id="g1",
             payload={"title": "Test"})
    assert len(received) == 1
    e = received[0]
    assert e["event_type"] == "goal.created"
    assert e["aggregate_id"] == "g1"
    assert e["payload"]["title"] == "Test"
    assert e["event_id"]  # was persisted
    # Verify it's in DB
    db_events = db.event_log(event_type="goal.created")
    assert len(db_events) == 1
    assert db_events[0]["aggregate_id"] == "g1"
    db.close()


def test_event_bus_wildcard():
    db, bus = _fresh()
    all_events = []
    bus.subscribe("*", lambda e: all_events.append(e))
    bus.emit("goal.created", payload={"x": 1})
    bus.emit("task.started", payload={"y": 2})
    assert len(all_events) == 2
    db.close()


def test_event_bus_unsubscribe():
    db, bus = _fresh()
    received = []
    unsub = bus.subscribe("goal.created", lambda e: received.append(e))
    bus.emit("goal.created", payload={"x": 1})
    assert len(received) == 1
    unsub()
    bus.emit("goal.created", payload={"x": 2})
    assert len(received) == 1, "Handler should not fire after unsubscribe"
    db.close()


def test_event_bus_convenience_methods():
    db, bus = _fresh()
    received = []
    bus.subscribe("goal.created", lambda e: received.append(e))
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Test Goal")
    assert len(received) == 1
    assert "goal.created" in EVENT_TYPES
    db.close()


def test_event_bus_thread_safety():
    db, bus = _fresh()
    received = []
    lock = threading.Lock()
    def handler(e):
        with lock:
            received.append(e)
    bus.subscribe("test.event", handler)
    def emitter(i):
        bus.emit("test.event", payload={"i": i})
    threads = [threading.Thread(target=emitter, args=(i,)) for i in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(received) == 20
    db.close()


# ===== AgentRegistry =====

def test_agent_registry_registers_all_10():
    registry = bootstrap(":memory:")
    agents = registry.list_all()
    assert len(agents) == 10
    expected_roles = {"orchestrator", "researcher", "coder", "reviewer",
                      "security", "devops", "hardware", "debugger",
                      "memory", "skill_engineer"}
    actual_roles = {a["role"] for a in agents}
    assert actual_roles == expected_roles
    # Verify each has required fields
    for a in agents:
        assert a["agent_id"]
        assert a["role"]
        assert a["model"]
        assert a["provider"]
        assert a["system_prompt"]
        assert isinstance(a["skills"], list)
        assert isinstance(a["permissions"], list)
        assert a["workspace"]
    registry.db.close()


def test_agent_registry_has_correct_providers():
    registry = bootstrap(":memory:")
    providers = {a["provider"] for a in registry.list_all()}
    assert "nvidia" in providers
    assert "mistral" in providers
    assert "ollama" in providers
    # hardware uses ollama
    hw = registry.get_by_role("hardware")
    assert hw["provider"] == "ollama"
    assert hw["model"] == "qwen2.5-coder:3b"
    registry.db.close()


def test_agent_registry_can_run_task():
    registry = bootstrap(":memory:")
    assert registry.can_run_task("coder", "test-driven-development") is True
    assert registry.can_run_task("coder", "market_analysis") is False
    registry.db.close()


def test_agent_registry_get_assignable():
    registry = bootstrap(":memory:")
    # All agents start offline
    assignable = registry.get_assignable_agents()
    assert len(assignable) == 10
    # With required skill
    skilful = registry.get_assignable_agents("market_analysis")
    assert len(skilful) == 1
    assert skilful[0]["role"] == "researcher"
    registry.db.close()


# ===== GoalEngine =====

def test_goal_create_pauses_resumes_cancels():
    db, bus = _fresh()
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Test Goal", priority="high")
    g = ge.get(gid)
    assert g["status"] == "active"
    assert g["priority"] == "high"

    # Pause
    ge.pause(gid, reason="waiting on resources")
    g = ge.get(gid)
    assert g["status"] == "paused"

    # Resume
    ge.resume(gid)
    g = ge.get(gid)
    assert g["status"] == "active"

    # Cancel
    ge.cancel(gid, reason="scoped out")
    g = ge.get(gid)
    assert g["status"] == "cancelled"
    db.close()


def test_goal_decompose_and_progress():
    db, bus = _fresh()
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Build Command Center")
    task_ids = ge.decompose(gid, [
        {"assigned_agent": "coder", "required_skill": "python-debugpy",
         "input_context": "Build DB layer", "expected_output": "Working DB module"},
        {"assigned_agent": "coder", "required_skill": "test-driven-development",
         "input_context": "Write tests", "expected_output": "Passing tests",
         "dependencies": [], "approval_required": True},
    ])
    assert len(task_ids) == 2
    # Both should be in backlog
    t1 = db.task_get(task_ids[0])
    t2 = db.task_get(task_ids[1])
    assert t1["status"] == "backlog"
    assert t2["approval_required"] == 1
    # Progress should be 0 (no tasks completed)
    assert ge.calculate_progress(gid) == 0.0
    # Complete one task
    db.task_update(task_ids[0], status="completed", actual_output="Done")
    assert ge.calculate_progress(gid) == 50.0
    # Complete second
    db.task_update(task_ids[1], status="completed", actual_output="Tests pass")
    assert ge.calculate_progress(gid) == 100.0
    db.close()


def test_goal_verify_completion():
    db, bus = _fresh()
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Test", success_criteria="All tasks done")
    tids = ge.decompose(gid, [
        {"input_context": "task 1", "expected_output": "output 1"},
    ])
    # Not complete yet
    result = ge.verify_completion(gid)
    assert result["verified"] is False

    # Complete with output
    db.task_update(tids[0], status="completed", actual_output="output 1")
    result = ge.verify_completion(gid)
    assert result["verified"] is True
    assert result["confidence"] == 1.0
    db.close()


def test_goal_verify_not_complete_without_output():
    db, bus = _fresh()
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Test", success_criteria="All tasks done")
    tids = ge.decompose(gid, [
        {"input_context": "task 1", "expected_output": "output 1"},
    ])
    # Mark completed but no actual_output
    db.task_update(tids[0], status="completed", actual_output="")
    result = ge.verify_completion(gid)
    assert result["verified"] is False
    assert "no actual_output" in result["reason"]
    db.close()


def test_goal_identify_blockers():
    db, bus = _fresh()
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Test")
    tids = ge.decompose(gid, [
        {"input_context": "task 1", "expected_output": "out 1"},
        {"input_context": "task 2", "expected_output": "out 2"},
    ])
    # Mark second as blocked
    db.task_update(tids[1], status="blocked")
    blockers = ge.identify_blockers(gid)
    assert len(blockers) == 1
    assert blockers[0]["task_id"] == tids[1]
    assert blockers[0]["status"] == "blocked"
    db.close()


def test_goal_recommend_next_actions():
    db, bus = _fresh()
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Test")
    tids = ge.decompose(gid, [
        {"input_context": "task 1", "expected_output": "out 1"},
        {"input_context": "task 2", "expected_output": "out 2"},
    ])
    # First task is in backlog → should recommend starting a ready task
    # But it's 'backlog' not 'ready' — should suggest next steps
    actions = ge.recommend_next_actions(gid)
    assert len(actions) >= 1
    db.close()


def test_goal_audit_trail():
    db, bus = _fresh()
    ge = GoalEngine(db, bus)
    gid = ge.create(title="Test")
    ge.pause(gid)
    ge.resume(gid)
    ge.cancel(gid)
    logs = db.audit_query(action="goal.create")
    assert len(logs) == 1
    logs = db.audit_query(actor="system")
    actions = [l["action"] for l in logs]
    assert "goal.create" in actions
    assert "goal.pause" in actions
    assert "goal.resume" in actions
    assert "goal.cancel" in actions
    db.close()


def test_create_command_center_goal():
    db, bus = _fresh()
    gid = create_command_center_goal(db, bus)
    g = db.goal_get(gid)
    assert g["title"] == "Hermes Command Center — Production Deployment"
    assert g["priority"] == "critical"
    assert "orchestrator" in g["assigned_agents"]
    assert "security" in g["assigned_agents"]
    db.close()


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
