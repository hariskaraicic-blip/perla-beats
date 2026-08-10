# Security Template: Threat Model Template

**Version:** 1.0
**Project:** {{PROJECT_NAME}}
**Date:** {{DATE}}
**Author:** {{AUTHOR}}
**Reviewer:** {{REVIEWER}}

---

## OVERVIEW

**System:** {{SYSTEM_NAME}}
**Scope:** {{SCOPE}}
**Data Classification:** {{CLASSIFICATION}}
**Threat Model Version:** {{VERSION}}

---

## SYSTEM DESCRIPTION

### Architecture Overview
```
{{ARCHITECTURE_DIAGRAM}}
```

### Data Flow
```
{{DATA_FLOW_DIAGRAM}}
```

### Trust Boundaries
| Boundary | Description | Trust Level |
|----------|-------------|-------------|
| {{BOUNDARY_1}} | {{DESC_1}} | {{TRUST_1}} |
| {{BOUNDARY_2}} | {{DESC_2}} | {{TRUST_2}} |

---

## ASSETS

| Asset | Classification | Location | Sensitivity |
|-------|----------------|----------|-------------|
| {{ASSET_1}} | {{CLASS_1}} | {{LOC_1}} | {{SENS_1}} |
| {{ASSET_2}} | {{CLASS_2}} | {{LOC_2}} | {{SENS_2}} |

---

## THREAT ACTORS

| Actor | Motivation | Capability | Access |
|-------|------------|------------|--------|
| {{ACTOR_1}} | {{MOTIV_1}} | {{CAP_1}} | {{ACCESS_1}} |
| {{ACTOR_2}} | {{MOTIV_2}} | {{CAP_2}} | {{ACCESS_2}} |

---

## THREAT MODEL (STRIDE)

### Spoofing
| Threat ID | Threat | Impact | Likelihood | Mitigation |
|-----------|--------|--------|------------|------------|
| T-SPOOF-01 | {{THREAT_1}} | {{IMP_1}} | {{LIKE_1}} | {{MIT_1}} |
| T-SPOOF-02 | {{THREAT_2}} | {{IMP_2}} | {{LIKE_2}} | {{MIT_2}} |

### Tampering
| Threat ID | Threat | Impact | Likelihood | Mitigation |
|-----------|--------|--------|------------|------------|
| T-TAMP-01 | {{THREAT_1}} | {{IMP_1}} | {{LIKE_1}} | {{MIT_1}} |

### Repudiation
| Threat ID | Threat | Impact | Likelihood | Mitigation |
|-----------|--------|--------|------------|------------|
| T-REP-01 | {{THREAT_1}} | {{IMP_1}} | {{LIKE_1}} | {{MIT_1}} |

### Information Disclosure
| Threat ID | Threat | Impact | Likelihood | Mitigation |
|-----------|--------|--------|------------|------------|
| T-INFO-01 | {{THREAT_1}} | {{IMP_1}} | {{LIKE_1}} | {{MIT_1}} |

### Denial of Service
| Threat ID | Threat | Impact | Likelihood | Mitigation |
|-----------|--------|--------|------------|------------|
| T-DOS-01 | {{THREAT_1}} | {{IMP_1}} | {{LIKE_1}} | {{MIT_1}} |

### Elevation of Privilege
| Threat ID | Threat | Impact | Likelihood | Mitigation |
|-----------|--------|--------|------------|------------|
| T-EOP-01 | {{THREAT_1}} | {{IMP_1}} | {{LIKE_1}} | {{MIT_1}} |

---

## ATTACK SURFACE

### External Interfaces
| Interface | Protocol | Authentication | Encryption |
|-----------|----------|----------------|------------|
| {{IFACE_1}} | {{PROTO_1}} | {{AUTH_1}} | {{ENC_1}} |

### Data Stores
| Store | Classification | Encryption | Access Control |
|-------|----------------|------------|----------------|
| {{STORE_1}} | {{CLASS_1}} | {{ENC_1}} | {{ACCESS_1}} |

---

## SECURITY REQUIREMENTS

### Authentication
- [ ] Multi-factor authentication
- [ ] Password complexity
- [ ] Account lockout
- [ ] Session management
- [ ] Token rotation

### Authorization
- [ ] Role-based access control
- [ ] Attribute-based access
- [ ] Least privilege
- [ ] Segregation of duties

### Data Protection
- [ ] Encryption at rest
- [ ] Encryption in transit
- [ ] Key management
- [ ] Data retention
- [ ] Secure disposal

### Monitoring & Logging
- [ ] Audit logging
- [ ] Security event monitoring
- [ ] Alerting
- [ ] Incident response

---

## MITIGATION TRACKING

| Threat ID | Mitigation | Status | Owner | Target Date |
|-----------|------------|--------|-------|-------------|
| T-SPOOF-01 | {{MIT_1}} | {{STATUS_1}} | {{OWNER_1}} | {{DATE_1}} |
| T-TAMP-01 | {{MIT_1}} | {{STATUS_1}} | {{OWNER_1}} | {{DATE_1}} |

---

## RESIDUAL RISK

| Threat ID | Residual Risk | Acceptance | Justification |
|-----------|---------------|------------|---------------|
| T-SPOOF-01 | {{RISK_1}} | {{ACCEPT_1}} | {{JUST_1}} |

---

## SIGN-OFF

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Security Lead | {{SEC_LEAD}} | | |
| Architect | {{ARCHITECT}} | | |
| Product Owner | {{PO}} | | |

---

**Completed:** {{COMPLETION_DATE}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)