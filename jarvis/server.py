#!/usr/bin/env python3
"""JARVIS command-center server (stdio-only, no external deps).
Serves a blue animated dashboard, scans real disk/system data, and opens
targets in Chrome Profile 1 (emirperla96) or folders in Explorer.
"""
import json
import os
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from datetime import datetime

# ---- Project OS (WE DO CARE MUSIC) ----
import sys
PROJECT_OS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project_os")
if PROJECT_OS not in sys.path:
    sys.path.insert(0, PROJECT_OS)
try:
    import tools as pos_tools
    POS_OK = True
except Exception as _e:
    POS_OK = False
    POS_ERR = str(_e)

# ---- JARVIS Voice (NVIDIA NeMo ASR+TTS) ----
try:
    import jarvis_voice as voice_mod
    VOICE_OK = True
except Exception as _e:
    VOICE_OK = False
    VOICE_ERR = str(_e)

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = r"C:\Users\DT User"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = "Profile 1"  # emirperla96
PORT = 8765

# ---- Command Center Integration ----
# Lazy-load command center modules to avoid breaking server if CC deps missing
CC_OK = False
CC_ERR = ""
try:
    CC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "CORE", "command_center")
    if CC_DIR not in sys.path:
        sys.path.insert(0, CC_DIR)
    from db import HermesDB
    from event_bus import EventBus
    from agents import AgentRegistry
    from goals import GoalEngine
    from tasks import TaskEngine
    from checkpoints import CheckpointManager
    from approvals import ApprovalEngine
    from policy import PolicyEngine, get_permissions_for_role
    from observability import Observability
    from memory import MemoryEngine
    from orchestrator import Orchestrator, create_orchestrator

    _CC_DB_PATH = os.path.join(HERE, "..", "CORE", "command_center", "hermes_cc.db")
    DB = HermesDB(os.path.abspath(_CC_DB_PATH))
    DB.init()
    BUS = EventBus(DB)
    AGENT_REGISTRY = AgentRegistry(DB)
    AGENT_REGISTRY.register_all()
    GOAL_ENGINE = GoalEngine(DB, BUS)
    TASK_ENGINE = TaskEngine(DB, BUS)
    CHECKPOINT_MGR = CheckpointManager(DB, BUS)
    APPROVAL_ENGINE = ApprovalEngine(DB, BUS)
    OBSERVABILITY = Observability(DB, BUS)
    MEMORY_ENGINE = MemoryEngine(DB, BUS)

    # Load agent permissions into policy engine
    _agent_perms = {}
    for a in AGENT_REGISTRY.list_all():
        _agent_perms[a["agent_id"]] = get_permissions_for_role(a["role"])
    POLICY_ENGINE = PolicyEngine(DB, BUS, agent_permissions=_agent_perms)
    OBSERVABILITY = Observability(DB, BUS)
    ORCHESTRATOR = Orchestrator(DB, BUS)

    CC_OK = True
except Exception as _e:
    CC_OK = False
    CC_ERR = str(_e)

# ---- Real data loaded at startup ----
PROGRAMS = {}
try:
    PROGRAMS = json.load(open(os.path.join(HOME, "scan_programs_report.json"),
                              encoding="utf-8-sig"))
except Exception:
    PROGRAMS = {}

PROJECTS = []
try:
    for n in sorted(os.listdir(os.path.join(HOME, "projects", "active"))):
        p = os.path.join(HOME, "projects", "active", n)
        if os.path.isdir(p):
            PROJECTS.append(n)
except Exception:
    pass

# ---- App / link targets (REAL, not reviews) ----
CLOUD_APPS = [
    {"name": "Google AI Studio", "url": "https://aistudio.google.com/",
     "cat": "AI"},
    {"name": "Google Drive", "url": "https://drive.google.com/", "cat": "Cloud"},
    {"name": "Gmail", "url": "https://mail.google.com/", "cat": "Cloud"},
    {"name": "Notion", "url": "https://www.notion.so/", "cat": "Notes"},
    {"name": "YouTube", "url": "https://www.youtube.com/", "cat": "Media"},
    {"name": "GitHub", "url": "https://github.com/", "cat": "Dev"},
    {"name": "Claude", "url": "https://claude.ai/", "cat": "AI"},
    {"name": "Kimi", "url": "https://www.kimi.com/", "cat": "AI"},
]

