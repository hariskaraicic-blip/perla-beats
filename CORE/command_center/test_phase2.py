#!/usr/bin/env python3
"""
Tests for Phase 2: Task Engine, Checkpoints, Approvals.
Run:  python test_phase2.py
"""
import sys, os, time, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import HermesDB, _now
from event_bus import EventBus
from tasks import TaskEngine, Handoff, KANBAN_STATES, VALID_TRANSITIONS
from checkpoints import CheckpointManager
from approvals import ApprovalEngine, RISK_EXPIRY, REQUIRES_APPROVAL


def _fresh():
    db = HermesDB(":memory:")
    db.init()
    bus = EventBus(db)
    return db, bus


# ===== TaskEngine =====

def test_task_engine_states_and_transitions():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(goal_id=gid, description="Build something",
                    input_context="build X", expected_output="X built")
    t = te.get(tid)
    assert t["status"] == "backlog"
    # Valid transitions
    assert te.start(tid) is True
    t = te.get(tid)
    assert t["status"] == "running"
    assert te.complete(tid, actual_output="X is built") is True
    t = te.get(tid)
    assert t["status"] == "completed"
    assert t["actual_output"] == "X is built"
    db.close()


def test_task_invalid_transition():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1")
    # Can't go from backlog directly to completed
    assert te.transition(tid, "completed") is False
    assert te.get(tid)["status"] == "backlog"
    db.close()


def test_task_complete_requires_output():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1", expected_output="must produce X")
    te.start(tid)
    # Complete without output — should fail
    assert te.complete(tid, actual_output="") is False
    t = te.get(tid)
    assert t["status"] != "completed"
    # Complete with output — succeeds
    assert te.complete(tid, actual_output="X produced") is True
    db.close()


def test_task_dependencies_block():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    t1 = te.create(gid, description="dep1")
    t2 = te.create(gid, description="dep2", dependencies=[t1])
    # Check deps — t1 not done
    deps = te.check_dependencies(t2)
    assert deps["satisfied"] is False
    assert t1 in deps["blocked_by"]
    # Complete t1
    te.start(t1)
    te.complete(t1, actual_output="done")
    # Now t2 deps satisfied
    deps = te.check_dependencies(t2)
    assert deps["satisfied"] is True
    db.close()


def test_task_retry_and_escalation():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1", max_attempts=3)
    te.start(tid)
    te.fail(tid, "first error")
    # Retry
    assert te.retry(tid, reason="transient error") is True
    t = te.get(tid)
    assert t["status"] == "running"
    assert t["attempts"] >= 2
    # Fail again
    te.fail(tid, "second error")
    # Retry should work (attempts < max)
    assert te.retry(tid, reason="another retry") is True
    # Fail again — now attempts >= max_attempts
    te.fail(tid, "third error")
    assert te.retry(tid, reason="should fail") is False  # exceeded max
    # Escalate
    assert te.escalate(tid, to_agent="orchestrator") is True
    t = te.get(tid)
    assert t["assigned_agent"] == "orchestrator"
    db.close()


def test_task_handoff_structured():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1", assigned_agent="researcher")
    h = te.handoff(
        from_agent="researcher", to_agent="coder", task_id=tid,
        findings=["Found 3 market gaps"],
        evidence={"source": "web_scrape", "confidence": 0.9},
        assumptions=["Market data is current"],
        unresolved_questions=["Need pricing data"],
        required_actions=["Implement gap solution"],
        artifacts=["market_research.json"],
        confidence=0.85,
    )
    assert h.from_agent == "researcher"
    assert h.to_agent == "coder"
    assert h.confidence == 0.85
    assert len(h.findings) == 1
    # Receiving agent can retrieve the handoff
    h2 = te.get_handoff(tid)
    assert h2.findings == ["Found 3 market gaps"]
    assert h2.evidence["source"] == "web_scrape"
    db.close()


