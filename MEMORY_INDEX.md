# MEMORY_INDEX.md

**HERMES HQ Memory Catalog**
**Generated:** 2026-08-01
**Status:** Empty - Ready for persistent memory

---

## MEMORY CATEGORIES

### SESSION MEMORY

| Entry | Path | Session | Date | Status |
|-------|------|---------|------|--------|
| *Empty* | `MEMORY/session/session_YYYYMMDD.md` | | | |

### PROJECT CONTEXT

| Project | Path | Key Decisions | Status |
|---------|------|---------------|--------|
| AIOS | `MEMORY/projects/AIOS.md` | | Empty |
| atlas500 | `MEMORY/projects/atlas500.md` | Fresh git init, pnpm install done | Empty |
| atlas-os | `MEMORY/projects/atlas-os.md` | | Empty |
| OmniRoute | `MEMORY/projects/OmniRoute.md` | 219 commits behind origin | Empty |
| odysseus | `MEMORY/projects/odysseus.md` | | Empty |
| superpowers | `MEMORY/projects/superpowers.md` | | Empty |

### DECISIONS

| Decision | Path | Context | Date | Status |
|----------|------|---------|------|--------|
| *Empty* | `MEMORY/decisions/DEC-YYYYMMDD-XXX.md` | | | |

### PATTERNS

| Pattern | Path | Context | Status |
|---------|------|---------|--------|
| *Empty* | `MEMORY/patterns/PATTERN-XXX.md` | | Empty |

### BLOCKERS

| Blocker | Path | Project | Resolution | Status |
|---------|------|---------|------------|--------|
| *Empty* | `MEMORY/blockers/BLK-XXX.md` | | | Empty |

### USER PREFERENCES

| Preference | Path | Value | Status |
|------------|------|-------|--------|
| Golden Baseline | `MEMORY/preferences/baseline.md` | v1.0 locked | Active |
| Project Priority | `MEMORY/preferences/priority.md` | AIOS, atlas500, OmniRoute, atlas-os, odysseus, superpowers | Active |
| Development Mode | `MEMORY/preferences/dev-mode.md` | Incremental only | Active |

### CONTEXT

| Context | Path | Description | Status |
|---------|------|-------------|--------|
| Baseline Creation | `MEMORY/context/baseline-creation.md` | Full cleanup history | Empty |
| Current Sprint | `MEMORY/context/current-sprint.md` | | Empty |
| Next Actions | `MEMORY/context/next-actions.md` | | Empty |

---

## MEMORY ENTRY FORMAT

```markdown
# [Memory Title]

**Type:** [Session/Decision/Pattern/Blocker/Preference/Context]
**Created:** YYYY-MM-DD
**Project:** [Project or Global]
**Tags:** [tag1, tag2, tag3]

---

# [Memory Title]

## CONTEXT
What led to this memory.

## DETAILS
Key information to remember.

## IMPLICATIONS
How this affects future work.

## RELATED
- Related memory 1
- Related memory 2

---

*Memory Version: 1.0 | Baseline: v1.0+*
```

---

## MEMORY NAMING CONVENTION

```
[category]-[name].md
```

Examples:
- `sessions/session_20260801.md`
- `decisions/DEC-20260801-001.md`
- `patterns/react-component-structure.md`
- `blockers/BLK-atlas500-git-init.md`
- `preferences/baseline-locked.md`

---

## MEMORY REGISTRY

| Memory File | Category | Project | Date | Status |
|-------------|----------|---------|------|--------|
| *Empty* | | | | |

---

## RETENTION POLICY

| Category | Retention |
|----------|-----------|
| Sessions | 90 days |
| Decisions | Permanent |
| Patterns | Permanent |
| Blockers | Until resolved + 30 days |
| Preferences | Permanent |
| Context | 30 days |

---

**Auto-update:** Run after adding any memory entry
**Location:** `MEMORY_INDEX.md`