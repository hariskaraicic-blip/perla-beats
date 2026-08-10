#!/usr/bin/env python3
"""
Tests for Phase 4: Policy Engine, Observability, Memory.
Run:  python test_phase4.py
"""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import HermesDB, _now
from event_bus import EventBus
from policy import (PolicyEngine, validate_command, scan_for_secrets,
                    get_permissions_for_role,
                    DENY_ALWAYS, REQUIRES_APPROVAL, RISK_PATTERNS)
from observability import Observability
from memory import MemoryEngine, MEMORY_LAYERS, CONFIDENCE_LEVELS


def _fresh():
    db = HermesDB(":memory:")
    db.init()
    bus = EventBus(db)
    return db, bus


# ===== PolicyEngine =====

def test_policy_deny_by_default():
    """Unknown actions must be denied until explicitly allowed (Rule 2)."""
    db, bus = _fresh()
    pe = PolicyEngine(db)
    # A safe command with no permission requirement is allowed
    r = pe.evaluate("ls /tmp")
    assert r["allowed"] is True
    # But requiring a permission that doesn't exist → denied
    r = pe.evaluate("ls /tmp", agent_id="unknown_agent",
                    required_permission="write:all")
    assert r["allowed"] is False
    db.close()


def test_policy_deny_always():
    """Test deny-always patterns."""
    db, bus = _fresh()
    pe = PolicyEngine(db)
    for cmd in ["rm -rf /", "shutdown", "format c:", "dd if=/dev/zero of=/dev/sda"]:
        r = pe.evaluate(cmd)
        assert r["allowed"] is False
        assert r["risk_level"] == "critical"
    db.close()


def test_policy_secret_detection():
    """Rule 3: never expose secrets."""
    db, bus = _fresh()
    pe = PolicyEngine(db)
    # API key patterns
    r = pe.evaluate("echo nvapi-abcdefghijklmnopqrstuvwxyz123456789012345678")
    assert r["allowed"] is False
    assert "secret" in r["reason"].lower()
    # The command in the result should be redacted
    assert "nvapi-" not in r["command"]
    db.close()


def test_policy_risk_classification():
    db, bus = _fresh()
    pe = PolicyEngine(db)
    assert pe.classify_risk("ls /tmp") == "low"
    assert pe.classify_risk("rm file.txt") == "medium"
    assert pe.classify_risk("wrangler pages deploy") == "high"
    assert pe.classify_risk("sudo reboot") == "critical"
    db.close()


def test_policy_approval_required():
    """High/critical actions require approval."""
    db, bus = _fresh()
    pe = PolicyEngine(db)
    r = pe.evaluate("wrangler pages deploy", action="production_deploy")
    assert r["approval_required"] is True
    r = pe.evaluate("ls /tmp", action="read_file")
    assert r["approval_required"] is False
    db.close()


def test_policy_permission_check():
    """Rule 1: least privilege — agents only get needed permissions."""
    db, bus = _fresh()
    perms = {"coder": get_permissions_for_role("coder")}
    pe = PolicyEngine(db, agent_permissions=perms)
    # coder can execute terminal
    r = pe.evaluate("ls /tmp", agent_id="coder",
                    required_permission="execute:terminal")
    assert r["allowed"] is True
    # coder cannot sudo
    r = pe.evaluate("sudo reboot", agent_id="coder",
                    required_permission="execute:terminal")
    assert r["allowed"] is False
    # Unknown agent has no permissions by default
    r = pe.evaluate("ls /tmp", agent_id="unknown",
                    required_permission="execute:terminal")
    assert r["allowed"] is False
    db.close()


def test_policy_permission_registry():
    """All 10 agent roles have permission sets."""
    for role in ("orchestrator", "researcher", "coder", "reviewer",
                 "security", "devops", "hardware", "debugger",
                 "memory", "skill_engineer"):
        perms = get_permissions_for_role(role)
        assert len(perms) > 0, f"Role {role} has no permissions"
    # Security has scan:secrets
    assert "scan:secrets" in get_permissions_for_role("security")
    # Coder has write:workspace
    assert "write:workspace" in get_permissions_for_role("coder")
    db = HermesDB(":memory:"); db.init(); db.close()


def test_policy_scan_for_secrets():
    text = "My key is nvapi-abcdefghijklmnopqrstuvwxyz123456789012345678 and sk-12345678901234567890abcdef"
    found = scan_for_secrets(text)
    assert len(found) >= 2  # at least nvapi and sk- patterns


