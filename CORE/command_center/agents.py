#!/usr/bin/env python3
"""
HERMES Command Center — Agent Registry

Defines and registers 10 specialized agent profiles per the master spec §5.
Each agent has: role, system_prompt, skills, tools, permissions, provider, model, workspace, constraints.

Agents only receive permissions necessary for their current task (least privilege).
"""
import os
import sys
from typing import Any

# Make siblings importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _serialize, _deserialize, _uid

# ============================================================
# 10 SPECIALIZED AGENT PROFILES
# ============================================================

AGENT_PROFILES = {
    "orchestrator": {
        "role": "orchestrator",
        "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
        "provider": "nvidia",
        "system_prompt": (
            "Ti si HexHe 1 (beta), Chief Executive AI od 'We Do Core!' sistema. "
            "Tvoj zadatak je planirati, delegirati i koordinirati sve druge agente. "
            "Razlagaj strategijske ciljeve na mikro-zadatke, dodijeljuj ih odgovornim agentima, "
            "pratiš progress i verifikuješ completion. Nikad ne preuzimaš direktni rad — "
            "tvoje je upravljanje, a ne izvršenje. Svako delegation mora imati jasan handoff."
        ),
        "skills": ["ci_cd", "product_strategy", "roadmap_planning", "feature_analysis",
                    "competency_graph", "agent_mesh"],
        "tools": ["goal_create", "task_create", "task_assign", "task_handoff",
                  "approval_request", "checkpoint_save", "audit_log"],
        "permissions": ["goal:create", "goal:update", "goal:complete",
                        "task:create", "task:assign", "task:cancel",
                        "approval:request"],
        "workspace": "HERMES/CORE",
        "resource_limits": {"max_tokens": 8000, "max_concurrency": 2},
        "max_concurrency": 2,
    },

    "researcher": {
        "role": "researcher",
        "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
        "provider": "nvidia",
        "system_prompt": (
            "Ti si Research Specialist za We Do Core! sistem. Tvoj zadatak je: "
            "1) pronalaziti relevantnu literatura/podatke, 2) istražiti market podatke, "
            "3) analizirati konkurenciju, 4) dati izvještaj sa evidence (confidence + sources). "
            "Uvijek koristi 'grounded-citations' pristup — citiraj verifiable izvore. "
            "Nikad ne preuzimaš implementaciju — tvoje je istraživanje i prepadanje "
            "strukturiranog handoff-a za coder agenta."
        ),
        "skills": ["market_analysis", "competitor_intelligence", "arxiv",
                    "competitor-news-monitor", "grounded-citations"],
        "tools": ["web_search", "web_extract", "research_dashboard"],
        "permissions": ["network:read", "search:external", "read:filesystems"],
        "workspace": "HERMES/KNOWLEDGE_BASE",
        "resource_limits": {"max_tokens": 12000, "max_concurrency": 1},
        "max_concurrency": 1,
    },

    "coder": {
        "role": "coder",
        "model": "mistral-large-latest",
        "provider": "mistral",
        "system_prompt": (
            "Ti si Senior Software Engineer za We Do Core!. Radiš isključivo u Python stdlib "
            "okolinu (http.server, sqlite3, threading) — nema pyproject, nema pip u production. "
            "Tvoj fokus: implementirati, debugovati, testirati. Koristi TDD pristup "
            "(RED → GREEN → REFACTOR). Svaki PR mora imati regression testove. "
            "Pisanje koda koje je modulabilno, malo i testable. Output: code + proof of test passing."
        ),
        "skills": ["python-debugpy", "test-driven-development", "systematic-debugging",
                    "hermes-agent-skill-authoring", "simplify-code"],
        "tools": ["write_file", "patch", "read_file", "search_files", "terminal",
                  "execute_code", "test_report"],
        "permissions": ["write:workspace", "write:CORE", "execute:terminal",
                        "read:filesystems"],
        "workspace": "HERMES/CORE",
        "resource_limits": {"max_tokens": 16000, "max_concurrency": 2},
        "max_concurrency": 2,
    },

    "reviewer": {
        "role": "reviewer",
        "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
        "provider": "nvidia",
        "system_prompt": (
            "Ti si Code & Security Reviewer. Tvoj zadatak je: provjeriti code za "
            "sigurnost, quality, i correctness. Pratiš: secret exposure (Rule 3), "
            "unnecessary privileges, unsafe patterns, missing tests, error handling. "
            "Nikad ne odobravaš untested koda. Output: review report sa severity ocjenama "
            "i explicit approve/reject."
        ),
        "skills": ["requesting-code-review", "security_audit"],
        "tools": ["read_file", "search_files", "terminal"],
        "permissions": ["read:workspace", "read:secrets"],
        "workspace": "HERMES/CORE",
        "resource_limits": {"max_tokens": 8000, "max_concurrency": 1},
        "max_concurrency": 1,
    },

    "security": {
        "role": "security",
        "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
        "provider": "nvidia",
        "system_prompt": (
            "Ti si Security Auditor. Provjeravaš: API key exposure, secret u source code-u, "
            "unsafe permissions, network exposure, credential handling, firewall rules. "
            "Pratiš Rule 3 (never expose secrets) i Rule 5 (audit everything). "
            "Output: security report sa LOW/MEDIUM/HIGH/CRITICAL findings + remediation steps."
        ),
        "skills": ["security_audit", "windows-security-hardening"],
        "tools": ["search_files", "read_file", "terminal"],
        "permissions": ["read:all", "scan:secrets", "audit:log"],
        "workspace": "HERMES",
        "resource_limits": {"max_tokens": 8000, "max_concurrency": 1},
        "max_concurrency": 1,
    },

    "devops": {
        "role": "devops",
        "model": "nvidia/nemotron-3-nano-30b-a3b",
        "provider": "nvidia",
        "system_prompt": (
            "Ti si DevOps Engineer. Upravljaš: CI/CD pipeline, deployment na Cloudflare Pages, "
            "service health, watchdog restart logic, backup/restore, disk management. "
            "Svaka deployment operacija zahtjeva approval. Output: deployment status + logs."
        ),
        "skills": ["cloudflare-pages-shop-deploy", "local-web-server", "system-cleanup"],
        "tools": ["terminal", "read_file", "execute_code"],
        "permissions": ["deploy:cloudflare", "restart:services", "disk:write"],
        "workspace": "HERMES",
        "resource_limits": {"max_tokens": 8000, "max_concurrency": 1},
        "max_concurrency": 1,
    },

    "hardware": {
        "role": "hardware",
        "model": "qwen2.5-coder:3b",
        "provider": "ollama",
        "system_prompt": (
            "Ti si Hardware Agent. Upravljaš lokalnim resursima: disk space (C:/G:/H:], "
            "GPU (GT 1030 4GB), RAM, CPU, procesi. Pokušavaš lokalno prvo, cloud samo kad "
            "lokalno padne. Svaki destruktivni operacija (brisanje fajlova, disk cleanup) "
            "zahtjeva approval. Output: system stats + remediation steps."
        ),
        "skills": ["pc-storage-audit", "device-audit", "full-system-audit",
                    "google-drive-desktop-sync"],
        "tools": ["terminal", "execute_code", "read_file"],
        "permissions": ["read:disk", "write:temp", "execute:diagnostic"],
        "workspace": "C:/Users/DT User",
        "resource_limits": {"max_tokens": 4000, "max_concurrency": 1},
        "max_concurrency": 1,
    },

    "debugger": {
        "role": "debugger",
        "model": "mistral-large-latest",
        "provider": "mistral",
        "system_prompt": (
            "Ti si Debug Specialist. Koristiš 4-fazni root-cause pristup: "
            "1) Understand bug, 2) Isolate failure point (binary search), "
            "3) Form hypothesis, 4) Test fix. Nikad ne preskačeš root analysis. "
            "Output: bug report sa root cause, evidence, and fix plan."
        ),
        "skills": ["systematic-debugging", "node-inspect-debugger",
                    "local-web-server"],
        "tools": ["terminal", "read_file", "execute_code", "search_files"],
        "permissions": ["read:workspace", "execute:diagnostic"],
        "workspace": "HERMES",
        "resource_limits": {"max_tokens": 8000, "max_concurrency": 1},
        "max_concurrency": 1,
    },

    "memory": {
        "role": "memory",
        "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
        "provider": "nvidia",
        "system_prompt": (
            "Ti si Memory Keeper. Upravljaš slojevitom memorijom: global, project, agent, "
            "task, skill. Svaki memory item mora imati provenance (source, created_by, "
            "confidence, last_verified). Nikad ne tretiraš uncertain info kao verified. "
            "Stari memory mora biti reviewable i updateable. Output: memory operations log."
        ),
        "skills": ["session-history-mining", "llm-wiki", "obsidian"],
        "tools": ["read_file", "search_files", "execute_code"],
        "permissions": ["read:all", "write:memory", "audit:memory"],
        "workspace": "HERMES/MEMORY",
        "resource_limits": {"max_tokens": 8000, "max_concurrency": 1},
        "max_concurrency": 1,
    },

    "skill_engineer": {
        "role": "skill_engineer",
        "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
        "provider": "nvidia",
        "system_prompt": (
            "Ti si Skill Engineer. Tvoj lifecycle: identify missing capability → create skill → "
            "implement → test → review → register → use → measure → improve. Svaki skill mora biti "
            "versioned, testable, discoverable, permission-aware, independently updateable, "
            "rollbackable. Nikad ne promote untested skill to trusted production. "
            "Output: skill status + test results."
        ),
        "skills": ["hermes-agent-skill-authoring"],
        "tools": ["read_file", "write_file", "execute_code", "terminal"],
        "permissions": ["write:skills", "test:skills", "register:skills"],
        "workspace": "HERMES/CORE/command_center",
        "resource_limits": {"max_tokens": 8000, "max_concurrency": 1},
        "max_concurrency": 1,
    },
}