PROJECT_LINKS = []
for name in PROJECTS:
    PROJECT_LINKS.append({
        "name": name,
        "path": os.path.join(HOME, "projects", "active", name),
    })


def disk_usage():
    out = {}
    for label, root in [("C", "C:\\"), ("G (Drive1)", "G:\\"),
                        ("H (Drive2)", "H:\\")]:
        try:
            total, used, free = shutil.disk_usage(root)
            out[label] = {"total": total, "used": used, "free": free,
                          "pct": round(used / total * 100, 1)}
        except Exception:
            out[label] = None
    return out


def scan_counts():
    counts = {}
    targets = [("C:\\", 60000), ("G:\\My Drive", 60000),
               ("H:\\My Drive", 60000)]
    for label, root in targets:
        try:
            f, d = 0, 0
            for _, dirs, files in os.walk(root):
                f += len(files)
                d += len(dirs)
                if f > 60000:
                    break
            counts[label] = {"files": f, "folders": d}
        except Exception:
            counts[label] = {"files": 0, "folders": 0}
    return counts


def build_scan():
    return {
        "ok": True,
        "time": datetime.now().isoformat(),
        "disk": disk_usage(),
        "counts": scan_counts(),
        "programs": {
            "total": PROGRAMS.get("total_programs", 0),
            "categories": PROGRAMS.get("by_category", {}),
        },
        "projects": PROJECTS,
    }