def test_task_event_emission():
    db, bus = _fresh()
    received = []
    bus.subscribe("task.created", lambda e: received.append(e))
    bus.subscribe("task.running", lambda e: received.append(e))
    bus.subscribe("task.completed", lambda e: received.append(e))
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1")
    te.start(tid)
    te.complete(tid, actual_output="done")
    assert len(received) == 3
    events = [e["event_type"] for e in received]
    assert "task.created" in events
    assert "task.running" in events
    assert "task.completed" in events
    db.close()


def test_task_pending_approvals():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    ae = ApprovalEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="Deploy", approval_required=True)
    te.start(tid)        # backlog → running
    te.complete(tid, actual_output="ready to deploy")  # running → completed
# Then move to review → approval manually via DB
    db.task_update(tid, status="review")
    db.task_update(tid, status="approval")
# Request approval
    aid = ae.request(task_id=tid, agent_id="devops",
                 action="production_deploy", target="cloudflare",
                 command="wrangler deploy", risk_level="high")
    t = te.get(tid)
    assert t["approval_required"] == 1
    pending = te.pending_approvals()
    assert len(pending) == 1
    assert pending[0]["task_id"] == tid
    db.close()


def test_list_ready_tasks():
    db, bus = _fresh()
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    t1 = te.create(gid, description="T1")
    t2 = te.create(gid, description="T2", dependencies=[t1])
    ready = te.list_ready()
    assert len(ready) == 1
    assert ready[0]["task_id"] == t1  # only t1 is ready (t2 blocked by dep)
    db.close()


# ===== CheckpointManager =====

def test_checkpoint_save_restore():
    db, bus = _fresh()
    cm = CheckpointManager(db, bus)
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1")
    te.start(tid)
    cid = cm.save(tid, agent_id="coder",
                  completed_steps=["step1", "step2"],
                  pending_steps=["step3", "step4"],
                  errors=["minor issue"],
                  task_state={"status": "running", "progress": 0.5})
    assert cid is not None
    # Restore
    ckpt = cm.restore(tid)
    assert ckpt is not None
    assert ckpt["task_state"]["status"] == "running"
    assert ckpt["completed_steps"] == ["step1", "step2"]
    assert ckpt["pending_steps"] == ["step3", "step4"]
    assert ckpt["errors"] == ["minor issue"]
    db.close()


def test_checkpoint_crash_handler():
    db, bus = _fresh()
    cm = CheckpointManager(db, bus)
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1")
    te.start(tid)
    # Simulate crash
    cid = cm.crash_handler(
        task_id=tid, agent_id="coder", error="Connection timeout",
        task_state={"status": "crashed"},
        completed_steps=["step1"], pending_steps=["step2"],
        important_decisions=["Use Plan B"],
    )
    assert cid is not None
    # Task should be marked failed
    t = te.get(tid)
    assert t["status"] == "failed"
    # Checkpoint should be restorable
    ckpt = cm.restore(tid)
    assert ckpt is not None
    assert "CRASH: Connection timeout" in ckpt["errors"][0]
    assert ckpt["important_decisions"] == ["Use Plan B"]
    # Can recover
    assert cm.can_recover(tid) is True
    db.close()


def test_checkpoint_recover_flow():
    db, bus = _fresh()
    cm = CheckpointManager(db, bus)
    te = TaskEngine(db, bus)
    gid = db.goal_create(title="G1")
    tid = te.create(gid, description="T1")
    te.start(tid)
    # Save checkpoint
    cm.save(tid, agent_id="coder",
            completed_steps=["analyze", "design"],
            pending_steps=["implement", "test"],
            task_state={"status": "running"})
    # Simulate crash + recovery
    cm.crash_handler(tid, agent_id="coder", error="OOM killed",
                     completed_steps=["analyze", "design"],
                     pending_steps=["implement", "test"])
    assert cm.can_recover(tid) is True
    ckpt = cm.restore(tid)
    assert "analyze" in ckpt["completed_steps"]
    assert "implement" in ckpt["pending_steps"]
    # Reset for retry
    assert cm.clear_failed_to_retry(tid) is True
    t = te.get(tid)
    assert t["status"] == "backlog"
    db.close()


