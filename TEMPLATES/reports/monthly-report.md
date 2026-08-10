# Monthly Report Template

**Version:** 1.0
**Month:** {{MONTH_NAME}} {{YEAR}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## EXECUTIVE SUMMARY

{{EXECUTIVE_SUMMARY}}

---

## KEY METRICS

| Metric | Current | Last Month | Change | Trend |
|--------|---------|------------|--------|-------|
| Disk Usage | {{DISK_USED}} GB | {{PREV_USED}} GB | {{DISK_CHANGE}} | {{DISK_TREND}} |
| Free Space | {{DISK_FREE}} GB | {{PREV_FREE}} GB | {{FREE_CHANGE}} | {{FREE_TREND}} |
| Active Projects | {{ACTIVE_PROJECTS}} | {{PREV_PROJECTS}} | {{PROJ_CHANGE}} | {{PROJ_TREND}} |
| Total Commits | {{TOTAL_COMMITS}} | {{PREV_COMMITS}} | {{COMMIT_CHANGE}} | {{COMMIT_TREND}} |
| PRs Merged | {{PRS_MERGED}} | {{PREV_PRS}} | {{PR_CHANGE}} | {{PR_TREND}} |
| CI/CD Success Rate | {{CI_SUCCESS}}% | {{PREV_CI}}% | {{CI_CHANGE}} | {{CI_TREND}} |

---

## PROJECT HEALTH OVERVIEW

| Project | Health Score | Status | Key Metrics |
|---------|--------------|--------|-------------|
| AIOS | {{AIOS_SCORE}}/100 | {{AIOS_STATUS}} | {{AIOS_METRICS}} |
| atlas500 | {{ATLAS_SCORE}}/100 | {{ATLAS_STATUS}} | {{ATLAS_METRICS}} |
| atlas-os | {{ATLASOS_SCORE}}/100 | {{ATLASOS_STATUS}} | {{ATLASOS_METRICS}} |
| OmniRoute | {{OMNI_SCORE}}/100 | {{OMNI_STATUS}} | {{OMNI_METRICS}} |
| odysseus | {{ODYSSEUS_SCORE}}/100 | {{ODYSSEUS_STATUS}} | {{ODYSSEUS_METRICS}} |
| superpowers | {{SUPER_SCORE}}/100 | {{SUPER_STATUS}} | {{SUPER_METRICS}} |

---

## DEVELOPMENT VELOCITY

| Metric | This Month | Last Month | 3-Month Avg | Trend |
|--------|------------|------------|-------------|-------|
| Total Commits | {{COMMITS}} | {{PREV_COMMITS}} | {{AVG_COMMITS}} | {{COMMIT_TREND}} |
| Lines Added | {{LINES_ADDED}} | {{PREV_ADDED}} | {{AVG_ADDED}} | {{ADDED_TREND}} |
| Lines Removed | {{LINES_REMOVED}} | {{PREV_REMOVED}} | {{AVG_REMOVED}} | {{REMOVED_TREND}} |
| PRs Opened | {{PRS_OPENED}} | {{PREV_PRS_OPENED}} | {{AVG_PRS_OPENED}} | {{PRS_OPENED_TREND}} |
| PRs Merged | {{PRS_MERGED}} | {{PREV_MERGED}} | {{AVG_MERGED}} | {{MERGED_TREND}} |
| PR Cycle Time (hrs) | {{PR_CYCLE}}h | {{PREV_CYCLE}}h | {{AVG_CYCLE}}h | {{CYCLE_TREND}} |

---

## CODE QUALITY

| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| Code Coverage | {{COVERAGE}}% | > 80% | {{COV_STATUS}} |
| Lint Errors | {{LINT_ERRORS}} | 0 | {{LINT_STATUS}} |
| Type Errors | {{TYPE_ERRORS}} | 0 | {{TYPE_STATUS}} |
| Security Issues | {{SEC_ISSUES}} | 0 | {{SEC_STATUS}} |
| Technical Debt Ratio | {{DEBT_RATIO}}% | < 5% | {{DEBT_STATUS}} |

---

## SECURITY POSTURE

| Check | Status | Findings | Trend |
|-------|--------|----------|-------|
| Dependency Vulnerabilities | {{DEP_VULN}} | {{DEP_COUNT}} | {{DEP_TREND}} |
| Container Vulnerabilities | {{CONTAINER_VULN}} | {{CONTAINER_COUNT}} | {{CONTAINER_TREND}} |
| Secret Leaks | {{SECRET_LEAKS}} | {{SECRET_COUNT}} | {{SECRET_TREND}} |
| SAST Findings | {{SAST_FINDINGS}} | {{SAST_COUNT}} | {{SAST_TREND}} |
| Dependency Freshness | {{DEP_FRESH}}% | > 90% | {{FRESH_STATUS}} |

---

## INFRASTRUCTURE HEALTH

| Component | Status | Uptime | Issues |
|-----------|--------|--------|--------|
| Git Server | {{GIT_STATUS}} | {{GIT_UPTIME}}% | {{GIT_ISSUES}} |
| CI/CD | {{CICD_STATUS}} | {{CICD_UPTIME}}% | {{CICD_ISSUES}} |
| Monitoring | {{MON_STATUS}} | {{MON_UPTIME}}% | {{MON_ISSUES}} |
| Backups | {{BACKUP_STATUS}} | {{BACKUP_LAST}} | {{BACKUP_ISSUES}} |
| Monitoring | {{MONITOR_STATUS}} | {{MONITOR_UPTIME}}% | {{MONITOR_ISSUES}} |

---

## BACKUP & RECOVERY

| Backup | Status | Size | Last Tested | RPO | RTO |
|--------|--------|------|-------------|-----|-----|
| node_modules | {{NODE_BAK}} | {{NODE_SIZE}} | {{NODE_TESTED}} | 24h | 1h |
| Nova mapa 2 | {{NOVA_BAK}} | {{NOVA_SIZE}} | {{NOVA_TESTED}} | 24h | 1h |
| Git Repos | {{GIT_BAK}} | {{GIT_SIZE}} | {{GIT_TESTED}} | 1h | 15m |
| Databases | {{DB_BAK}} | {{DB_SIZE}} | {{DB_TESTED}} | 1h | 30m |

---

## UPCOMING MILESTONES

| Milestone | Target Date | Status | Owner |
|-----------|-------------|--------|-------|
| {{MILESTONE_1}} | {{DATE_1}} | {{STATUS_1}} | {{OWNER_1}} |
| {{MILESTONE_2}} | {{DATE_2}} | {{STATUS_2}} | {{OWNER_2}} |
| {{MILESTONE_3}} | {{DATE_3}} | {{STATUS_3}} | {{OWNER_3}} |

---

## RISKS & MITIGATIONS

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| {{RISK_1}} | {{LIKELIHOOD_1}} | {{IMPACT_1}} | {{MITIGATION_1}} |
| {{RISK_2}} | {{LIKELIHOOD_2}} | {{IMPACT_2}} | {{MITIGATION_2}} |
| {{RISK_3}} | {{LIKELIHOOD_3}} | {{IMPACT_3}} | {{MITIGATION_3}} |

---

**Report Generated:** {{TIMESTAMP}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)