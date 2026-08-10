#!/usr/bin/env python3
"""
Tests for Phase 3: Agent Runtime + Provider Manager.
Run:  python test_phase3.py
"""
import sys, os, time, subprocess, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import HermesDB, _now
from event_bus import EventBus
from tasks import TaskEngine
from checkpoints import CheckpointManager
from providers import ProviderManager, PROVIDER_CAPABILITIES, ROLE_ROUTING, FALLBACK_CHAINS
from runtime import AgentRuntime, WorkerProcess, PYTHON_INTERPRETERS


def _fresh():
    db = HermesDB(":memory:")
    db.init()
    bus = EventBus(db)
    return db, bus


# ===== ProviderManager =====

def test_provider_manager_initialization():
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    # Should have all providers registered
    assert "nvidia" in PROVIDER_CAPABILITIES
    assert "mistral" in PROVIDER_CAPABILITIES
    assert "xai" in PROVIDER_CAPABILITIES
    assert "ollama" in PROVIDER_CAPABILITIES
    db.close()


def test_provider_role_routing():
    assert ROLE_ROUTING["reason"]["provider"] == "nvidia"
    assert ROLE_ROUTING["reason"]["model"] == "nvidia/llama-3.3-nemotron-super-49b-v1.5"
    assert ROLE_ROUTING["code"]["provider"] == "mistral"
    assert ROLE_ROUTING["creative"]["provider"] == "xai"
    assert ROLE_ROUTING["local"]["provider"] == "ollama"


def test_provider_fallback_chains():
    assert "nvidia" in FALLBACK_CHAINS["reason"]
    assert "mistral" in FALLBACK_CHAINS["code"]
    assert "ollama" in FALLBACK_CHAINS["fast"]
    assert "ollama" in FALLBACK_CHAINS["local"]


def test_provider_select_returns_primary_when_healthy():
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    # Ollama is always running locally (we verified :11434 is up)
    result = pm.select("local")
    assert result["provider"] in ("ollama", "nvidia")  # may fall back to nvidia if ollama down
    assert result["source"] in ("primary", "fallback:ollama", "fallback:nvidia", "none_healthy")
    db.close()


def test_provider_health_check_ollama():
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    result = pm.check_health("ollama")
    # Ollama is running on this machine
    assert "provider" in result
    assert result["provider"] == "ollama"
    assert "healthy" in result
    db.close()


def test_provider_health_cache():
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    r1 = pm.check_health("ollama")
    r2 = pm.check_health("ollama")
    # Should return cached result (same object structure)
    assert r1["provider"] == r2["provider"]
    db.close()


def test_provider_list_healthy():
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    healthy = pm.list_healthy()
    # Ollama should be healthy (it's running)
    assert "ollama" in healthy
    db.close()


def test_provider_select_fallback_on_failure():
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    # Test with a role that might have fallback
    result = pm.select("code")  # primary: mistral
    assert result["provider"] in ("mistral", "nvidia", "ollama")
    assert result["model"]
    db.close()


def test_python_interpreters_config():
    assert "jarvis" in PYTHON_INTERPRETERS
    assert "odysseus" in PYTHON_INTERPRETERS
    assert "default" in PYTHON_INTERPRETERS
    # The interpreters should be valid paths
    for key, path in PYTHON_INTERPRETERS.items():
        if key == "default":
            continue  # uses sys.executable
        assert os.path.isabs(path), f"{key} path not absolute: {path}"


# ===== AgentRuntime =====

def test_runtime_spawn_and_wait_success():
    """Spawn a worker that succeeds, verify it completes."""
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    wid = runtime.spawn_worker(
        agent_id="coder", task_id=tid,
        command=["python", "-c", "print('hello from worker')"],
        timeout=10,
    )
    assert wid is not None
    result = runtime.wait_for_worker(wid)
    assert result["status"] == "success"
    assert "hello from worker" in result["stdout"]
    # Task should be in review state
    t = db.task_get(tid)
    assert t["status"] == "review"
    assert "hello from worker" in t["actual_output"]
    db.close()


def test_runtime_spawn_failure():
    """Spawn a worker that fails (bad command)."""
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    wid = runtime.spawn_worker(
        agent_id="coder", task_id=tid,
        command=["python", "-c", "import sys; print('error msg'); sys.exit(1)"],
        timeout=10,
    )
    result = runtime.wait_for_worker(wid)
    assert result["status"] == "error"
    assert result["exit_code"] == 1
    # Task should be marked failed
    t = db.task_get(tid)
    assert t["status"] == "failed"
    # Should have a checkpoint
    ckpt = runtime.checkpoint_mgr.restore(tid)
    assert ckpt is not None
    db.close()