# ===== ApprovalEngine =====

def test_approval_request_and_approve():
    db, bus = _fresh()
    ae = ApprovalEngine(db, bus)
    gid = db.goal_create(title="G1")
    te = TaskEngine(db, bus)
    tid = te.create(gid, description="Deploy")
    aid = ae.request(task_id=tid, agent_id="devops",
                     action="production_deploy", target="prod",
                     command="wrangler deploy", risk_level="high")
    a = ae.get(aid)
    assert a["status"] == "pending"
    assert a["risk_level"] == "high"
    assert ae.is_expired(aid) is False  # just created
    assert ae.approve(aid, approver="user") is True
    a = ae.get(aid)
    assert a["status"] == "approved"
    assert a["approved_by"] == "user"
    assert ae.is_approved(tid) is True
    db.close()


def test_approval_expiry():
    db, bus = _fresh()
    ae = ApprovalEngine(db, bus)
    gid = db.goal_create(title="G1")
    te = TaskEngine(db, bus)
    tid = te.create(gid, description="T1")
    # Create with past expiry
    from datetime import timedelta, datetime, timezone
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    aid = ae.request(task_id=tid, agent_id="coder",
                     action="delete_file", target="/important",
                     risk_level="low", )
    # Manually set to expired
    db.approval_update(aid, expires_at=past)
    assert ae.is_expired(aid) is True
    # Can't approve an expired approval
    assert ae.approve(aid) is False
    a = ae.get(aid)
    assert a["status"] == "expired"  # expired approvals are marked expired
    db.close()


def test_approval_reject():
    db, bus = _fresh()
    ae = ApprovalEngine(db, bus)
    aid = ae.request(task_id="t1", agent_id="a1",
                     action="remote_sudo", target="server1",
                     risk_level="critical")
    assert ae.reject(aid, rejector="user") is True
    a = ae.get(aid)
    assert a["status"] == "rejected"
    db.close()


def test_approval_cleanup_expired():
    db, bus = _fresh()
    ae = ApprovalEngine(db, bus)
    aid = ae.request(task_id="t1", agent_id="a1",
                     action="delete_file", risk_level="low")
    # Expire it
    from datetime import timedelta, datetime, timezone
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    db.approval_update(aid, expires_at=past)
    count = ae.cleanup_expired()
    assert count == 1
    a = ae.get(aid)
    assert a["status"] == "expired"
    db.close()


def test_approval_needs_approval():
    db, bus = _fresh()
    ae = ApprovalEngine(db, bus)
    # High-risk actions always need approval
    assert ae.needs_approval("production_deploy") is True
    assert ae.needs_approval("delete_file") is True
    assert ae.needs_approval("infrastructure_destroy") is True
    # Low-risk actions don't (unless explicitly high risk)
    assert ae.needs_approval("read_file") is False
    # High/critical risk level always needs approval
    assert ae.needs_approval("custom_action", risk_level_hint="high") is True
    db.close()


def test_risk_expiry_mapping():
    from datetime import timedelta
    assert RISK_EXPIRY["low"] == timedelta(hours=1)
    assert RISK_EXPIRY["medium"] == timedelta(hours=24)
    assert RISK_EXPIRY["high"] == timedelta(hours=168)  # 7 days
    assert RISK_EXPIRY["critical"] == timedelta(hours=720)  # 30 days


def test_requires_approval_actions():
    # All actions from spec §8 should be present
    assert "production_deploy" in REQUIRES_APPROVAL
    assert "delete_file" in REQUIRES_APPROVAL
    assert "send_external_message" in REQUIRES_APPROVAL
    assert "push_protected_branch" in REQUIRES_APPROVAL
    assert "remote_sudo" in REQUIRES_APPROVAL
    assert "firewall_change" in REQUIRES_APPROVAL
    assert "credential_change" in REQUIRES_APPROVAL
    assert "infrastructure_destroy" in REQUIRES_APPROVAL
    assert "irreversible_hardware" in REQUIRES_APPROVAL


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