def open_target(target):
    """Open a URL in Chrome Profile 1, a folder in Explorer, or an .exe via Popen."""
    if target.startswith("http"):
        subprocess.Popen([CHROME, f"--profile-directory={PROFILE}", target],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"opened URL in Chrome: {target}"
    # .exe — launch the program directly
    if target.endswith(".exe") and os.path.isfile(target):
        subprocess.Popen([target],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"started program: {target}"
    # .exe by name (search in PATH or common dirs)
    if target.endswith(".exe"):
        # Try to resolve via PATH
        import shutil as _sh
        resolved = _sh.which(target)
        if resolved:
            subprocess.Popen([resolved],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"started program: {resolved}"
        return f".exe not found in PATH: {target}"
    # folder
    if os.path.isdir(target):
        subprocess.Popen(["explorer", target])
        return f"opened folder: {target}"
    return f"unknown target: {target}"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            try:
                html = open(os.path.join(HERE, "dashboard.html"),
                            encoding="utf-8").read()
            except Exception as e:
                html = f"<h1>dashboard.html missing: {e}</h1>"
            return self._send(200, html, "text/html")
        if u.path == "/api/health":
            d = {"ok": True, "service": "JARVIS",
                 "time": datetime.now().isoformat()}
            if VOICE_OK:
                d["voice"] = {"ready": True,
                              "running": bool(voice_mod._daemon
                                               and voice_mod._daemon.running)}
            else:
                d["voice"] = {"ready": False, "err": globals().get("VOICE_ERR", "")}
            return self._send(200, d)
        if u.path == "/api/scan":
            return self._send(200, build_scan())
        if u.path == "/api/apps":
            return self._send(200, {"cloud": CLOUD_APPS,
                                    "projects": PROJECT_LINKS})
        if u.path == "/api/programs":
            return self._send(200, PROGRAMS)
        # ---- Project OS endpoints ----
        if u.path == "/api/project/state":
            if not POS_OK:
                return self._send(200, {"ok": False, "err": POS_ERR})
            try:
                reg = json.load(open(os.path.join(PROJECT_OS, "registry.json"), encoding="utf-8"))
                fp = reg["focus_project"]
                proj = reg["projects"][fp]
                return self._send(200, {"ok": True, "focus": fp, "project": proj,
                                        "tools": list(pos_tools.TOOLS.keys())})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/tools":
            if not POS_OK:
                return self._send(200, {"ok": False, "err": POS_ERR})
            return self._send(200, {"ok": True, "tools": list(pos_tools.TOOLS.keys())})
        if u.path == "/api/money":
            try:
                led = json.load(open(os.path.join(HERE, "..", "CORE", "ledger.json"),
                                     encoding="utf-8"))
                return self._send(200, {"ok": True, "ledger": led})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        # ---- Command Center endpoints ----
        if u.path == "/api/cc/status":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            snapshot = OBSERVABILITY.get_dashboard_snapshot()
            return self._send(200, {"ok": True, "snapshot": snapshot})
        if u.path == "/api/cc/agents":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            return self._send(200, {"ok": True, "agents": AGENT_REGISTRY.list_all()})
        if u.path == "/api/cc/goals":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            return self._send(200, {"ok": True, "goals": GOAL_ENGINE.list_goals()})
        if u.path == "/api/cc/tasks":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            status = parse_qs(u.query).get("status", [None])[0]
            return self._send(200, {"ok": True, "tasks": TASK_ENGINE.list_ready() if status == "ready" else TASK_ENGINE.db.task_list()})
        if u.path == "/api/cc/approvals":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            return self._send(200, {"ok": True, "approvals": APPROVAL_ENGINE.pending_list()})
        if u.path == "/api/cc/health":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            return self._send(200, {"ok": True, "health": OBSERVABILITY.get_system_health()})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw or b"{}")
        except Exception:
            payload = {}
        if u.path == "/api/open":
            target = payload.get("target", "")
            msg = open_target(target)
            return self._send(200, {"ok": True, "msg": msg})
        if u.path == "/api/run":
            target = payload.get("target", "")
            return self._send(200, {"ok": True, "msg": f"run {target} (stub)"})
        # ---- Project OS: OPTIMIZE (pita NIM za 1 korak) ----
        if u.path == "/api/project/optimize":
            if not POS_OK:
                return self._send(200, {"ok": False, "err": POS_ERR})
            try:
                reg = json.load(open(os.path.join(PROJECT_OS, "registry.json"), encoding="utf-8"))
                fp = reg["focus_project"]
                proj = reg["projects"][fp]
                orch = os.path.join(HERE, "..", "CORE", "orchestrator.py")
                prompt = proj.get("optimize_prompt", "Predlozi 1 korak.")
                # koristi fast worker (nano-30B) za brzi odgovor, retry 2x
                sug = ""
                for _ in range(3):
                    r = subprocess.run(f'python "{orch}" fast "{prompt}"',
                                       shell=True, capture_output=True, text=True, timeout=150)
                    sug = (r.stdout or r.stderr).strip()
                    if sug and "ERROR" not in sug and "HTTP 4" not in sug:
                        break
                return self._send(200, {"ok": True, "suggestion": sug, "project": fp})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        # ---- Project OS: EXECUTE (izvrsava safe tool) ----
        if u.path == "/api/project/execute":
            if not POS_OK:
                return self._send(200, {"ok": False, "err": POS_ERR})
            tool = payload.get("tool", "")
            kwargs = payload.get("kwargs", {}) or {}
            try:
                res = pos_tools.run_tool(tool, **kwargs)
                # novcano obavjestenje
                money_note = ""
                if tool in ("log_lead",) and res.get("ok"):
                    money_note = "LEAD zabiljezen — potencijalni prihod."
                return self._send(200, {"ok": True, "tool": tool, "result": res,
                                        "money_note": money_note})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        # ---- JARVIS VOICE (NVIDIA NeMo ASR+TTS) ----
        if u.path == "/api/voice":
            if not VOICE_OK:
                return self._send(200, {"ok": False, "err": globals().get("VOICE_ERR", "")})
            try:
                d = voice_mod.get_daemon()
                action = payload.get("action", "status")
                if action == "start":
                    ok = d.start()
                    return self._send(200, {"ok": ok, "running": d.running,
                                            "msg": "Voice daemon pokrenut" if ok else "Vec trci"})
                if action == "stop":
                    d.stop()
                    return self._send(200, {"ok": True, "running": False,
                                            "msg": "Voice daemon zaustavljen"})
                if action == "say":
                    text = payload.get("text", "")
                    ok = d.voice.speak(text, lang=payload.get("lang", "bs"))
                    return self._send(200, {"ok": ok, "msg": "rečeno" if ok else "TTS greska"})
                if action == "listen":
                    heard = d.ear.listen_once(duration=float(payload.get("duration", 4.0)))
                    return self._send(200, {"ok": True, "heard": heard})
                return self._send(200, {"ok": True, "running": d.running,
                                        "ready": VOICE_OK})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        # ---- Command Center POST endpoints ----
        if u.path == "/api/cc/goal/create":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                gid = GOAL_ENGINE.create(
                    title=payload.get("title", "Untitled Goal"),
                    description=payload.get("description", ""),
                    success_criteria=payload.get("success_criteria", ""),
                    priority=payload.get("priority", "normal"),
                    deadline=payload.get("deadline"),
                    required_skills=payload.get("required_skills"),
                    assigned_agents=payload.get("assigned_agents"),
                )
                return self._send(200, {"ok": True, "goal_id": gid})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/goal/decompose":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                task_ids = GOAL_ENGINE.decompose(
                    payload.get("goal_id", ""),
                    payload.get("tasks", []),
                )
                return self._send(200, {"ok": True, "task_ids": task_ids})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/task/transition":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                ok = TASK_ENGINE.transition(
                    payload.get("task_id", ""),
                    payload.get("status", ""),
                    actor=payload.get("actor", "system"),
                    reason=payload.get("reason", ""),
                )
                return self._send(200, {"ok": ok})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/approval/approve":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                ok = APPROVAL_ENGINE.approve(
                    payload.get("approval_id", ""),
                    approver=payload.get("approver", "user"),
                )
                return self._send(200, {"ok": ok})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/goal/execute":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                result = ORCHESTRATOR.execute_goal(
                    payload.get("goal_id", ""),
                )
                return self._send(200, {"ok": True, "result": result.__dict__})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/goal/summary":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                summary = ORCHESTRATOR.get_execution_summary(
                    payload.get("goal_id", ""),
                )
                return self._send(200, {"ok": True, "summary": summary})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/task/assign":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                ok = TASK_ENGINE.assign(
                    payload.get("task_id", ""),
                    payload.get("agent_id", ""),
                    actor=payload.get("actor", "system"),
                )
                return self._send(200, {"ok": ok})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/task/complete":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                ok = TASK_ENGINE.complete(
                    payload.get("task_id", ""),
                    actual_output=payload.get("actual_output", ""),
                    actor=payload.get("actor", "system"),
                )
                return self._send(200, {"ok": ok})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/run_cycle":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                duration = int(payload.get("duration_s", 30))
                result = ORCHESTRATOR.run_cycle(duration_s=duration)
                return self._send(200, {"ok": True, "result": result})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/memory/create":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                mid = MEMORY_ENGINE.create(
                    content=payload.get("content", ""),
                    layer=payload.get("layer", "global"),
                    confidence=payload.get("confidence", 0.5),
                    source=payload.get("source", ""),
                    created_by=payload.get("created_by", "user"),
                    related_goal=payload.get("related_goal"),
                    related_task=payload.get("related_task"),
                )
                return self._send(200, {"ok": True, "memory_id": mid})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        if u.path == "/api/cc/approval/reject":
            if not CC_OK:
                return self._send(200, {"ok": False, "err": CC_ERR})
            try:
                ok = APPROVAL_ENGINE.reject(
                    payload.get("approval_id", ""),
                    rejector=payload.get("rejector", "user"),
                )
                return self._send(200, {"ok": ok})
            except Exception as e:
                return self._send(200, {"ok": False, "err": str(e)})
        return self._send(404, {"error": "not found"})


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    srv.daemon_threads = True
    print(f"JARVIS on http://127.0.0.1:{PORT}")
    srv.serve_forever()


if __name__ == "__main__":
    main()
