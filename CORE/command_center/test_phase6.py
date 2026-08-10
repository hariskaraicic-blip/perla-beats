#!/usr/bin/env python3
"""
Tests for Phase 6: Skills, Nodes, integration.
Run:  python test_phase6.py
"""
import sys, os, time, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import HermesDB, _now
from event_bus import EventBus
from skills import SkillManager
from nodes import NodeManager, WebTerminal
from policy import PolicyEngine, get_permissions_for_role
from agents import AgentRegistry
from goals import GoalEngine
from tasks import TaskEngine
from approvals import ApprovalEngine
from observability import Observability
from memory import MemoryEngine
from checkpoints import CheckpointManager


def _fresh():
    db = HermesDB(":memory:")
    db.init()
    bus = EventBus(db)
    return db, bus


# ===== SkillManager =====

def test_skill_create_structure():
    """Skill creates proper directory structure."""
    db, bus = _fresh()
    tmp = tempfile.mkdtemp()
    sm = SkillManager(db, bus, skills_dir=tmp)
    sid = sm.create("my-skill", description="Test skill",
                    permissions=["read:files"], dependencies=["numpy"])
    sdir = os.path.join(tmp, "my-skill")
    # Check directory structure exists
    for subdir in ("instructions", "tools", "examples", "tests"):
        assert os.path.isdir(os.path.join(sdir, subdir)), f"missing {subdir}"
    # Check files exist
    assert os.path.isfile(os.path.join(sdir, "skill.md"))
    assert os.path.isfile(os.path.join(sdir, "version"))
    assert os.path.isfile(os.path.join(sdir, "changelog"))
    assert os.path.isfile(os.path.join(sdir, "permissions"))
    assert os.path.isfile(os.path.join(sdir, "dependencies"))
    # Check DB registration
    s = sm.get(sid)
    assert s["name"] == "my-skill"
    assert s["version"] == "0.1.0"
    assert s["status"] == "draft"
    perms = sm.get_permissions(sid)
    assert perms == ["read:files"]
    db.close()


def test_skill_test_and_promote():
    """Test skill promotion workflow: draft → tested → trusted."""
    db, bus = _fresh()
    tmp = tempfile.mkdtemp()
    sm = SkillManager(db, bus, skills_dir=tmp)
    sid = sm.create("promotable-skill", description="Will be tested")
    # Draft can't register
    assert sm.register(sid) is False
    # Create a passing test
    sdir = os.path.join(tmp, "promotable-skill", "tests")
    with open(os.path.join(sdir, "test_basic.py"), "w") as f:
        f.write("print('tests pass')\n")
    result = sm.test(sid)
    assert result["ok"] is True
    assert result["passed"] == 1
    assert result["failed"] == 0
    # Now can register
    assert sm.register(sid) is True
    # Promote to trusted
    assert sm.promote_to_trusted(sid, reviewer="reviewer") is True
    s = sm.get(sid)
    assert s["status"] == "trusted"
    # Can get instructions
    inst = sm.get_instructions(sid)
    assert "promotable-skill" in inst
    db.close()


def test_skill_rollback():
    """Skill rollback for failed deployments."""
    db, bus = _fresh()
    tmp = tempfile.mkdtemp()
    sm = SkillManager(db, bus, skills_dir=tmp)
    sid = sm.create("rollback-skill", description="test")
    sm.update(sid, version="1.0.0")
    result = sm.test(sid)  # Will fail (no tests)
    assert result["ok"] is False
    # Rollback
    rb = sm.rollback(sid)
    assert rb["ok"] is True
    s = sm.get(sid)
    assert s["status"] == "deprecated"
    db.close()


def test_skill_run_tool():
    """Test running a tool from a skill."""
    db, bus = _fresh()
    tmp = tempfile.mkdtemp()
    sm = SkillManager(db, bus, skills_dir=tmp)
    sid = sm.create("tool-skill", description="has a tool")
    # Create a tool
    tools_dir = os.path.join(tmp, "tool-skill", "tools")
    with open(os.path.join(tools_dir, "hello.py"), "w") as f:
        f.write(
            "import sys, json\n"
            "kwargs = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}\n"
            "print(f\"Hello, {kwargs.get('name', 'World')}!\")\n"
        )
    # Create a passing test so it can run tools
    tests_dir = os.path.join(tmp, "tool-skill", "tests")
    with open(os.path.join(tests_dir, "test_hello.py"), "w") as f:
        f.write("print('pass')\n")
    sm.test(sid)
    result = sm.run_tool(sid, "hello", name="Hermes")
    assert result["ok"] is True
    assert "Hello, Hermes!" in result["output"]
    db.close()


def test_skill_list_and_trusted():
    """Test skill listing and trusted filter."""
    db, bus = _fresh()
    tmp = tempfile.mkdtemp()
    sm = SkillManager(db, bus, skills_dir=tmp)
    sm.create("skill-a", description="A")
    sm.create("skill-b", description="B")
    assert len(sm.list_all()) == 2
    assert len(sm.get_trusted()) == 0  # none trusted yet
    db.close()


# ===== Nodes =====

def test_node_register_and_list():
    """Test node registration and listing."""
    db, bus = _fresh()
    nm = NodeManager(db, bus)
    nm.register("node-1", "192.168.1.10:22", "linux", "x86_64",
                capabilities=["shell", "docker"], ssh_policy="restricted")
    nm.register("node-2", "10.0.0.5", "linux", "arm64",
                capabilities=["gpu"], ssh_policy="admin")
    nodes = nm.list_all()
    assert len(nodes) == 2
    n1 = nm.get("node-1")
    assert n1["hostname"] == "192.168.1.10:22"
    assert n1["os"] == "linux"
    assert n1["ssh_policy"] == "restricted"
    assert n1["capabilities"] == ["shell", "docker"]
    db.close()


