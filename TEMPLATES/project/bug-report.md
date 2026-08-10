# Bug Report Template

**Version:** 1.0
**Bug ID:** BUG-{{XXX}}
**Date:** {{DATE}}
**Reporter:** {{REPORTER}}
**Severity:** P0 (Critical) | P1 (High) | P2 (Medium) | P3 (Low)
**Status:** New | Triaged | In Progress | In Review | Fixed | Verified | Closed

---

## SUMMARY

**Title:** {{BUG_TITLE}}
**Component:** {{COMPONENT}}
**Environment:** {{ENVIRONMENT}} (prod/staging/dev)
**Browser/OS:** {{BROWSER}}/{{OS}} (if applicable)

---

## DESCRIPTION

**What happened:**
{{DESCRIPTION}}

**Expected behavior:**
{{EXPECTED_BEHAVIOR}}

**Actual behavior:**
{{ACTUAL_BEHAVIOR}}

---

## REPRODUCTION STEPS

1. {{STEP_1}}
2. {{STEP_2}}
3. {{STEP_3}}
4. {{STEP_4}}

**Frequency:** Always / Sometimes / Rarely / Once
**Minimal reproduction:** {{MINIMAL_REPRO}}

---

## ENVIRONMENT

| Field | Value |
|-------|-------|
| OS | {{OS}} |
| Browser | {{BROWSER}} {{VERSION}} |
| Device | {{DEVICE}} |
| Screen Resolution | {{RESOLUTION}} |
| Network | {{NETWORK}} |
| User Agent | {{USER_AGENT}} |
| Build Version | {{BUILD_VERSION}} |
| Commit SHA | {{COMMIT_SHA}} |

---

## EVIDENCE

### Screenshots
- {{SCREENSHOT_1}}
- {{SCREENSHOT_2}}

### Logs
```
{{LOGS}}
```

### Network Requests
```
{{NETWORK_REQUESTS}}
```

### Console Errors
```
{{CONSOLE_ERRORS}}
```

---

## IMPACT ASSESSMENT

**User Impact:**
- [ ] All users affected
- [ ] Subset of users ({{AFFECTED_PERCENTAGE}}%)
- [ ] Specific user segment: {{SEGMENT}}
- [ ] Single user

**Business Impact:**
- [ ] Revenue loss
- [ ] Data loss/corruption
- [ ] Security vulnerability
- [ ] Compliance violation
- [ ] Reputation damage
- [ ] Workaround exists: {{WORKAROUND}}

**Affected Features:**
- {{FEATURE_1}}
- {{FEATURE_2}}

---

## ROOT CAUSE ANALYSIS

**Hypothesis:**
{{ROOT_CAUSE_HYPOTHESIS}}

**Investigation:**
{{INVESTIGATION_NOTES}}

**Root Cause:**
{{ROOT_CAUSE}}

**Contributing Factors:**
- {{FACTOR_1}}
- {{FACTOR_2}}

---

## FIX PLAN

**Proposed Fix:**
{{FIX_DESCRIPTION}}

**Files to Modify:**
- {{FILE_1}}
- {{FILE_2}}

**Testing Required:**
- [ ] Unit tests
- [ ] Integration tests
- [ ] E2E tests
- [ ] Regression tests
- [ ] Performance tests

**Rollback Plan:**
{{ROLLBACK_PLAN}}

---

## VERIFICATION

**Test Plan:**
1. {{TEST_STEP_1}}
2. {{TEST_STEP_2}}
3. {{TEST_STEP_3}}

**Verification Steps:**
1. {{VERIFY_STEP_1}}
2. {{VERIFY_STEP_2}}
3. {{VERIFY_STEP_3}}

**Regression Tests:**
- [ ] Existing tests pass
- [ ] New tests added
- [ ] Edge cases covered

---

## TIMELINE

| Milestone | Target Date | Actual Date |
|-----------|-------------|-------------|
| Triage | {{TRIAGE_DATE}} | {{ACTUAL_TRIAGE}} |
| Fix Started | {{FIX_START}} | {{ACTUAL_FIX_START}} |
| Fix Completed | {{FIX_COMPLETE}} | {{ACTUAL_FIX_COMPLETE}} |
| Deployed to Staging | {{STAGING_DEPLOY}} | {{ACTUAL_STAGING}} |
| Deployed to Production | {{PROD_DEPLOY}} | {{ACTUAL_PROD}} |
| Verified in Production | {{VERIFIED_DATE}} | {{ACTUAL_VERIFIED}} |

---

## RELATED

**Related Bugs:**
- {{RELATED_BUG_1}}
- {{RELATED_BUG_2}}

**Related PRs:**
- {{PR_1}}
- {{PR_2}}

**Related Issues:**
- {{ISSUE_1}}
- {{ISSUE_2}}

---

## COMMUNICATION

**Stakeholders Notified:**
- [ ] Product Manager
- [ ] Engineering Lead
- [ ] Support Team
- [ ] Customer Success
- [ ] Security Team
- [ ] Legal/Compliance

**Status Updates:**
- {{UPDATE_1}}
- {{UPDATE_2}}

---

## CLOSURE

**Resolution:**
- [ ] Fixed
- [ ] Won't Fix
- [ ] Duplicate
- [ ] Cannot Reproduce
- [ ] By Design

**Resolution Summary:**
{{RESOLUTION_SUMMARY}}

**Closed By:** {{CLOSED_BY}}
**Closed Date:** {{CLOSED_DATE}}

---

**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)