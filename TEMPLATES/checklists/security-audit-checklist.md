# Security Audit Checklist Template

**Version:** 1.0
**Audit ID:** {{AUDIT_ID}}
**Date:** {{DATE}}
**Auditor:** {{AUDITOR}}
**Scope:** {{SCOPE}}

---

## APPLICATION SECURITY (OWASP TOP 10)

### A01: Broken Access Control
- [ ] Authorization checks on all endpoints
- [ ] Role-based access control (RBAC) implemented
- [ ] Object-level authorization enforced
- [ ] No IDOR vulnerabilities
- [ ] Admin functions protected
- [ ] Directory traversal prevented

### A02: Cryptographic Failures
- [ ] TLS 1.2+ enforced everywhere
- [ ] Strong cipher suites only
- [ ] HSTS header configured
- [ ] Certificate pinning (mobile)
- [ ] Secrets never in code/config
- [ ] Encryption at rest (AES-256)
- [ ] Key rotation policy
- [ ] Certificate transparency monitoring

### A03: Injection
- [ ] Parameterized queries everywhere
- [ ] ORM used (no raw SQL)
- [ ] Input validation on all inputs
- [ ] Output encoding for XSS prevention
- [ ] Command injection prevention
- [ ] LDAP injection prevention
- [ ] NoSQL injection prevention
- [ ] XSS protection headers

### A04: Insecure Design
- [ ] Threat modeling completed
- [ ] Security requirements documented
- [ ] Secure design patterns used
- [ ] Defense in depth implemented
- [ ] Fail-safe defaults
- [ ] Least privilege principle

### A05: Security Misconfiguration
- [ ] Secure defaults configured
- [ ] Unused features disabled
- [ ] Error messages generic
- [ ] Security headers present
- [ ] Default accounts disabled/changed
- [ ] Debug mode disabled in prod
- [ ] Directory listing disabled
- [ ] Server headers minimized

### A06: Vulnerable Components
- [ ] Dependency scanning automated
- [ ] No known critical/high vulns
- [ ] Dependency update policy
- [ ] SBOM generated
- [ ] License compliance checked
- [ ] Unused dependencies removed

### A07: Authentication Failures
- [ ] MFA enforced for admin
- [ ] Strong password policy
- [ ] Account lockout after failures
- [ ] Session management secure
- [ ] JWT tokens short-lived
- [ ] Refresh token rotation
- [ ] Password hashing (Argon2/bcrypt)
- [ ] Brute force protection

### A08: Software Integrity Failures
- [ ] CI/CD pipeline signed
- [ ] Container images signed
- [ ] SBOM generated
- [ ] Dependency verification
- [ ] Integrity checks in CI/CD
- [ ] Immutable artifacts

### A09: Logging Failures
- [ ] Security events logged
- [ ] Audit trail immutable
- [ ] Logs tamper-proof
- [ ] Alerting on anomalies
- [ ] Log retention policy
- [ ] PII not in logs

### A10: SSRF
- [ ] Outbound requests validated
- [ ] Allowlist for outbound
- [ ] Internal metadata blocked
- [ ] URL validation strict
- [ ] No raw user input in requests

---

## INFRASTRUCTURE SECURITY

### Network Security
- [ ] VPC/Network segmentation
- [ ] Security groups minimal
- [ ] WAF configured
- [ ] DDoS protection
- [ ] TLS 1.2+ everywhere
- [ ] Certificate management automated

### Container Security
- [ ] Base images minimal
- [ ] Non-root user
- [ ] Read-only filesystem
- [ ] No privileged containers
- [ ] Capabilities dropped
- [ ] Security contexts set
- [ ] Image scanning in CI/CD
- [ ] Admission controllers

### Kubernetes Security
- [ ] RBAC least privilege
- [ ] Network policies
- [ ] Pod security policies
- [ ] Admission controllers
- [ ] Secrets encrypted
- [ ] Audit logging enabled
- [ ] CIS benchmarks passing

### Secrets Management
- [ ] No secrets in code
- [ ] Vault/sealed secrets used
- [ ] Rotation automated
- [ ] Access logging
- [ ] Emergency rotation procedure

---

## DATA PROTECTION

### Data Classification
- [ ] Data classified (PII, PCI, PHI, etc.)
- [ ] Encryption at rest
- [ ] Encryption in transit
- [ ] Key management (HSM/KMS)
- [ ] Key rotation schedule
- [ ] Data retention policy

### Privacy
- [ ] Data minimization
- [ ] Consent management
- [ ] Right to deletion
- [ ] Data portability
- [ ] DPIA completed
- [ ] DPO appointed

---

## INCIDENT RESPONSE

### Preparedness
- [ ] IR plan documented
- [ ] Runbooks current
- [ ] Team trained
- [ ] Communications plan
- [ ] Legal contacts current
- [ ] Insurance current

### Detection
- [ ] SIEM configured
- [ ] Alert rules tuned
- [ ] False positive rate < 10%
- [ ] Coverage > 90%
- [ ] Threat intel integrated

### Response
- [ ] Triage process defined
- [ ] Escalation paths clear
- [ ] Containment procedures
- [ ] Forensic readiness
- [ ] Evidence preservation

### Recovery
- [ ] Backup tested monthly
- [ ] RPO/RTO documented
- [ ] DR tested quarterly
- [ ] Postmortem process

---

## COMPLIANCE

### Standards
- [ ] SOC 2 Type II
- [ ] ISO 27001
- [ ] GDPR
- [ ] HIPAA (if applicable)
- [ ] PCI DSS (if applicable)
- [ ] SOX (if applicable)

### Audits
- [ ] Internal audit scheduled
- [ ] External audit scheduled
- [ ] Penetration test annual
- [ ] Red team exercise annual
- [ ] Vendor assessments current

---

## SIGN-OFF

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Security Lead | {{SEC_LEAD}} | | |
| CISO | {{CISO}} | | |
| CTO | {{CTO}} | | |

---

**Audit Completed:** {{COMPLETION_TIMESTAMP}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)