def test_node_health_check_unreachable():
    """Health check on unreachable node."""
    db, bus = _fresh()
    nm = NodeManager(db, bus)
    nm.register("dead-node", "127.0.0.1:59999", "linux")
    result = nm.health_check("dead-node", timeout=2)
    assert result["reachable"] is False
    assert result["error"] is not None
    node = nm.get("dead-node")
    assert node["status"] == "offline"
    db.close()


def test_node_admin_policy_blocks():
    """Admin SSH policy requires approval."""
    db, bus = _fresh()
    nm = NodeManager(db, bus, ssh_key_path="/nonexistent/key")
    nm.register("admin-node", "127.0.0.1:59999", "linux",
                ssh_policy="admin")
    result = nm.execute("admin-node", "reboot", agent_id="devops")
    assert result["ok"] is False
    assert "approval" in result["error"]
    db.close()


# ===== WebTerminal =====

def test_web_terminal_session():
    """Test web terminal session lifecycle."""
    db, bus = _fresh()
    nm = NodeManager(db, bus, ssh_key_path="/nonexistent/key")
    nm.register("term-node", "127.0.0.1:22", "linux")
    wt = WebTerminal(node_manager=nm, db=db)
    sid = wt.create_session("term-node", user="root",
                            agent_id="debugger", task_id="task_1")
    assert sid is not None
    # Session should exist
    sessions = wt.list_sessions()
    assert len(sessions) == 1
    assert sessions[0]["node_id"] == "term-node"
    # Close session
    assert wt.close_session(sid) is True
    assert len(wt.list_sessions()) == 0
    db.close()


# ===== Integration: Full stack test =====

def test_integration_full_stack():
    """
    Full integration: create goal → decompose to tasks → assign → 
    request approval → policy check → audit → memory.
    """
    db = HermesDB(":memory:")
    db.init()
    bus = EventBus(db)
    obs = Observability(db, bus)

    # 1. Register agents
    ar = AgentRegistry(db)
    ar.register_all()
    agents = ar.list_all()
    assert len(agents) == 10

    # 2. Create goal
    ge = GoalEngine(db, bus)
    gid = ge.create(
        title="Ship perla-beats.pages.dev",
        description="Deploy improved landing page",
        success_criteria="Site live and returns 200",
        priority="high",
        required_skills=["web-dev", "cloudflare"],
    )
    goal = ge.get(gid)
    assert goal["title"] == "Ship perla-beats.pages.dev"
    assert goal["status"] == "active"

    # 3. Decompose into tasks
    task_ids = ge.decompose(gid, [
        {"description": "Write landing HTML", "required_skill": "web-dev"},
        {"description": "Deploy to Cloudflare Pages", "required_skill": "devops"},
    ])
    assert len(task_ids) == 2
    tasks = db.task_list()
    assert len(tasks) == 2

    # 4. Assign tasks to agents
    te = TaskEngine(db, bus)
    te.assign(task_ids[0], "coder")
    te.assign(task_ids[1], "devops")
    t0 = db.task_get(task_ids[0])
    assert t0["assigned_agent"] == "coder"

    # 5. Start the first task
    te.start(task_ids[0])
    t = db.task_get(task_ids[0])
    assert t["status"] == "running"

    # 6. Request approval for deployment task
    te.transition(task_ids[1], "ready")
    te.transition(task_ids[1], "running")
    te.transition(task_ids[1], "review")
    te.transition(task_ids[1], "approval")
    ae = ApprovalEngine(db, bus)
    aid = ae.request(
        task_id=task_ids[1], agent_id="devops",
        action="shop_deploy", risk_level="high",
        target="perla-beats.pages.dev",
        command="wrangler pages deploy . --project-name=perla-beats",
    )
    approval = ae.get(aid)
    assert approval["status"] == "pending"
    assert approval["risk_level"] == "high"

    # 7. Policy check on the deploy command
    pe = PolicyEngine(db, bus, agent_permissions={})
    decision = pe.evaluate(
        "wrangler pages deploy",
        agent_id="devops", action="shop_deploy",
    )
    assert decision["approval_required"] is True
    assert decision["allowed"] is True  # allowed but needs approval
    assert decision["risk_level"] == "high"

    # 8. Audit trail
    audit = db.audit_query()
    assert len(audit) >= 5  # goal create, task create x2, assign x2, etc.

    # 9. Events
    events = db.event_log(limit=100)
    assert len(events) >= 5
    event_types = [e["event_type"] for e in events]
    assert "goal.created" in event_types
    assert "task.running" in event_types  # start emits task.running

    # 10. Memory: record a learning from this run
    me = MemoryEngine(db, bus)
    mid = me.create(
        content="Cloudflare deploy requires wrangler pages deploy",
        layer="skill", confidence=0.9,
        related_goal=gid, related_task=task_ids[1],
        created_by="devops", source="deployment_run",
    )
    mem = me.get(mid)
    assert mem["layer"] == "skill"
    assert mem["related_goal"] == gid

    # 11. Verify observability tracked everything
    health = obs.get_system_health()
    assert health["overall"] in ("healthy", "warning")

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