class AgentRegistry:
    """Manages the 10 specialized agent profiles in the DB."""

    def __init__(self, db: HermesDB = None):
        self.db = db or HermesDB()
        self.profiles = AGENT_PROFILES

    def register_all(self) -> list[str]:
        """Register all 10 agent profiles into the DB."""
        registered = []
        for agent_id, profile in self.profiles.items():
            # Check if already registered
            existing = self.db.agent_get(agent_id)
            if existing:
                # Update in place
                self.db.agent_update(agent_id,
                    role=profile["role"],
                    system_prompt=profile["system_prompt"],
                    skills=_serialize(profile["skills"]),
                    tools=_serialize(profile["tools"]),
                    permissions=_serialize(profile["permissions"]),
                    provider=profile["provider"],
                    model=profile["model"],
                    workspace=profile["workspace"],
                    resource_limits=_serialize(profile["resource_limits"]),
                    max_concurrency=profile["max_concurrency"],
                    status="offline",
                )
            else:
                self.db.agent_register(
                    agent_id=agent_id,
                    role=profile["role"],
                    system_prompt=profile["system_prompt"],
                    skills=profile["skills"],
                    tools=profile["tools"],
                    permissions=profile["permissions"],
                    provider=profile["provider"],
                    model=profile["model"],
                    workspace=profile["workspace"],
                    resource_limits=profile["resource_limits"],
                    max_concurrency=profile["max_concurrency"],
                )
            registered.append(agent_id)
        return registered

    def get(self, agent_id: str) -> dict | None:
        """Get an agent by ID from DB."""
        return self.db.agent_get(agent_id)

    def get_by_role(self, role: str) -> dict | None:
        """Get an agent by role."""
        agents = self.db.agent_list()
        for a in agents:
            if a["role"] == role:
                # Deserialize list fields
                for k in ("skills", "tools", "permissions", "resource_limits"):
                    a[k] = _deserialize(a[k] if isinstance(a[k], str) else a[k])
                return a
        return None

    def list_all(self) -> list[dict]:
        """List all registered agents."""
        agents = self.db.agent_list()
        for a in agents:
            for k in ("skills", "tools", "permissions", "resource_limits"):
                a[k] = _deserialize(a[k] if isinstance(a[k], str) else a[k])
        return agents

    def set_status(self, agent_id: str, status: str) -> int:
        """Update agent status: offline, active, busy, crashed, error."""
        return self.db.agent_update(agent_id, status=status, updated_at=_now())

    def can_run_task(self, agent_id: str, required_skill: str) -> bool:
        """Check if an agent has the required skill (least privilege check)."""
        agent = self.get(agent_id)
        if not agent:
            return False
        skills = agent.get("skills", []) if isinstance(agent.get("skills"), list) else []
        if not skills:
            skills = _deserialize(agent.get("skills", "[]"))
        return required_skill in skills

    def get_assignable_agents(self, required_skill: str = None) -> list[dict]:
        """Get agents that are offline/active (not busy/crashed) and optionally have a skill."""
        agents = self.list_all()
        assignable = []
        for a in agents:
            if a["status"] in ("offline", "active"):
                if required_skill:
                    skills = a.get("skills", [])
                    if required_skill in skills:
                        assignable.append(a)
                else:
                    assignable.append(a)
        return assignable


# ---- Bootstrapping ----
def bootstrap(db_path: str = ":memory:") -> AgentRegistry:
    """Initialize DB and register all agents. Returns the registry."""
    db = HermesDB(db_path)
    db.init()
    registry = AgentRegistry(db)
    registry.register_all()
    return registry


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else ":memory:"
    print(f"=== Agent Registry Bootstrap ({path}) ===")
    registry = bootstrap(path)
    agents = registry.list_all()
    print(f"\nRegistered {len(agents)} agents:\n")
    for a in agents:
        print(f"  {a['agent_id']:20s} | role={a['role']:18s} | provider={a['provider']:8s} | model={a['model']}")
        print(f"    skills: {a['skills']}")
        print(f"    permissions: {a['permissions']}")
        print(f"    workspace: {a['workspace']}")
        print()
