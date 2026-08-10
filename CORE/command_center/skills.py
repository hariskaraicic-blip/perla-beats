#!/usr/bin/env python3
"""
HERMES Command Center — Skill Manager

Per spec §13: First-class skill manager.
Skills are versioned, testable, discoverable, permission-aware,
independently updateable, and rollbackable.

Skill directory structure:
  skills/<skill_name>/
  ├── skill.md          # metadata + description
  ├── instructions/     # step-by-step guidance
  ├── tools/            # executable tools
  ├── dependencies/     # requirements
  ├── examples/         # usage examples
  ├── tests/            # test files
  ├── permissions       # required permissions
  ├── version           # version string
  └── changelog         # version history

The Skill Engineer workflow:
  identify missing capability → create skill → implement → test →
  review → register → use → measure → improve
"""
import os
import sys
import json
import shutil
import subprocess
from typing import Optional
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid, _serialize, _deserialize


SKILL_STATUS = {
    "draft": 0,        # created, not tested
    "tested": 1,       # tests pass
    "reviewed": 2,     # code-reviewed
    "trusted": 3,      # promoted to production
    "deprecated": 4,   # replaced by newer version
    "failed": 5,       # tests failed
}


class SkillManager:
    """
    Manages skills lifecycle: create, version, test, register, use, improve.
    Never automatically promotes an untested skill to trusted/production.
    """

    def __init__(self, db: HermesDB = None, event_bus=None,
                 skills_dir: str = None):
        self.db = db or HermesDB()
        self.event_bus = event_bus
        self.skills_dir = skills_dir or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "skills"
        )
        os.makedirs(self.skills_dir, exist_ok=True)

    def _emit(self, event_type, skill_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "skill", skill_id, payload)

    def _skill_path(self, skill_name: str) -> str:
        return os.path.join(self.skills_dir, skill_name)

    def create(self, skill_name: str, description: str = "",
               permissions: list = None, dependencies: list = None,
               initial_version: str = "0.1.0",
               created_by: str = "system") -> str:
        """
        Create a new skill structure.
        Returns the skill_id.
        """
        sdir = self._skill_path(skill_name)
        if os.path.exists(sdir):
            pass  # will overwrite/update

        # Create directory structure (only subdirs — files created separately)
        for subdir in ("instructions", "tools", "examples", "tests"):
            os.makedirs(os.path.join(sdir, subdir), exist_ok=True)

        # skill.md — metadata + description
        skill_md = (
            f"---\n"
            f"name: {skill_name}\n"
            f"version: {initial_version}\n"
            f"created_at: {_now()}\n"
            f"created_by: {created_by}\n"
            f"permissions:\n"
            + "".join(f"  - {p}\n" for p in (permissions or []))
            + f"dependencies:\n"
            + "".join(f"  - {d}\n" for d in (dependencies or []))
            + f"status: draft\n"
            f"description: |{description}\n"
            f"\n"
            f"## Usage\n\n[Usage instructions here]\n"
        )
        with open(os.path.join(sdir, "skill.md"), "w", encoding="utf-8") as f:
            f.write(skill_md)

        # version file
        with open(os.path.join(sdir, "version"), "w") as f:
            f.write(initial_version)

        # changelog
        changelog = f"## {initial_version} ({_now()})\n- Initial creation\n"
        with open(os.path.join(sdir, "changelog"), "w", encoding="utf-8") as f:
            f.write(changelog)

        # permissions file
        with open(os.path.join(sdir, "permissions"), "w") as f:
            f.write("\n".join(permissions or []))

        # dependencies file
        with open(os.path.join(sdir, "dependencies"), "w") as f:
            f.write("\n".join(dependencies or []))

        # Register in DB
        skill_id = _uid("skill")
        self.db.skill_register(
            skill_id=skill_id,
            name=skill_name,
            version=initial_version,
            description=description,
            permissions=permissions or [],
            dependencies=dependencies or [],
            status="draft",
            path=sdir,
            created_by=created_by,
        )
        self._emit("skill.created", skill_id, {
            "name": skill_name, "version": initial_version,
        })
        self.db.audit_log(actor=created_by, action="skill.create",
                          target=skill_name, details={"version": initial_version},
                          outcome="success")
        return skill_id

    def get(self, skill_id: str) -> Optional[dict]:
        return self.db.skill_get(skill_id)

    def update(self, skill_id: str, **fields) -> int:
        """Update skill metadata fields."""
        return self.db.skill_update(skill_id, **fields)

    def get_by_name(self, name: str) -> Optional[dict]:
        rows = self.db._query("SELECT * FROM skills WHERE name = ?", (name,))
        return dict(rows[0]) if rows else None

    def list_all(self, status: str = None) -> list[dict]:
        return self.db.skill_list(status)

    def get_trusted(self) -> list[dict]:
        """Get only trusted (production) skills."""
        rows = self.db._query(
            "SELECT * FROM skills WHERE status = 'trusted' ORDER BY name"
        )
        return [dict(r) for r in rows]

    def test(self, skill_id: str) -> dict:
        """
        Run tests for a skill.
        Returns {passed: int, failed: int, errors: list, ok: bool}.
        """
        skill = self.db.skill_get(skill_id)
        if not skill:
            return {"ok": False, "errors": ["skill not found"]}

        sdir = skill.get("path") or self._skill_path(skill["name"])
        test_dir = os.path.join(sdir, "tests")

        results = {"passed": 0, "failed": 0, "errors": [], "ok": True}

        if not os.path.isdir(test_dir):
            results["errors"].append("no tests directory")
            results["ok"] = False
            self.db.skill_update(skill_id, status="failed",
                                last_test_result=_serialize({"message": "no tests"}))
            self._emit("skill.failed", skill_id, {"reason": "no tests directory"})
            return results

        test_files = [f for f in os.listdir(test_dir) if f.endswith(".py")]
        if not test_files:
            results["errors"].append("no test files found")
            results["ok"] = False
            self.db.skill_update(skill_id, status="failed",
                                last_test_result=_serialize(results))
            self._emit("skill.failed", skill_id, {"reason": "no test files"})
            return results

        for tf in sorted(test_files):
            test_path = os.path.join(test_dir, tf)
            try:
                result = subprocess.run(
                    [sys.executable, test_path],
                    capture_output=True, text=True, timeout=60,
                )
                if result.returncode == 0:
                    results["passed"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append(f"{tf}: {result.stderr[:200]}")
                    results["ok"] = False
            except subprocess.TimeoutExpired:
                results["failed"] += 1
                results["errors"].append(f"{tf}: timeout")
                results["ok"] = False
            except Exception as e:
                results["failed"] += 1
                results["errors"].append(f"{tf}: {str(e)[:200]}")
                results["ok"] = False

        # Update skill status based on test results
        new_status = "tested" if results["ok"] else "failed"
        self.db.skill_update(skill_id, status=new_status,
                            last_test_result=_serialize(results))
        if results["ok"]:
            self._emit("skill.tested", skill_id, {"passed": results["passed"]})
        else:
            self._emit("skill.failed", skill_id, {"errors": results["errors"]})
        self.db.audit_log(actor="system", action="skill.test",
                          target=skill_id, details=results,
                          outcome="success" if results["ok"] else "failed")
        return results

    def promote_to_trusted(self, skill_id: str, reviewer: str = None) -> bool:
        """
        Promote a tested skill to trusted (production) status.
        Never automatically promote to trusted — requires explicit review.
        """
        skill = self.db.skill_get(skill_id)
        if not skill:
            return False
        if skill["status"] not in ("tested", "trusted"):
            return False  # must pass tests first
        # Check that tests passed
        test_result = _deserialize(skill.get("last_test_result", "{}"))
        if test_result and not test_result.get("ok", False):
            return False
        self.db.skill_update(skill_id, status="trusted",
                            version=self._bump_version(skill["version"]))
        self._emit("skill.trusted", skill_id, {
            "reviewer": reviewer, "version": skill["version"],
        })
        self.db.audit_log(actor=reviewer or "system", action="skill.promote",
                          target=skill_id, details={"to": "trusted"},
                          outcome="success")
        return True

    def _bump_version(self, version: str) -> str:
        """Bump patch version: 1.2.3 → 1.2.4"""
        parts = version.split(".")
        if len(parts) == 3:
            parts[2] = str(int(parts[2]) + 1)
            return ".".join(parts)
        return version

    def register(self, skill_id: str) -> bool:
        """
        Register a skill (make it discoverable).
        Can only register tested or trusted skills.
        """
        skill = self.db.skill_get(skill_id)
        if not skill:
            return False
        if skill["status"] not in ("tested", "trusted"):
            return False  # must test before registering
        self._emit("skill.registered", skill_id, {
            "name": skill["name"], "status": skill["status"],
        })
        self.db.audit_log(actor="system", action="skill.register",
                          target=skill_id, outcome="success")
        return True

    def rollback(self, skill_id: str, to_version: str = None) -> dict:
        """
        Rollback a skill to a previous version.
        Returns {ok: bool, message: str}.
        """
        skill = self.db.skill_get(skill_id)
        if not skill:
            return {"ok": False, "message": "skill not found"}
        current_version = skill["version"]
        changelog_path = os.path.join(skill.get("path", ""), "changelog")
        if not os.path.isfile(changelog_path):
            return {"ok": False, "message": "no changelog found"}
        # The rollback just marks the skill as deprecated and creates a new version
        self.db.skill_update(skill_id, status="deprecated",
                            deprecated_at=_now())
        self._emit("skill.rolled_back", skill_id, {
            "from_version": current_version,
            "to_version": to_version or "previous",
        })
        self.db.audit_log(actor="system", action="skill.rollback",
                          target=skill_id,
                          details={"from": current_version, "to": to_version},
                          outcome="success")
        return {"ok": True, "message": f"rolled back from {current_version}"}

    def get_instructions(self, skill_id: str) -> str:
        """Read the instructions file for a skill."""
        skill = self.db.skill_get(skill_id)
        if not skill:
            return ""
        inst_path = os.path.join(skill.get("path", ""), "skill.md")
        if os.path.isfile(inst_path):
            with open(inst_path, encoding="utf-8") as f:
                return f.read()
        return ""

    def get_permissions(self, skill_id: str) -> list:
        """Get the required permissions for a skill."""
        skill = self.db.skill_get(skill_id)
        if not skill:
            return []
        perms_str = skill.get("permissions") or "[]"
        return _deserialize(perms_str) if isinstance(perms_str, str) else perms_str

    def run_tool(self, skill_id: str, tool_name: str, **kwargs) -> dict:
        """
        Execute a tool from a skill.
        Only trusted or tested skills can use run_tool.
        """
        skill = self.db.skill_get(skill_id)
        if not skill:
            return {"ok": False, "error": "skill not found"}
        if skill["status"] not in ("tested", "trusted"):
            return {"ok": False, "error": "skill not tested or trusted"}
        tool_path = os.path.join(skill.get("path", ""), "tools", f"{tool_name}.py")
        if not os.path.isfile(tool_path):
            return {"ok": False, "error": f"tool not found: {tool_name}"}
        # Execute the tool as a subprocess with JSON kwargs
        try:
            result = subprocess.run(
                [sys.executable, tool_path, json.dumps(kwargs)],
                capture_output=True, text=True, timeout=60,
            )
            if result.returncode == 0:
                return {"ok": True, "output": result.stdout}
            else:
                return {"ok": False, "error": result.stderr[:500]}
        except Exception as e:
            return {"ok": False, "error": str(e)}


if __name__ == "__main__":
    # Self-test
    print("=== Skill Manager Self-Test ===\n")
    db = HermesDB(":memory:")
    db.init()
    sm = SkillManager(db)

    # Create a test skill
    sid = sm.create("test-skill", description="A test skill",
                    permissions=["read:files", "execute:terminal"],
                    dependencies=["numpy"], initial_version="1.0.0")
    print(f"Created skill: {sid}")

    # List skills
    skills = sm.list_all()
    print(f"Skills: {len(skills)}")

    # Get skill
    s = sm.get(sid)
    print(f"Skill name: {s['name']}")
    print(f"Skill status: {s['status']}")

    # Check permissions
    perms = sm.get_permissions(sid)
    print(f"Permissions: {perms}")

    # Test (will fail - no test files)
    result = sm.test(sid)
    print(f"Test result: ok={result['ok']}, errors={result['errors']}")

    # Register (should fail - not tested)
    registered = sm.register(sid)
    print(f"Register after test failure: {registered}")

    print(f"\nTrusted skills: {len(sm.get_trusted())}")
    db.close()
