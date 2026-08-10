# Checklist: Release Checklist

**Version:** 1.0
**Release:** {{RELEASE_VERSION}}
**Date:** {{DATE}}
**Release Manager:** {{RELEASE_MANAGER}}

---

## PRE-RELEASE

### Code Complete
- [ ] All features merged to main
- [ ] All bug fixes merged
- [ ] No open critical issues
- [ ] Version bumped in package.json
- [ ] CHANGELOG.md updated
- [ ] Breaking changes documented

### Quality Gates
- [ ] All CI checks passing
- [ ] Unit test coverage > 80%
- [ ] Integration tests passing
- [ ] E2E tests passing
- [ ] Security scan clean
- [ ] Performance budgets met
- [ ] Accessibility audit clean
- [ ] Bundle size within limits

### Documentation
- [ ] README updated
- [ ] API docs generated
- [ ] Migration guide (if breaking)
- [ ] Release notes drafted

---

## RELEASE CANDIDATE

### Build & Test
- [ ] Release candidate built
- [ ] RC deployed to staging
- [ ] Smoke tests pass on staging
- [ ] Regression tests pass
- [ ] Performance baseline verified

### Security
- [ ] Dependency scan clean
- [ ] Container scan clean
- [ ] SAST scan clean
- [ ] Secrets scan clean
- [ ] SBOM generated
- [ ] Image signed

### Stakeholder Sign-off
- [ ] Product Owner approval
- [ ] Engineering Lead approval
- [ ] Security approval (if required)

---

## PRODUCTION RELEASE

### Deployment
- [ ] Deployment window confirmed
- [ ] On-call engineer notified
- [ ] Rollback plan reviewed
- [ ] Deploy to production
- [ ] Health checks pass
- [ ] Smoke tests pass
- [ ] Monitoring verified (30 min)

### Post-Release
- [ ] Release tag created
- [ ] GitHub release published
- [ ] Release notes published
- [ ] Stakeholders notified
- [ ] Monitoring stable (2 hours)

---

## ROLLBACK READINESS

- [ ] Rollback procedure tested
- [ ] Previous version deployable
- [ ] Database rollback script ready
- [ ] Feature flags for quick disable
- [ ] Max rollback time: 15 min

---

## SIGN-OFF

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Release Manager | {{RELEASE_MANAGER}} | | |
| Tech Lead | {{TECH_LEAD}} | | |
| Product Owner | {{PRODUCT_OWNER}} | | |

---

**Completed:** {{COMPLETION_DATE}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)