def test_policy_audit_all_decisions():
    """Rule 5: audit everything important."""
    db, bus = _fresh()
    pe = PolicyEngine(db)
    pe.evaluate("ls /tmp")
    pe.evaluate("rm -rf /")
    logs = db.audit_query(action="command.evaluate")
    assert len(logs) >= 1
    denied = db.audit_query(outcome="denied")
    assert len(denied) >= 1
    db.close()


# ===== Observability =====

def test_observability_record_llm_request():
    db, bus = _fresh()
    obs = Observability(db, bus)
    rid = obs.record_llm_request(
        provider="nvidia", model="nemotron-49b",
        input_tokens=1000, output_tokens=500,
        latency=9.6, estimated_cost=0.0,
        agent_id="researcher", task_id="task_1",
    )
    assert rid is not None
    run = db.run_get(rid)
    assert run["provider"] == "nvidia"
    assert run["model"] == "nemotron-49b"
    assert run["input_tokens"] == 1000
    assert run["output_tokens"] == 500
    assert run["estimated_cost"] == 0.0
    assert run["status"] == "completed"
    db.close()


def test_observability_cost_tracking():
    db, bus = _fresh()
    obs = Observability(db, bus)
    obs.record_llm_request("mistral", "mistral-large", 2000, 1000, 2.0, 0.01)
    obs.record_llm_request("nvidia", "nemotron-30b", 500, 250, 0.6, 0.0)
    usage = obs.get_token_usage()
    assert usage["input_tokens"] == 2500
    assert usage["output_tokens"] == 1250
    assert usage["total_cost"] == 0.01
    assert usage["requests"] == 2
    db.close()


def test_observability_provider_stats():
    db, bus = _fresh()
    obs = Observability(db, bus)
    obs.record_llm_request("nvidia", "nemotron-49b", 1000, 500, 9.6, 0.0)
    obs.record_llm_request("nvidia", "nemotron-49b", 2000, 800, 9.6, 0.0)
    obs.record_llm_request("mistral", "mistral-large", 500, 300, 2.0, 0.01)
    stats = obs.get_provider_stats()
    assert len(stats) == 2
    # nvidia should have 2 requests, mistral 1
    nvidia = [s for s in stats if s["provider"] == "nvidia"][0]
    assert nvidia["requests"] == 2
    assert nvidia["in_tokens"] == 3000
    mistral = [s for s in stats if s["provider"] == "mistral"][0]
    assert mistral["requests"] == 1
    db.close()


def test_observability_runtime_metrics():
    db, bus = _fresh()
    obs = Observability(db, bus)
    obs.record_llm_request("nvidia", "nemotron-49b", 100, 50, 1.0, 0.0)
    obs.record_error("test_component", "test error")
    obs.record_retry("task_1", "coder", "transient failure")
    metrics = obs.get_runtime_metrics()
    assert metrics["requests"] == 1
    assert metrics["errors"] == 1
    assert metrics["retries"] == 1
    assert metrics["uptime_s"] >= 0
    db.close()


def test_observability_system_health():
    db, bus = _fresh()
    obs = Observability(db, bus)
    health = obs.get_system_health()
    assert "timestamp" in health
    assert "python_version" in health
    assert "database" in health
    assert "providers" in health
    assert "overall" in health
    assert "healthy" in health["database"]
    db.close()


def test_observability_dashboard_snapshot():
    db, bus = _fresh()
    obs = Observability(db, bus)
    # Add some data
    obs.record_llm_request("nvidia", "nemotron-49b", 1000, 500, 9.6, 0.0)
    gid = db.goal_create(title="Test")
    obs.db.task_create(gid, assigned_agent="coder", status="running")
    obs.db.agent_register(agent_id="coder", role="coder",
                         provider="mistral", model="mistral-large-latest")
    obs.db.agent_update("coder", status="active")
    snapshot = obs.get_dashboard_snapshot()
    assert "timestamp" in snapshot
    assert "runtime" in snapshot
    assert "token_usage" in snapshot
    assert "providers" in snapshot
    assert "active_tasks" in snapshot
    assert "active_agents" in snapshot
    assert "pending_approvals" in snapshot
    assert "health" in snapshot
    assert snapshot["token_usage"]["input_tokens"] == 1000
    assert len(snapshot["active_agents"]) == 1
    db.close()


