#!/usr/bin/env python3
"""
Tests for HermesDB repository layer.
Run:  python -m pytest CORE/command_center/test_db.py -v
  or: python CORE/command_center/test_db.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from db import HermesDB, _now


def _fresh():
    db = HermesDB(":memory:")
    db.init()
    return db


# ---- Database init ----
def test_init_creates_all_tables():
    db = _fresh()
    stats = db.stats()
    for t in ("goals", "tasks", "agents", "runs", "events", "approvals",
              "artifacts", "memories", "skills", "providers", "models",
              "nodes", "commands", "checkpoints", "costs", "audit_log",
              "schedules", "plugins"):
        assert t in stats, f"Table {t} missing from stats"
        assert stats[t] == 0, f"Table {t} should be empty after init"
    db.close()


# ---- Goals ----
def test_goal_create_and_retrieve():
    db = _fresh()
    gid = db.goal_create(title="Test Goal", description="A goal",
                        success_criteria="Done when tested",
                        required_skills=["coding"], assigned_agents=["agent_1"])
    g = db.goal_get(gid)
    assert g is not None
    assert g["title"] == "Test Goal"
    assert g["description"] == "A goal"
    assert g["success_criteria"] == "Done when tested"
    assert g["required_skills"] == ["coding"]
    assert g["assigned_agents"] == ["agent_1"]
    assert g["status"] == "active"
    assert g["progress"] == 0.0
    assert g["created_at"] is not None
    db.close()


def test_goal_update():
    db = _fresh()
    gid = db.goal_create(title="G1")
    db.goal_update(gid, progress=0.5, confidence=0.8, status="completed")
    g = db.goal_get(gid)
    assert g["progress"] == 0.5
    assert g["confidence"] == 0.8
    assert g["status"] == "completed"
    db.close()


def test_goal_list_filtered_by_status():
    db = _fresh()
    g1 = db.goal_create(title="A", priority="high")
    g2 = db.goal_create(title="B", priority="low")
    db.goal_update(g1, status="completed")
    completed = db.goal_list(status="completed")
    assert len(completed) == 1
    assert completed[0]["title"] == "A"
    db.close()


def test_goal_delete_cascades_tasks():
    db = _fresh()
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    assert db.goal_get(gid) is not None
    db.goal_delete(gid)
    assert db.goal_get(gid) is None
    t = db.task_get(tid)
    assert t is None, "Task should be deleted when goal is deleted"
    db.close()


# ---- Tasks ----
def test_task_create_and_update_status():
    db = _fresh()
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid, assigned_agent="agent_1", max_attempts=5,
                          input_context="test context", approval_required=True)
    t = db.task_get(tid)
    assert t is not None
    assert t["goal_id"] == gid
    assert t["assigned_agent"] == "agent_1"
    assert t["max_attempts"] == 5
    assert t["input_context"] == "test context"
    assert t["approval_required"] == 1
    assert t["status"] == "backlog"
    assert t["attempts"] == 0
    assert t["created_at"] is not None
    db.close()


def test_task_update_fields():
    db = _fresh()
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    db.task_update(tid, status="running", started_at=_now(), actual_output="result here")
    t = db.task_get(tid)
    assert t["status"] == "running"
    assert t["actual_output"] == "result here"
    db.close()


def test_task_list_by_status():
    db = _fresh()
    gid = db.goal_create(title="G1")
    t1 = db.task_create(gid, status="backlog")
    t2 = db.task_create(gid, status="running")
    backlog = db.task_list(status="backlog")
    running = db.task_list(status="running")
    assert len(backlog) == 1
    assert backlog[0]["task_id"] == t1
    assert len(running) == 1
    assert running[0]["task_id"] == t2
    db.close()


def test_task_dependencies_serialized():
    db = _fresh()
    gid = db.goal_create(title="G1")
    t1 = db.task_create(gid, status="backlog")
    t2 = db.task_create(gid, status="ready", dependencies=[t1])
    t = db.task_get(t2)
    assert t["dependencies"] == [t1]
    db.close()


# ---- Agents ----
def test_agent_register_and_retrieve():
    db = _fresh()
    aid = db.agent_register(agent_id="agent_01", role="coder",
                            skills=["python", "testing"],
                            provider="mistral", model="mistral-large-latest",
                            permissions=["write_files"], max_concurrency=2)
    a = db.agent_get(aid)
    assert a is not None
    assert a["agent_id"] == "agent_01"
    assert a["role"] == "coder"
    assert a["skills"] == ["python", "testing"]
    assert a["provider"] == "mistral"
    assert a["model"] == "mistral-large-latest"
    assert a["permissions"] == ["write_files"]
    assert a["max_concurrency"] == 2
    assert a["status"] == "offline"
    db.close()


def test_agent_update_status():
    db = _fresh()
    aid = db.agent_register(agent_id="agent_01", role="coder")
    db.agent_update(aid, status="active", updated_at=_now())
    a = db.agent_get(aid)
    assert a["status"] == "active"
    db.close()


def test_agent_list():
    db = _fresh()
    db.agent_register(agent_id="a1", role="coder")
    db.agent_register(agent_id="a2", role="researcher")
    agents = db.agent_list()
    assert len(agents) == 2
    roles = [a["role"] for a in agents]
    assert "coder" in roles
    assert "researcher" in roles
    db.close()


# ---- Runs ----
def test_run_create_and_update():
    db = _fresh()
    rid = db.run_create(goal_id="g1", task_id="t1", agent_id="a1",
                        provider="nim", model="nemotron-49b")
    r = db.run_get(rid)
    assert r["run_id"] == rid
    assert r["goal_id"] == "g1"
    assert r["task_id"] == "t1"
    assert r["status"] == "pending"
    assert r["started_at"] is not None
    db.run_update(rid, status="completed", completed_at=_now(),
                  input_tokens=100, output_tokens=50, estimated_cost=0.05)
    r = db.run_get(rid)
    assert r["status"] == "completed"
    assert r["input_tokens"] == 100
    assert r["output_tokens"] == 50
    assert r["estimated_cost"] == 0.05
    db.close()


# ---- Events ----
def test_event_emit_and_log():
    db = _fresh()
    eid = db.event_emit("task.created", aggregate_type="task", aggregate_id="t1",
                        payload={"priority": "high"})
    events = db.event_log(event_type="task.created")
    assert len(events) == 1
    e = events[0]
    assert e["event_type"] == "task.created"
    assert e["aggregate_id"] == "t1"
    assert e["payload"]["priority"] == "high"
    db.close()


# ---- Approvals ----
def test_approval_create_and_expiry():
    db = _fresh()
    from datetime import timedelta, datetime, timezone
    future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    aid = db.approval_create(task_id="t1", agent_id="a1", action="deploy",
                             target="production", command="wrangler deploy",
                             risk_level="high", expires_at=future)
    a = db.approval_get(aid)
    assert a["status"] == "pending"
    assert a["risk_level"] == "high"
    assert not db.approval_expired(aid)
    db.approval_update(aid, status="approved", approved_by="user", approved_at=_now())
    a = db.approval_get(aid)
    assert a["status"] == "approved"
    db.close()


def test_approval_expired():
    db = _fresh()
    from datetime import timedelta, datetime, timezone
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    aid = db.approval_create(task_id="t1", agent_id="a1", action="deploy",
                             expires_at=past)
    assert db.approval_expired(aid)
    db.close()


def test_approval_by_task():
    db = _fresh()
    aid = db.approval_create(task_id="t1", agent_id="a1", action="test")
    a = db.approval_by_task("t1")
    assert a is not None
    assert a["approval_id"] == aid
    db.close()


# ---- Checkpoints ----
def test_checkpoint_save_and_restore():
    db = _fresh()
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    cid = db.checkpoint_save(tid, agent_id="a1",
                             task_state={"status": "running"},
                             completed_steps=["step1"],
                             pending_steps=["step2", "step3"],
                             important_decisions=["decide_X"],
                             errors=["minor error"])
    ckpt = db.checkpoint_latest(tid)
    assert ckpt is not None
    assert ckpt["task_state"]["status"] == "running"
    assert ckpt["completed_steps"] == ["step1"]
    assert ckpt["pending_steps"] == ["step2", "step3"]
    assert ckpt["important_decisions"] == ["decide_X"]
    assert ckpt["errors"] == ["minor error"]
    db.close()


def test_checkpoint_latest_returns_most_recent():
    db = _fresh()
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    db.checkpoint_save(tid, agent_id="a1", task_state={"step": 1})
    db.checkpoint_save(tid, agent_id="a1", task_state={"step": 2})
    ckpt = db.checkpoint_latest(tid)
    assert ckpt["task_state"]["step"] == 2
    db.close()


# ---- Costs ----
def test_cost_record_and_total():
    db = _fresh()
    rid = db.run_create()
    db.cost_record(rid, provider="nim", model="nemotron-49b",
                   input_tokens=1000, output_tokens=500, estimated_cost=0.025)
    db.cost_record(rid, provider="mistral", model="mistral-large",
                   input_tokens=2000, output_tokens=1000, estimated_cost=0.045)
    total = db.cost_total()
    assert total["input_tokens"] == 3000
    assert total["output_tokens"] == 1500
    assert total["total_cost"] == 0.07
    assert total["requests"] == 2
    db.close()


# ---- Audit ----
def test_audit_log_and_query():
    db = _fresh()
    db.audit_log(actor="user", action="goal.create", target="goal_1",
                 details={"title": "Deploy shop"}, outcome="success")
    db.audit_log(actor="agent_1", action="command.execute", target="/api/deploy",
                 outcome="success")
    logs = db.audit_query(action="goal.create")
    assert len(logs) == 1
    assert logs[0]["actor"] == "user"
    logs = db.audit_query(actor="agent_1")
    assert len(logs) == 1
    db.close()


# ---- Memories ----
def test_memory_create_and_search():
    db = _fresh()
    mid = db.memory_create(content="Important finding about NIM latency",
                           layer="project", source="research_task",
                           created_by="agent_1", confidence=0.9,
                           related_goal="goal_1", provenance={"task_id": "t1"})
    m = db.memory_get(mid)
    assert m["content"] == "Important finding about NIM latency"
    assert m["layer"] == "project"
    assert m["confidence"] == 0.9
    assert m["provenance"]["task_id"] == "t1"
    results = db.memory_search(layer="project", min_confidence=0.8)
    assert len(results) == 1
    assert results[0]["content"] == "Important finding about NIM latency"
    db.memory_update(mid, confidence=0.95, last_verified=_now())
    m = db.memory_get(mid)
    assert m["confidence"] == 0.95
    db.close()


# ---- Providers ----
def test_provider_upsert_and_list():
    db = _fresh()
    db.provider_upsert("nvidia", "nim", "https://integrate.api.nvidia.com/v1",
                       "NVIDIA_API_KEY", priority=3)
    db.provider_upsert("mistral", "mistral", "https://api.mistral.ai/v1",
                       "MISTRAL_API_KEY", priority=2)
    db.provider_upsert("disabled_one", "ollama", "http://localhost:11434",
                       "OLLAMA_KEY", priority=1, enabled=False)
    all_p = db.provider_list(enabled_only=False)
    assert len(all_p) == 3
    enabled = db.provider_list(enabled_only=True)
    assert len(enabled) == 2
    assert enabled[0]["name"] == "nvidia"  # highest priority
    db.close()


# ---- Schedules ----
def test_schedule_create_and_list():
    db = _fresh()
    sid = db.schedule_create("daily_status", "*/300 * * * *", {"cmd": "core.py status"})
    schedules = db.schedule_list()
    assert len(schedules) == 1
    assert schedules[0]["name"] == "daily_status"
    assert schedules[0]["payload"]["cmd"] == "core.py status"
    db.schedule_update(sid, enabled=False)
    disabled = db.schedule_list(enabled_only=True)
    assert len(disabled) == 0
    db.close()


# ---- Plugins ----
def test_plugin_register_and_list():
    db = _fresh()
    pid = db.plugin_register("test_plugin", "1.0.0",
                             backend_routes=["/api/test"],
                             frontend_tabs=["Test Tab"],
                             skills=["testing"],
                             permissions=["read:status"])
    plugins = db.plugin_list()
    assert len(plugins) == 1
    assert plugins[0]["name"] == "test_plugin"
    assert plugins[0]["enabled"] == 1
    db.close()


# ---- Statistics ----
def test_stats_counts():
    db = _fresh()
    gid = db.goal_create(title="G1")
    db.task_create(gid)
    db.agent_register(agent_id="a1", role="coder")
    db.event_emit("goal.created")
    stats = db.stats()
    assert stats["goals"] == 1
    assert stats["tasks"] == 1
    assert stats["agents"] == 1
    assert stats["events"] == 1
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
