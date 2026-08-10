# Code Review Checklist Template

**Version:** 1.0
**PR:** {{PR_NUMBER}}
**Repository:** {{REPO}}
**Author:** {{AUTHOR}}
**Reviewer:** {{REVIEWER}}
**Date:** {{DATE}}

---

## SUMMARY

**PR Title:** {{PR_TITLE}}
**Description:** {{PR_DESCRIPTION}}
**Related Issue:** {{ISSUE_NUMBER}}

---

## CHECKLIST

### Correctness
- [ ] Code does what it's supposed to do
- [ ] Edge cases handled (null, empty, boundary)
- [ ] Error handling comprehensive
- [ ] No logic errors
- [ ] Business logic correct

### Security
- [ ] No hardcoded secrets/credentials
- [ ] Input validation on all user inputs
- [ ] Parameterized queries (no SQL injection)
- [ ] XSS prevention (output encoding)
- [ ] CSRF protection on state changes
- [ ] Authentication/authorization checks
- [ ] Secure headers (CSP, HSTS, etc.)
- [ ] No sensitive data in logs
- [ ] Dependencies scanned for vulnerabilities

### Performance
- [ ] No N+1 queries
- [ ] Appropriate caching
- [ ] No blocking in async code
- [ ] Bundle size within budget
- [ ] Lazy loading where appropriate
- [ ] Database indexes appropriate
- [ ] Pagination for large datasets

### Code Quality
- [ ] Functions small and focused
- [ ] Variable names descriptive
- [ ] No magic numbers/strings
- [ ] DRY - no duplication
- [ ] Consistent with codebase patterns
- [ ] Proper error handling
- [ ] No commented-out code
- [ ] No console.log/debugger
- [ ] Proper TypeScript types (no `any`)

### Testing
- [ ] Unit tests for new logic
- [ ] Edge cases covered
- [ ] Integration tests for APIs
- [ ] Test names describe behavior
- [ ] Tests are deterministic
- [ ] No flaky tests
- [ ] Coverage meets threshold

### Architecture
- [ ] Single responsibility
- [ ] Low coupling, high cohesion
- [ ] Dependencies point inward
- [ ] No circular dependencies
- [ ] Proper layering
- [ ] Separation of concerns

### Documentation
- [ ] README updated
- [ ] API docs updated
- [ ] Complex logic commented
- [ ] Breaking changes noted
- [ ] Migration guide (if breaking)

---

## REVIEW COMMENTS

### 🔴 BLOCKING (Must fix before merge)

| File:Line | Issue | Suggestion |
|-----------|-------|------------|
| | | |

### 🟡 MAJOR (Should fix before merge)

| File:Line | Issue | Suggestion |
|-----------|-------|------------|
| | | |

### 🟢 MINOR (Nice to have)

| File:Line | Issue | Suggestion |
|-----------|-------|------------|
| | | |

### 💬 COMMENTS

| File:Line | Comment |
|-----------|---------|
| | |

---

## VERIFICATION

- [ ] CI passes (lint, typecheck, test, build)
- [ ] All checks pass
- [ ] No merge conflicts
- [ ] Branch up to date with target
- [ ] Self-review completed
- [ ] Tests added/updated

---

## APPROVAL

- [ ] **Approved** - Ready to merge
- [ ] **Changes Requested** - See comments above
- [ ] **Comment** - See comments above

**Reviewer:** {{REVIEWER}}
**Date:** {{REVIEW_DATE}}

---

**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)