def test_observability_error_tracking():
    db, bus = _fresh()
    obs = Observability(db, bus)
    obs.record_error("api", "connection timeout")
    obs.record_error("db", "query failed")
    metrics = obs.get_runtime_metrics()
    assert metrics["errors"] == 2
    audit = db.audit_query(outcome="error")
    assert len(audit) == 2
    db.close()


# ===== MemoryEngine =====

def test_memory_engine_crud():
    db, bus = _fresh()
    me = MemoryEngine(db, bus)
    mid = me.create(content="NIM latency is 9.6s for 49B model",
                    layer="project", source="research_task",
                    created_by="researcher", confidence=0.9,
                    related_goal="goal_1", provenance={"url": "nvidia.dev"})
    m = me.get(mid)
    assert m is not None
    assert m["content"] == "NIM latency is 9.6s for 49B model"
    assert m["layer"] == "project"
    assert m["confidence"] == 0.9
    assert m["provenance"]["url"] == "nvidia.dev"
    assert m["provenance"]["created_by"] == "researcher"
    db.close()


def test_memory_engine_search_and_filter():
    db, bus = _fresh()
    me = MemoryEngine(db, bus)
    me.create(content="NIM 49B latency 9.6s", layer="project",
              confidence=0.9, related_goal="goal_1")
    me.create(content="Ollama 3B latency 5s", layer="global",
              confidence=0.3, related_goal="goal_1")
    me.create(content="Mistral latency 2s", layer="project",
              confidence=0.85, related_goal="goal_2")
    # Search by layer
    project = me.search(layer="project")
    assert len(project) == 2
    # Search by confidence threshold (verified = confidence >= 0.8)
    verified = me.get_verified(layer="project")
    assert len(verified) == 2  # 0.9 and 0.85 both >= 0.8
    assert any("NIM" in m["content"] for m in verified)
    # Search by goal
    g1 = me.search(related_goal="goal_1")
    assert len(g1) == 2
    db.close()


def test_memory_engine_verify():
    db, bus = _fresh()
    me = MemoryEngine(db, bus)
    mid = me.create(content="Important fact", layer="global",
                    confidence=0.5)
    me.verify(mid, verified_by="reviewer", confidence=1.0)
    m = me.get(mid)
    assert m["confidence"] == 1.0
    assert m["last_verified"] is not None
    prov = m["provenance"]
    assert prov["last_verified_by"] == "reviewer"
    assert prov["verification_count"] == 1
    db.close()


def test_memory_engine_delete():
    db, bus = _fresh()
    me = MemoryEngine(db, bus)
    mid = me.create(content="temporary fact", layer="task",
                    related_task="task_1", confidence=0.3)
    me.create(content="permanent fact", layer="global", confidence=0.9)
    assert me.delete(mid) == 1
    assert me.get(mid) is None
    # Verify the other is still there
    results = me.search()
    assert len(results) == 1
    db.close()


def test_memory_engine_update():
    db, bus = _fresh()
    me = MemoryEngine(db, bus)
    mid = me.create(content="old fact", layer="global", confidence=0.5)
    me.update(mid, content="corrected fact", confidence=0.8)
    m = me.get(mid)
    assert m["content"] == "corrected fact"
    assert m["confidence"] == 0.8
    db.close()


def test_memory_engine_all_layers():
    assert MEMORY_LAYERS == {"global", "project", "agent", "task", "skill"}
    assert CONFIDENCE_LEVELS["confirmed"] == 1.0
    assert CONFIDENCE_LEVELS["unknown"] == 0.2


def test_memory_engine_layered_isolation():
    """Memories in different layers are isolated."""
    db, bus = _fresh()
    me = MemoryEngine(db, bus)
    me.create(content="global fact", layer="global", confidence=0.9)
    me.create(content="project fact", layer="project", confidence=0.9)
    me.create(content="agent fact", layer="agent", confidence=0.9)
    me.create(content="task fact", layer="task", confidence=0.9)
    me.create(content="skill fact", layer="skill", confidence=0.9)

    assert len(me.get_by_layer("global")) == 1
    assert len(me.get_by_layer("project")) == 1
    assert len(me.get_by_layer("agent")) == 1
    assert len(me.get_by_layer("task")) == 1
    assert len(me.get_by_layer("skill")) == 1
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
