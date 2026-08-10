# Architecture Review Template

**Version:** 1.0
**Review ID:** ARCH-{{XXX}}
**Date:** {{DATE}}
**Reviewer:** {{REVIEWER}}
**Project:** {{PROJECT}}
**Status:** Draft | In Progress | Complete

---

## OVERVIEW

**System:** {{SYSTEM_NAME}}
**Version:** {{VERSION}}
**Scope:** Full system | Component: {{COMPONENT}}

---

## ARCHITECTURE OVERVIEW

### High-Level Diagram
```
{{ARCHITECTURE_DIAGRAM}}
```

### Components
| Component | Technology | Responsibility | Interfaces |
|-----------|------------|----------------|------------|
| {{COMP_1}} | {{TECH_1}} | {{RESP_1}} | {{IFACE_1}} |
| {{COMP_2}} | {{TECH_2}} | {{RESP_2}} | {{IFACE_2}} |

### Data Flow
```
{{DATA_FLOW_DIAGRAM}}
```

---

## ARCHITECTURE PRINCIPLES REVIEW

| Principle | Status | Evidence |
|-----------|--------|----------|
| Single Responsibility | {{SR_STATUS}} | {{SR_EVIDENCE}} |
| Open/Closed | {{OC_STATUS}} | {{OC_EVIDENCE}} |
| Liskov Substitution | {{LS_STATUS}} | {{LS_EVIDENCE}} |
| Interface Segregation | {{IS_STATUS}} | {{IS_EVIDENCE}} |
| Dependency Inversion | {{DI_STATUS}} | {{DI_EVIDENCE}} |
| Separation of Concerns | {{SOC_STATUS}} | {{SOC_EVIDENCE}} |
| Low Coupling | {{LC_STATUS}} | {{LC_EVIDENCE}} |
| High Cohesion | {{HC_STATUS}} | {{HC_EVIDENCE}} |

---

## QUALITY ATTRIBUTES

### Scalability
| Aspect | Current | Target | Status |
|--------|---------|--------|--------|
| Horizontal scaling | {{HS_CURRENT}} | {{HS_TARGET}} | {{HS_STATUS}} |
| Vertical scaling | {{VS_CURRENT}} | {{VS_TARGET}} | {{VS_STATUS}} |
| Statelessness | {{SS_CURRENT}} | {{SS_TARGET}} | {{SS_STATUS}} |
| Caching strategy | {{CS_CURRENT}} | {{CS_TARGET}} | {{CS_STATUS}} |

### Reliability
| Aspect | Current | Target | Status |
|--------|---------|--------|--------|
| Availability | {{AV_CURRENT}}% | {{AV_TARGET}}% | {{AV_STATUS}} |
| MTBF | {{MTBF_CURRENT}} | {{MTBF_TARGET}} | {{MTBF_STATUS}} |
| MTTR | {{MTTR_CURRENT}} | {{MTTR_TARGET}} | {{MTTR_STATUS}} |
| Error handling | {{EH_CURRENT}} | {{EH_TARGET}} | {{EH_STATUS}} |
| Graceful degradation | {{GD_CURRENT}} | {{GD_TARGET}} | {{GD_STATUS}} |

### Performance
| Aspect | Current | Target | Status |
|--------|---------|--------|--------|
| Latency (p99) | {{LAT_CURRENT}}ms | {{LAT_TARGET}}ms | {{LAT_STATUS}} |
| Throughput | {{TP_CURRENT}} req/s | {{TP_TARGET}} req/s | {{TP_STATUS}} |
| Latency budget | {{LB_CURRENT}}% | < 50% | {{LB_STATUS}} |

### Security
| Aspect | Current | Target | Status |
|--------|---------|--------|--------|
| Authentication | {{AUTH_CURRENT}} | {{AUTH_TARGET}} | {{AUTH_STATUS}} |
| Authorization | {{AUTHZ_CURRENT}} | {{AUTHZ_TARGET}} | {{AUTHZ_STATUS}} |
| Encryption | {{ENC_CURRENT}} | {{ENC_TARGET}} | {{ENC_STATUS}} |
| Audit logging | {{AL_CURRENT}} | {{AL_TARGET}} | {{AL_STATUS}} |

### Maintainability
| Aspect | Current | Target | Status |
|--------|---------|--------|--------|
| Code coverage | {{CC_CURRENT}}% | > 80% | {{CC_STATUS}} |
| Cyclomatic complexity | {{CCX_CURRENT}} | < 10 | {{CCX_STATUS}} |
| Coupling | {{COUP_CURRENT}} | Low | {{COUP_STATUS}} |
| Documentation | {{DOC_CURRENT}}% | > 80% | {{DOC_STATUS}} |

---

## TECHNOLOGY CHOICES

| Layer | Technology | Version | Justification | Alternatives |
|-------|------------|---------|---------------|--------------|
| Frontend | {{FE_TECH}} | {{FE_VER}} | {{FE_JUST}} | {{FE_ALT}} |
| Backend | {{BE_TECH}} | {{BE_VER}} | {{BE_JUST}} | {{BE_ALT}} |
| Database | {{DB_TECH}} | {{DB_VER}} | {{DB_JUST}} | {{DB_ALT}} |
| Cache | {{CA_TECH}} | {{CA_VER}} | {{CA_JUST}} | {{CA_ALT}} |
| Message Queue | {{MQ_TECH}} | {{MQ_VER}} | {{MQ_JUST}} | {{MQ_ALT}} |
| Orchestration | {{ORC_TECH}} | {{ORC_VER}} | {{ORC_JUST}} | {{ORC_ALT}} |
| Monitoring | {{MON_TECH}} | {{MON_VER}} | {{MON_JUST}} | {{MON_ALT}} |

---

## RISKS & MITIGATIONS

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| {{RISK_1}} | {{LIKE_1}} | {{IMP_1}} | {{MIT_1}} |
| {{RISK_2}} | {{LIKE_2}} | {{IMP_2}} | {{MIT_2}} |
| {{RISK_3}} | {{LIKE_3}} | {{IMP_3}} | {{MIT_3}} |

---

## RECOMMENDATIONS

| Priority | Recommendation | Effort | Impact |
|----------|----------------|--------|--------|
| High | {{REC_1}} | {{EFF_1}} | {{IMP_1}} |
| High | {{REC_2}} | {{EFF_2}} | {{IMP_2}} |
| Medium | {{REC_3}} | {{EFF_3}} | {{IMP_3}} |
| Low | {{REC_4}} | {{EFF_4}} | {{IMP_4}} |

---

## SIGN-OFF

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Architect | {{ARCHITECT}} | | |
| Tech Lead | {{TECH_LEAD}} | | |
| Security | {{SEC_LEAD}} | | |
| DevOps | {{DEVOPS_LEAD}} | | |

---

**Review Completed:** {{COMPLETION_TIMESTAMP}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)