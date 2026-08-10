# HERMES HQ - Master Documentation Hub

**Created:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)
**Status:** Active Workspace

---

## PURPOSE

HERMES HQ is the permanent operating environment for all future Hermes sessions. It stores workflows, prompts, templates, reports, and reusable engineering knowledge. This workspace follows the Golden Baseline v1.0 policy: immutable baseline, incremental development, zero reorganization.

---

## FOLDER STRUCTURE

```
HERMES/
├── MASTER_PROMPTS/          # Role-based master prompts
├── WORKFLOWS/               # Technology-specific workflows
│   ├── HTML/
│   ├── REACT/
│   ├── NEXTJS/
│   ├── VITE/
│   ├── NODE/
│   ├── PYTHON/
│   ├── AI/
│   ├── SEO/
│   ├── SECURITY/
│   ├── PERFORMANCE/
│   ├── UX/
│   ├── DATABASE/
│   ├── DEPLOYMENT/
│   ├── DEVOPS/
│   ├── TESTING/
│   └── GIT/
├── PROMPTS/                 # Reusable prompt library
├── REPORTS/                 # Generated reports
├── SESSION_LOGS/            # Session history
├── TEMPLATES/               # Reusable document templates
├── CHECKLISTS/              # Validation checklists
├── KNOWLEDGE/               # Engineering knowledge base
├── MEMORY/                  # Persistent memory
├── EXPORTS/                 # Export packages
├── ARCHIVE/                 # Archived materials
├── TOOLS/                   # Utility scripts
├── SCRIPTS/                 # Automation scripts
├── CONFIG/                  # Configuration files
└── PROJECT_TEMPLATES/       # Project scaffolding
```

---

## QUICK START

### Every Session
1. Read `MASTER_INDEX.md` (Golden Baseline)
2. Check `SESSION_LOGS/` for context
3. Use `WORKFLOWS/` for task-specific guidance
4. Apply `TEMPLATES/` for documentation
5. Generate `SESSION_LOGS/session_YYYYMMDD.md`

### Adding Content
- **Workflows** → `WORKFLOWS/<TECH>/`
- **Prompts** → `PROMPTS/` or `MASTER_PROMPTS/`
- **Templates** → `TEMPLATES/`
- **Reports** → `REPORTS/`
- **Knowledge** → `KNOWLEDGE/`

---

## GOLDEN BASELINE RULES (IMMUTABLE)

1. **Never modify** `SYSTEM_BASELINE_2026-08-01/`
2. **Never reorganize** existing folders
3. **Never delete** backups or baseline docs
3. **Always compare** against baseline first
4. **Only incremental** changes
4. **Verify** before destructive actions

---

## KEY REFERENCES

| Document | Location |
|----------|----------|
| Golden Baseline | `C:\Users\DT User\SYSTEM_BASELINE_2026-08-01\` |
| Master Index | `SYSTEM_BASELINE_2026-08-01\MASTER_INDEX.md` |
| Filesystem Snapshot | `SYSTEM_BASELINE_2026-08-01\FILESYSTEM_SNAPSHOT.md` |
| Project Index | `SYSTEM_BASELINE_2026-08-01\PROJECT_INDEX.md` |
| Recovery Guide | `SYSTEM_BASELINE_2026-08-01\RECOVERY_GUIDE.md` |

---

## ACTIVE PROJECTS (Priority Order)

| Priority | Project | Path | Stack |
|----------|---------|------|-------|
| 1 | AIOS | `projects/active/AIOS` | Python |
| 2 | atlas500 | `projects/active/atlas500` | Next.js/TypeScript |
| 3 | OmniRoute | `projects/active/OmniRoute` | TypeScript |
| 4 | atlas-os | `projects/active/atlas-os` | PowerShell |
| 5 | odysseus | `projects/active/odysseus` | TypeScript |
| 6 | superpowers | `projects/active/superpowers` | TypeScript |

---

## WORKSPACE MAINTENANCE

### Weekly
- Clean `SESSION_LOGS/` older than 30 days
- Verify `WORKFLOWS/` completeness
- Update `INDEX` files

### Monthly
- Audit `PROMPTS/` for relevance
- Refresh `TEMPLATES/` versions
- Validate `WORKFLOWS/` against current tech

---

## SESSION REPORTING

Every session MUST produce:
```
SESSION_LOGS/session_YYYYMMDD.md
```

Containing:
- Summary
- Files modified
- Git status
- Build status
- Warnings
- Next tasks

---

**HERMES HQ v1.0 — READY FOR OPERATIONS**