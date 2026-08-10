# Recovery Plan Template

**Version:** 1.0
**Plan ID:** REC-{{XXX}}
**Date:** {{DATE}}
**Author:** {{AUTHOR}}
**Status:** Draft | Active | Archived

---

## OVERVIEW

**System:** {{SYSTEM_NAME}}
**Criticality:** Tier 1 | Tier 2 | Tier 3
**RPO:** {{RPO}} (Recovery Point Objective)
**RTO:** {{RTO}} (Recovery Time Objective)

---

## SYSTEM ARCHITECTURE

### Components
| Component | Technology | Criticality | RPO | RTO |
|-----------|------------|-------------|-----|-----|
| {{COMPONENT_1}} | {{TECH_1}} | {{CRIT_1}} | {{RPO_1}} | {{RTO_1}} |
| {{COMPONENT_2}} | {{TECH_2}} | {{CRIT_2}} | {{RPO_2}} | {{RTO_2}} |

### Dependencies
| Component | Depends On | Type |
|-----------|------------|------|
| {{COMP_1}} | {{DEP_1}} | {{TYPE_1}} |

---

## FAILURE SCENARIOS

| Scenario | Likelihood | Impact | Detection | Recovery |
|----------|------------|--------|-----------|----------|
| {{SCENARIO_1}} | {{LIKE_1}} | {{IMP_1}} | {{DET_1}} | {{REC_1}} |
| {{SCENARIO_2}} | {{LIKE_2}} | {{IMP_2}} | {{DET_2}} | {{REC_2}} |

---

## BACKUP STRATEGY

### Backup Schedule
| Data | Frequency | Retention | Location | Encryption |
|------|-----------|-----------|----------|------------|
| {{DATA_1}} | {{FREQ_1}} | {{RET_1}} | {{LOC_1}} | {{ENC_1}} |

### Backup Verification
- [ ] Daily automated restore test
- [ ] Weekly full restore test
- [ ] Monthly DR drill
- [ ] Quarterly full failover test

---

## RECOVERY PROCEDURES

### Scenario 1: {{SCENARIO_NAME}}
**Trigger:** {{TRIGGER_CONDITION}}
**RTO:** {{RTO}}
**RPO:** {{RPO}}

**Steps:**
1. {{STEP_1}}
2. {{STEP_2}}
3. {{STEP_3}}

**Validation:**
- [ ] {{VALIDATION_1}}
- [ ] {{VALIDATION_2}}

**Rollback:**
1. {{ROLLBACK_STEP_1}}

---

## CONTACT INFORMATION

| Role | Name | Phone | Email | Slack |
|------|------|-------|-------|-------|
| Incident Commander | {{IC_NAME}} | {{IC_PHONE}} | {{IC_EMAIL}} | {{IC_SLACK}} |
| Database Admin | {{DBA_NAME}} | {{DBA_PHONE}} | {{DBA_EMAIL}} | {{DBA_SLACK}} |
| DevOps Lead | {{DEVOPS_NAME}} | {{DEVOPS_PHONE}} | {{DEVOPS_EMAIL}} | {{DEVOPS_SLACK}} |
| Security Lead | {{SEC_NAME}} | {{SEC_PHONE}} | {{SEC_EMAIL}} | {{SEC_SLACK}} |

---

## ESCALATION PATH

1. **Level 1:** On-call Engineer (0-15 min)
2. **Level 2:** Team Lead (15-30 min)
3. **Level 3:** Engineering Manager (30-60 min)
4. **Level 4:** CTO/CISO (60+ min)

---

## COMMUNICATION PLAN

### Internal
- [ ] Slack #incidents channel
- [ ] Email to engineering@
- [ ] Status page update

### External
- [ ] Status page
- [ ] Customer notification (if needed)
- [ ] Social media (if major)

---

## POST-INCIDENT

- [ ] Incident timeline documented
- [ ] Root cause analysis (RCA)
- [ ] Action items created
- [ ] Postmortem published
- [ ] Action items tracked to completion

---

## TESTING SCHEDULE

| Test | Frequency | Last Run | Next Due | Status |
|------|-----------|----------|----------|--------|
| Backup Restore | Weekly | {{LAST_RESTORE}} | {{NEXT_RESTORE}} | {{RESTORE_STATUS}} |
| DR Drill | Quarterly | {{LAST_DRILL}} | {{NEXT_DRILL}} | {{DRILL_STATUS}} |
| Failover Test | Monthly | {{LAST_FAILOVER}} | {{NEXT_FAILOVER}} | {{FAILOVER_STATUS}} |

---

## REVISION HISTORY

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | {{DATE}} | {{AUTHOR}} | Initial version |

---

**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)