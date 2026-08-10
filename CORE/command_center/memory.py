#!/usr/bin/env python3
"""
HERMES Command Center — Memory System

Per spec §12: Layered memory.
  GLOBAL MEMORY  — system-wide facts (shared across all)
  PROJECT MEMORY — per-project knowledge
  AGENT MEMORY  — per-agent context
  TASK MEMORY   — per-task artifacts and context
  SKILL MEMORY  — per-skill documentation and examples

Every memory item has provenance: source, created_by, confidence, last_verified.
Old memory must be reviewable and updateable.
Never treat uncertain information as verified fact.
"""
import os
import sys
from datetime import datetime, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid, _serialize, _deserialize


MEMORY_LAYERS = {"global", "project", "agent", "task", "skill"}

# Confidence levels per spec §7 (Soul & Character)
CONFIDENCE_LEVELS = {
    "confirmed": 1.0,
    "high": 0.8,
    "probable": 0.6,
    "uncertain": 0.4,
    "unknown": 0.2,
}


class MemoryEngine:
    """
    Layered memory system with provenance tracking.
    """

    def __init__(self, db: HermesDB = None, event_bus=None):
        self.db = db or HermesDB()
        self.event_bus = event_bus

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "memory", aggregate_id, payload)

    def create(self, content: str, layer: str = "global",
               source: str = "", created_by: str = "",
               confidence: float = 0.5,
               related_goal: str = None, related_task: str = None,
               provenance: dict = None) -> str:
        """
        Create a memory item.
        
        layer: global | project | agent | task | skill
        confidence: 0.0-1.0 (use CONFIDENCE_LEVELS)
        """
        if layer not in MEMORY_LAYERS:
            layer = "global"
        if provenance is None:
            provenance = {}
        prov = dict(provenance)
        prov["created_at"] = _now()
        prov["source"] = source
        if created_by:
            prov["created_by"] = created_by

        mid = self.db.memory_create(
            content=content, layer=layer, source=source,
            created_by=created_by, confidence=confidence,
            related_goal=related_goal, related_task=related_task,
            provenance=prov,
        )
        self._emit("memory.created", mid, {
            "layer": layer, "confidence": confidence,
        })
        self.db.audit_log(actor=created_by or "system", action="memory.create",
                          target=mid, details={"layer": layer}, outcome="success")
        return mid

    def get(self, memory_id: str) -> Optional[dict]:
        return self.db.memory_get(memory_id)

    def update(self, memory_id: str, **fields) -> int:
        """
        Update a memory item. Tracks last_verified timestamp.
        """
        if "provenance" in fields and isinstance(fields["provenance"], dict):
            prov = fields["provenance"]
            prov["last_updated"] = _now()
            fields["provenance"] = _serialize(prov)
        if "last_verified" not in fields:
            fields["last_verified"] = _now()
        fields["confidence"] = fields.get("confidence", 0.5)
        result = self.db.memory_update(memory_id, **fields)
        self._emit("memory.updated", memory_id, {"fields": list(fields.keys())})
        return result

    def delete(self, memory_id: str) -> int:
        """Delete a memory item."""
        conn = self.db._conn()
        with self.db._lock:
            cur = conn.execute("DELETE FROM memories WHERE memory_id = ?", (memory_id,))
            conn.commit()
        self._emit("memory.deleted", memory_id, {})
        self.db.audit_log(actor="system", action="memory.delete",
                          target=memory_id, outcome="success")
        return cur.rowcount

    def search(self, layer: str = None, related_goal: str = None,
               related_task: str = None, min_confidence: float = 0.0,
               query: str = None) -> list[dict]:
        """
        Search memories by layer, relation, confidence, or content query.
        Only returns memories with confidence >= min_confidence
        (never treat uncertain as verified — spec §12).
        """
        results = self.db.memory_search(
            layer=layer, related_goal=related_goal,
            related_task=related_task, min_confidence=min_confidence,
        )
        if query:
            query_lower = query.lower()
            results = [m for m in results if query_lower in m.get("content", "").lower()]
        return results

    def verify(self, memory_id: str, verified_by: str, confidence: float = 1.0) -> bool:
        """
        Mark a memory as verified.
        Updates last_verified and confidence.
        """
        m = self.get(memory_id)
        if not m:
            return False
        prov = _deserialize(m.get("provenance", "{}"))
        if not isinstance(prov, dict):
            prov = {}
        prov["last_verified_by"] = verified_by
        prov["verification_count"] = prov.get("verification_count", 0) + 1
        self.update(memory_id,
            confidence=confidence,
            last_verified=_now(),
            provenance=prov,
        )
        self._emit("memory.verified", memory_id, {
            "verified_by": verified_by, "confidence": confidence,
        })
        return True

    def get_verified(self, layer: str = None, related_goal: str = None) -> list[dict]:
        """Get only verified memories (confidence >= 0.8)."""
        return self.search(
            layer=layer, related_goal=related_goal, min_confidence=0.8,
        )

    def get_by_layer(self, layer: str, min_confidence: float = 0.0) -> list[dict]:
        """Get all memories in a layer."""
        return self.search(layer=layer, min_confidence=min_confidence)

    def get_for_task(self, task_id: str, min_confidence: float = 0.0) -> list[dict]:
        """Get all memories related to a task."""
        return self.search(related_task=task_id, min_confidence=min_confidence)

    def get_for_goal(self, goal_id: str, min_confidence: float = 0.0) -> list[dict]:
        """Get all memories related to a goal."""
        return self.search(related_goal=goal_id, min_confidence=min_confidence)

    def review_stale(self, age_hours: int = 24) -> list[dict]:
        """
        Find memories that haven't been verified in a while.
        Returns memories older than age_hours since last_verified.
        """
        cutoff = (datetime.now(timezone.utc) - 
                  __import__("datetime").timedelta(hours=age_hours)).isoformat()
        rows = self.db._query(
            "SELECT * FROM memories WHERE "
            "(last_verified = '' OR last_verified < ? OR last_verified IS NULL) "
            "AND confidence < 0.8 ORDER BY confidence ASC, created_at DESC LIMIT 50",
            (cutoff,)
        )
        return [dict(r) for r in rows]

    def sync_from_existing(self) -> int:
        """
        Import existing HERMES memory files into the DB.
        Looks for MEMORY.md, USER.md in profile directories.
        """
        count = 0
        search_paths = [
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "hermes", "profiles", "moj", "memories"),
            os.path.join(os.environ.get("USERPROFILE", ""), "HERMES", "MEMORY"),
        ]
        for spath in search_paths:
            if not os.path.isdir(spath):
                continue
            for fname in os.listdir(spath):
                if fname.endswith(".md") and fname != "MEMORY.md.lock":
                    try:
                        fpath = os.path.join(spath, fname)
                        with open(fpath, encoding="utf-8") as f:
                            content = f.read()
                        self.create(
                            content=content[:5000],  # truncate large files
                            layer="global",
                            source=f"existing:{fname}",
                            created_by="system",
                            confidence=CONFIDENCE_LEVELS["probable"],
                            provenance={"imported_from": fpath},
                        )
                        count += 1
                    except Exception:
                        continue
        return count
