# Deployment Checklist Template

**Version:** 1.0
**Release:** {{RELEASE_VERSION}}
**Environment:** {{ENVIRONMENT}}
**Date:** {{DATE}}
**Deployer:** {{DEPLOYER}}

---

## PRE-DEPLOYMENT CHECKLIST

### Code & Build
- [ ] All CI checks passing (lint, typecheck, test)
- [ ] Version bumped in package.json / pyproject.toml
- [ ] CHANGELOG.md updated
- [ ] Docker image built and pushed
- [ ] Image vulnerability scan passed (Trivy/Grupe)
- [ ] SBOM generated (Syft)
- [ ] Image signed (Cosign)
- [ ] Image pushed to registry
- [ ] Image tags created (semver, git-sha, branch)

### Configuration
- [ ] Environment variables validated
- [ ] Secrets exist in secret manager
- [ ] Config maps updated
- [ ] Feature flags configured
- [ ] Database migration scripts ready
- [ ] Rollback migration scripts ready

### Infrastructure
- [ ] Kubernetes manifests validated (kubectl apply --dry-run)
- [ ] Helm chart linted (helm lint)
- [ ] Terraform plan reviewed (if infra changes)
- [ ] Resource quotas sufficient
- [ ] Health checks configured
- [ ] Readiness/liveness probes configured
- [ ] Resource limits/requests set
- [ ] HPA configured (if applicable)

### Security
- [ ] Image vulnerability scan passed (Trivy/Grype)
- [ ] No critical/high vulnerabilities
- [ ] Image signed (Cosign)
- [ ] SBOM generated (Syft)
- [ ] Secrets not in image
- [ ] Non-root user in container
- [ ] Read-only filesystem configured
- [ ] Capabilities dropped
- [ ] Security contexts configured

### Database
- [ ] Migration scripts reviewed
- [ ] Backup taken before migration
- [ ] Migration tested in staging
- [ ] Rollback plan documented
- [ ] Downtime window communicated

### Monitoring & Alerting
- [ ] Health checks configured
- [ ] Readiness/liveness probes working
- [ ] Prometheus metrics exposed
- [ ] Grafana dashboards updated
- [ ] Alert rules configured
- [ ] Runbook updated
- [ ] On-call schedule confirmed

### Documentation
- [ ] Deployment runbook updated
- [ ] Rollback procedure documented
- [ ] Runbook links in deployment PR
- [ ] Post-deployment verification steps documented

---

## DEPLOYMENT CHECKLIST

### Staging Deployment
- [ ] Deploy to staging
- [ ] Health checks pass
- [ ] Smoke tests pass
- [ ] Integration tests pass
- [ ] Performance baseline established
- [ ] Stakeholder sign-off (if required)

### Production Deployment
- [ ] Pre-deployment checklist complete
- [ ] Deployment window confirmed
- [ ] Rollback plan reviewed
- [ ] On-call engineer notified
- [ ] Stakeholders notified
- [ ] Deploy to production
- [ ] Health checks pass
- [ ] Smoke tests pass
- [ ] Canary analysis (if canary)
- [ ] Traffic switch (if blue-green)
- [ ] Post-deployment monitoring (30 min)
- [ ] Stakeholder confirmation

---

## POST-DEPLOYMENT CHECKLIST

- [ ] Deployment record created
- [ ] Monitoring verified (no new alerts)
- [ ] Error rates normal
- [ ] Latency within SLA
- [ ] Throughput normal
- [ ] Cache warming complete (if applicable)
- [ ] CDN cache purged (if applicable)
- [ ] Database migration verified
- [ ] Rollback plan confirmed (30 min window)
- [ ] Stakeholder sign-off
- [ ] Deployment record archived

---

## ROLLBACK CHECKLIST

- [ ] Rollback decision documented
- [ ] Rollback initiated
- [ ] Previous version deployed
- [ ] Health checks pass
- [ ] Data consistency verified
- [ ] Stakeholders notified
- [ ] Incident ticket created
- [ ] Post-mortem scheduled

---

## SIGN-OFF

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Deployer | {{DEPLOYER}} | | |
| Tech Lead | {{TECH_LEAD}} | | |
| Product Owner | {{PRODUCT_OWNER}} | | |
| On-Call | {{ON_CALL}} | | |

---

**Checklist Completed:** {{COMPLETION_TIMESTAMP}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)