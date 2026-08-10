# HERMES Command Center — Operations Manual

## Starting the System

### Full Stack Startup
```bash
# All services (idempotent — only starts missing ones)
cd HERMES && python boot_all.py

# JARVIS only (with Command Center)
cd HERMES/jarvis
PYTHONPATH= uv-python3.11.15 server.py
# → JARVIS on http://127.0.0.1:8765

# Or restart after code changes:
taskkill /PID <pid> /F  # find PID via: netstat -ano | grep :8765
cd HERMES/jarvis && uv-python3.11.15 server.py
```

### Finding the uv Python 3.11.15
```bash
# Check available versions
uv python list

# Path (Roaming, not Local)
"C:\Users\DT User\AppData\Roaming\uv\python\cpython-3.11.15-windows-x86_64-none\python.exe"
```

## Verifying the System

### Health Check
```bash
curl -s http://127.0.0.1:8765/api/health
curl -s http://127.0.0.1:8765/api/cc/health | python -m json.tool
```

### Dashboard Snapshot
```bash
curl -s http://127.0.0.1:8765/api/cc/status | python -m json.tool
```

### Running Tests
```bash
cd HERMES/CORE/command_center
python test_db.py        # 26 tests — SQLite repo layer
python test_phase1.py    # 17 tests — event bus, agents, goals
python test_phase2.py    # 19 tests — tasks, checkpoints, approvals
python test_phase3.py    # 18 tests — runtime, providers
python test_phase4.py    # 23 tests — policy, observability, memory
python test_phase6.py    # 10 tests — skills, nodes, integration

# Run all:
for f in test_db test_phase1 test_phase2 test_phase3 test_phase4 test_phase6; do
    echo -n "$f: "; python $f.py 2>&1 | tail -1
done
```

## Workflow: Create Goal → Verify Completion

1. **Create a goal via API:**
```bash
curl -X POST http://127.0.0.1:8765/api/cc/goal/create \
  -H "Content-Type: application/json" \
  -d '{"title":"Fix open_target bug","description":"Popen for .exe","success_criteria":"exe launches","priority":"high"}'
```

2. **Decompose into tasks:**
```bash
curl -X POST http://127.0.0.1:8765/api/cc/goal/decompose \
  -H "Content-Type: application/json" \
  -d '{"goal_id":"<GID>","tasks":[{"description":"Fix open_target","required_skill":"coder"}]}'
```

3. **Transition task to running → review → approval → completed** as work progresses.

4. **Goal progress is calculated from task completion** — never marked complete
   just because an agent claims it. Verify against `success_criteria`.

## Recovery from Crash

The CheckpointManager automatically saves state when agents are running tasks:

```python
from checkpoints import CheckpointManager
cm = CheckpointManager(db, bus)
cm.save(task_id="xxx", agent_id="coder", completed_steps=["step1", "step2"])
# If agent crashes:
cm.crash_handler(task_id="xxx", agent_id="coder", error="OOM killed")
# Later:
ckpt = cm.restore("xxx")  # picks up from last checkpoint
```

## Self-Healing Services

The `local-ai-stack-ops` skill defines `boot_all.py` (idempotent, checks ports
7000/8765/10086) and `CORE/core.py` (health/heal). The Watchdog runs every 10m
via cronjob with `no_agent=True` (zero tokens, silent while healthy).

## Monitoring

### Live Dashboard
- JARVIS dashboard: `http://127.0.0.1:8765/`
- CC status: `http://127.0.0.1:8765/api/cc/status`
- CC health: `http://127.0.0.1:8765/api/cc/health`
- Event log: `db.event_log(limit=50)`

### Database
The SQLite database lives at:
`C:\Users\DT User\HERMES\CORE\command_center\hermes_cc.db`

Query directly:
```bash
sqlite3 hermes_cc.db "SELECT * FROM goals ORDER BY created_at DESC LIMIT 5"
sqlite3 hermes_cc.db "SELECT * FROM events WHERE event_type = 'task.completed' ORDER BY timestamp DESC LIMIT 5"
sqlite3 hermes_cc.db "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 10"
```

### Audit Trail
Every important action is logged in `audit_log`:
```sql
SELECT actor, action, outcome, timestamp FROM audit_log 
WHERE timestamp > '2026-08-10' ORDER BY timestamp;
```

## Troubleshooting

### JARVIS won't start — port 8765 already in use
```bash
netstat -ano | grep :8765
taskkill /PID <pid> /F
```

### Wrong Python used (NeMo needs 3.11.15)
```bash
# Wrong: python3 (3.14.5) — NeMo ASR doesn't work
# Correct:
"/c/Users/DT User/AppData/Roaming/uv/python/cpython-3.11.15-windows-x86_64-none/python.exe"
```

### CC endpoints return `ok: false`
Check `CC_ERR` in the health response:
```bash
curl -s http://127.0.0.1:8765/api/cc/status
```
If `CC_ERR` is set, the import failed. Check the error string.

### Database issues
```bash
# Reset DB (DESTRUCTIVE — deletes all goals/tasks/memory)
del hermes_cc.db
python -c "from db import HermesDB; db=HermesDB('hermes_cc.db'); db.init(); print('OK')"
```

### Tests fail after schema changes
```bash
rm hermes_cc.db  # fresh DB picks up new schema
```

## Service Endpoints (all loopback)

| Service        | URL                        | Purpose              |
|----------------|----------------------------|----------------------|
| JARVIS         | http://127.0.0.1:8765      | Dashboard + CC API   |
| Odysseus       | http://127.0.0.1:7000      | Companion agent      |
| Kimi WebBridge | http://127.0.0.1:10086     | Browser automation   |
| Ollama         | http://127.0.0.1:11434     | Local LLM (4 models) |
| NVIDIA NIM     | https://integrate.api.nvidia.com/v1 | Free cloud LLM |

## Adding a New Feature

1. Add table to `SCHEMA` in `db.py`
2. Add CRUD methods to `HermesDB` class
3. Create engine module (e.g., `mynewfeature.py`)
4. Write tests (`test_myfeature.py`)
5. Register in `server.py` if it needs API endpoints
6. Run all tests: `for f in test_*.py; do python $f; done`
7. Document in ARCHITECTURE.md / API.md
