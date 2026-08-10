# REPORT_INDEX.md

**HERMES HQ Report Catalog**
**Generated:** 2026-08-01
**Status:** Empty - Ready for reports

---

## REPORT CATEGORIES

### SESSION LOGS

| Report | Path | Date | Session | Status |
|--------|------|------|---------|--------|
| *Empty* | `SESSION_LOGS/session_YYYYMMDD.md` | | | |

### PROJECT REPORTS

| Report | Path | Project | Date | Status |
|--------|------|---------|------|--------|
| *Empty* | `REPORTS/projects/<project>-report-YYYYMMDD.md` | | | |

### AUDIT REPORTS

| Audit Type | Path | Target | Date | Status |
|------------|------|--------|------|--------|
| Security Audit | `REPORTS/audits/security-YYYYMMDD.md` | | | Empty |
| SEO Audit | `REPORTS/audits/seo-YYYYMMDD.md` | | | Empty |
| Performance Audit | `REPORTS/audits/performance-YYYYMMDD.md` | | | Empty |
| Accessibility Audit | `REPORTS/audits/accessibility-YYYYMMDD.md` | | | Empty |
| Architecture Review | `REPORTS/audits/architecture-YYYYMMDD.md` | | | Empty |
| Dependency Audit | `REPORTS/audits/dependency-YYYYMMDD.md` | | | Empty |
| Code Quality | `REPORTS/audits/code-quality-YYYYMMDD.md` | | | Empty |
| Git Audit | `REPORTS/audits/git-YYYYMMDD.md` | | | Empty |

### MAINTENANCE REPORTS

| Report | Path | Period | Status |
|--------|------|--------|--------|
| Weekly Report | `REPORTS/maintenance/weekly-YYYYMMDD.md` | Weekly | Empty |
| Monthly Report | `REPORTS/maintenance/monthly-YYYYMMDD.md` | Monthly | Empty |
| Quarterly Report | `REPORTS/maintenance/quarterly-YYYYMMDD.md` | Quarterly | Empty |
| Annual Report | `REPORTS/maintenance/annual-YYYYMMDD.md` | Annual | Empty |

### RECOVERY REPORTS

| Report | Path | Trigger | Status |
|--------|------|---------|--------|
| Recovery Test | `REPORTS/recovery/test-YYYYMMDD.md` | Scheduled | Empty |
| Disaster Recovery | `REPORTS/recovery/disaster-YYYYMMDD.md` | Incident | Empty |

---

## REPORT NAMING CONVENTION

```
[category]-[type]-YYYYMMDD.md
```

Examples:
- `session_20260801.md`
- `projects/atlas500-report-20260801.md`
- `audits/security-20260801.md`
- `maintenance/weekly-20260801.md`

---

## REPORT STRUCTURE

Every report should follow this structure:

```markdown
# [Report Title]

**Version:** 1.0
**Created:** YYYY-MM-DD
**Category:** [Session/Project/Audit/Maintenance]
**Golden Baseline:** v1.0+

---

# [Report Title]

## EXECUTIVE SUMMARY
High-level summary.

## DETAILS
[Detailed findings]

## FINDINGS
- Finding 1
- Finding 2

## RECOMMENDATIONS
- Rec 1
- Rec 2

## NEXT ACTIONS
- Action 1
- Action 2

## METRICS
- Metric 1: Value
- Metric 2: Value

---

*Report Version: 1.0 | Baseline: v1.0+*
```

---

## REPORT REGISTRY

| Report File | Category | Target | Date | Status |
|-------------|----------|--------|------|--------|
| *Empty* | | | | |

---

**Auto-update:** Run after generating any report
**Location:** `REPORT_INDEX.md`