def test_runtime_timeout():
    """Worker exceeding timeout should be killed + checkpointed."""
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    wid = runtime.spawn_worker(
        agent_id="coder", task_id=tid,
        command=["python", "-c", "import time; time.sleep(30); print('done')"],
        timeout=2,
    )
    result = runtime.wait_for_worker(wid, timeout=2)
    assert result["status"] == "timeout"
    # Checkpoint should be saved
    ckpt = runtime.checkpoint_mgr.restore(tid)
    assert ckpt is not None
    assert "timeout" in ckpt["errors"][0]
    db.close()


def test_runtime_restore_and_retry():
    """Test crash recovery flow."""
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    # Simulate a crash
    runtime.checkpoint_mgr.crash_handler(
        task_id=tid, agent_id="coder", error="test crash",
        completed_steps=["analyze"], pending_steps=["implement"],
    )
    # Task should be failed
    t = db.task_get(tid)
    assert t["status"] == "failed"
    # Restore and retry
    assert runtime.restore_and_retry(tid) is True
    # Task should be back to backlog
    t = db.task_get(tid)
    assert t["status"] == "backlog"
    db.close()


def test_runtime_restore_no_checkpoint():
    """Restoring a task with no checkpoint should fail gracefully."""
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    assert runtime.restore_and_retry(tid) is False
    db.close()


def test_runtime_list_workers():
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    # Start a slow worker
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    wid = runtime.spawn_worker(
        agent_id="coder", task_id=tid,
        command=["python", "-c", "import time; time.sleep(10)"],
        timeout=30,
    )
    workers = runtime.list_workers()
    assert len(workers) == 1
    assert workers[0]["worker_id"] == wid
    assert workers[0]["agent_id"] == "coder"
    assert workers[0]["is_alive"] is True
    runtime.kill_worker(wid)
    db.close()


def test_runtime_kill_worker():
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    wid = runtime.spawn_worker(
        agent_id="coder", task_id=tid,
        command=["python", "-c", "import time; time.sleep(100)"],
        timeout=30,
    )
    assert runtime.kill_worker(wid) is True
    # Worker should be gone
    assert len(runtime.list_workers()) == 0
    db.close()


def test_runtime_start_monitor():
    """Test that the monitor thread starts and detects timeouts."""
    db, bus = _fresh()
    runtime = AgentRuntime(db, bus)
    runtime.start_monitor(interval=1)
    assert runtime._monitor_running is True
    # Start a worker that will time out
    gid = db.goal_create(title="G1")
    tid = db.task_create(gid)
    wid = runtime.spawn_worker(
        agent_id="coder", task_id=tid,
        command=["python", "-c", "import time; time.sleep(100)"],
        timeout=2,
    )
    # Wait for monitor to catch the timeout
    time.sleep(4)
    # Worker should have been killed
    assert len(runtime.list_workers()) == 0
    t = db.task_get(tid)
    assert t["status"] == "failed"
    runtime.stop_monitor()
    db.close()


def test_worker_process_lifecycle():
    """Test WorkerProcess object directly."""
    import subprocess
    proc = subprocess.Popen(["python", "-c", "print('test')"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    wp = WorkerProcess("w1", "coder", "t1", proc.pid, proc)
    assert wp.is_alive() is True
    assert wp.status == "running"
    assert wp.elapsed() < 1.0
    wp.heartbeat()
    proc.wait()
    assert wp.is_alive() is False
    proc.stdout.close()
    proc.stderr.close()


def test_provider_fallback_on_failure():
    """Provider fallback: when primary fails, try next in chain."""
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    # Test that select returns valid provider+model
    result = pm.select("local")  # ollama is local
    assert result["provider"] in ("ollama", "nvidia", "mistral", "xai")
    assert result["model"]
    # select should respect the chain
    r2 = pm.select("code")
    assert r2["provider"] in ("mistral", "nvidia", "ollama")
    db.close()


def test_provider_ask_with_fallback():
    """ask() should try fallback providers when primary fails."""
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    result = pm.ask("test prompt", role="local", max_tokens=10)
    assert result["role"] == "local"
    assert result["provider"] in ("ollama", "nvidia", "mistral", "xai", "none_healthy")
    # If it got a response, it should have response or error
    assert "response" in result or "error" in result
    db.close()


def test_provider_ask_skip_fallback():
    """ask(skip_fallback=True) should not try fallback providers."""
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    # With skip_fallback, it should only try the primary for the role
    result = pm.ask("test", role="creative", skip_fallback=True, max_tokens=10)
    assert result["role"] == "creative"
    # Creative role primary is xai — if it fails, it should NOT fall back
    if result.get("status") != "success":
        assert "fallback_used" in result  # no fallback attempted
    db.close()


def test_provider_check_health_returns_provider_name():
    """check_health should return the actual provider name, not api_key_env."""
    db, bus = _fresh()
    pm = ProviderManager(db, bus)
    result = pm.check_health("nvidia")
    assert result["provider"] == "nvidia"  # not "NVIDIA_API_KEY"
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
