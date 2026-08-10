# Testing Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** TESTING
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive testing workflow covering unit, integration, E2E, contract, performance, and visual regression testing.

## INPUTS

- Project path
- Test configuration
- Coverage targets
- Test data requirements

## OUTPUTS

- `test-report.md` - Test execution summary
- `coverage-report.md` - Coverage analysis
- `flaky-tests-report.md` - Flaky test identification
- `test-metrics.json` - Machine-readable metrics

## PREREQUISITES

- Test runner (Vitest, Jest, Playwright, Cypress)
- Test data setup scripts
- CI/CD integration

## STEPS

### Phase 1: Test Environment Setup

#### Environment Validation
```bash
# Verify test dependencies
npm list --depth=0 | grep -E "(vitest|jest|playwright|cypress|k6)"

# Check test configuration
cat vitest.config.ts | head -50
cat playwright.config.ts | head -50

# Verify test data
ls -la tests/fixtures/
ls -la tests/factories/
```

#### Test Data Preparation
```bash
# Seed test database
pnpm test:db:seed

# Generate test fixtures
pnpm test:fixtures:generate

# Start test services
docker-compose -f docker-compose.test.yml up -d
```

### Phase 2: Unit Testing

#### Execution
```bash
# Run unit tests
pnpm test:unit

# With coverage
pnpm test:unit --coverage

# Watch mode
pnpm test:unit --watch

# Specific file
pnpm test:unit tests/unit/user.service.test.ts
```

#### Quality Gates
```bash
# Coverage thresholds
# - Statements: 80%
# - Branches: 75%
# - Functions: 80%
# - Lines: 80%

# Mutation testing (optional)
pnpm test:mutation
```

### Phase 3: Integration Testing

#### API Integration Tests
```bash
# Run integration tests
pnpm test:integration

# Specific API
pnpm test:integration tests/integration/auth.test.ts

# With test containers
pnpm test:integration --containers
```

#### Database Integration
```bash
# Migration test
pnpm test:db:migrate

# Seed verification
pnpm test:db:seed:verify
```

### Phase 4: E2E Testing

#### Playwright/Cypress
```bash
# Run E2E tests
pnpm test:e2e

# Headed mode
pnpm test:e2e --headed

# Specific project
pnpm test:e2e --project=chromium

# Debug mode
pnpm test:e2e --debug
```

#### Test Scenarios
```typescript
// Critical user flows
- User registration → email verification → login
- Product browsing → cart → checkout → payment
- Admin dashboard → user management → analytics
- Password reset flow
- Multi-factor authentication
```

### Phase 4: Contract Testing

#### Provider Contracts (Pact)
```bash
# Consumer tests
pnpm test:contract:consumer

# Provider verification
pnpm test:contract:provider

# Publish contracts
pnpm pact:publish
```

### Phase 5: Performance Testing

#### Load Testing (k6)
```bash
# Load test
k6 run tests/performance/load-test.js

# Stress test
k6 run tests/performance/stress-test.js

# Spike test
k6 run tests/performance/spike-test.js

# Soak test
k6 run tests/performance/soak-test.js
```

#### Bundle Analysis
```bash
# Bundle size
pnpm build && pnpm analyze

# Budget check
pnpm build && pnpm budgets:check
```

### Phase 5: Visual Regression Testing

#### Chromatic/Playwright
```bash
# Visual tests
pnpm test:visual

# Update snapshots
pnpm test:visual --update-snapshots

# Chromatic
npx chromatic --project-token=$CHROMATIC_TOKEN
```

### Phase 6: Accessibility Testing

```bash
# Axe-core
pnpm test:a11y

# Lighthouse CI
npx lighthouse-ci --config=lighthouse-config.js
```

### Phase 7: Reporting & Metrics

#### Test Report Generation
```bash
# Generate report
pnpm test:report

# Merge reports
pnpm test:report:merge

# Publish
pnpm test:publish
```

#### Metrics Collection
```bash
# Collect metrics
pnpm test:metrics

# Export to monitoring
pnpm test:metrics:export
```

## VALIDATION

- [ ] Unit coverage > 80%
- [ ] Integration coverage > 60%
- [ ] E2E coverage > 80% critical paths
- [ ] Contract tests passing
- [ ] Performance budgets met
- [ ] No flaky tests
- [ ] Visual regression clean
- [ ] Accessibility score > 90

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Flaky test | Quarantine, investigate, fix |
| Timeout | Increase timeout, optimize test |
| Flaky E2E | Retry with backoff, investigate |
| Coverage drop | Block merge, require fix |

## COMPLETION CHECKLIST

- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] E2E tests pass
- [ ] Contract tests pass
- [ ] Performance tests pass
- [ ] Visual regression clean
- [ ] Accessibility tests pass
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*