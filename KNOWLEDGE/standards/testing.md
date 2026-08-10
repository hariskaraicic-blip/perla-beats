# Knowledge Base: Testing Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## TESTING PRINCIPLES

### Test Pyramid
```
        E2E Tests (Few)
       /              \
   Integration Tests (Some)
      /                  \
 Unit Tests (Many)
```

### Test Principles
- **Fast**: Unit tests < 100ms, Integration < 1s
- **Isolated**: No shared state, independent execution
- **Deterministic**: Same input = same output
- **Readable**: Clear intent, descriptive names
- **Maintainable**: Easy to update, not brittle

---

## UNIT TESTING

### Coverage Targets
| Metric | Target |
|--------|--------|
| Statements | ≥ 80% |
| Branches | ≥ 75% |
| Functions | ≥ 80% |
| Lines | ≥ 80% |

### Structure
```typescript
// ✅ Good: Descriptive, organized
describe('UserService', () => {
  describe('createUser', () => {
    it('creates user with valid data', async () => {
      // Arrange
      const userData = createUserData();
      
      // Act
      const user = await userService.createUser(userData);
      
      // Assert
      expect(user).toMatchObject(userData);
      expect(user.id).toBeDefined();
    });
    
    it('throws ValidationError for invalid email', async () => {
      const invalidData = { ...validData, email: 'invalid' };
      await expect(userService.createUser(invalidData))
        .rejects.toThrow(ValidationError);
    });
  });
});
```

### Test Patterns

#### Arrange-Act-Assert (AAA)
```typescript
it('returns user when found', async () => {
  // Arrange
  const userId = '123';
  const mockUser = { id: '123', name: 'John' };
  mockRepository.findById.mockResolvedValue(mockUser);
  
  // Act
  const result = await userService.getUser(userId);
  
  // Assert
  expect(result).toEqual(mockUser);
});
```

#### Test Data Builders
```typescript
// Test data factory
function createUser(overrides: Partial<User> = {}): User {
  return {
    id: '123',
    email: 'test@example.com',
    name: 'Test User',
    createdAt: new Date(),
    ...overrides,
  };
}

// Usage
const user = createUser({ email: 'custom@test.com' });
```

---

## INTEGRATION TESTING

### API Testing
```typescript
// tests/integration/users.test.ts
import { describe, it, expect, beforeAll, afterAll } from 'vitest';
import request from 'supertest';
import { app } from '../../src/app';

describe('Users API', () => {
  let app: FastifyInstance;

  beforeAll(async () => {
    app = await buildApp();
    await app.ready();
  });

  afterAll(async () => {
    await app.close();
  });

  describe('POST /api/v1/users', () => {
    it('creates a user', async () => {
      const response = await request(app)
        .post('/api/v1/users')
        .send({ email: 'test@example.com', name: 'Test User' });

      expect(response.status).toBe(201);
      expect(response.body).toHaveProperty('id');
      expect(response.body.email).toBe('test@example.com');
    });
  });
});
```

### Database Testing
```typescript
// Test with real database (Testcontainers)
import { PostgreSqlContainer } from '@testcontainers/postgresql';

describe('UserRepository', () => {
  let container: PostgreSqlContainer;
  let pool: Pool;

  beforeAll(async () => {
    container = await new PostgreSqlContainer().start();
    pool = new Pool({ connectionString: container.getConnectionUri() });
    await runMigrations(pool);
  });

  afterAll(async () => {
    await pool.end();
    await container.stop();
  });

  it('persists user', async () => {
    const repo = new UserRepository(pool);
    const user = await repo.create({ email: 'test@test.com' });
    expect(user.id).toBeDefined();
  });
});
```

---

## E2E TESTING

### Playwright
```typescript
// tests/e2e/login.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Login', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
  });

  test('successful login redirects to dashboard', async ({ page }) => {
    await page.fill('[data-testid=email]', 'user@example.com');
    await page.fill('[data-testid=password]', 'password123');
    await page.click('[data-testid=login-button]');
    
    await expect(page).toHaveURL('/dashboard');
    await expect(page.locator('[data-testid=user-name]')).toBeVisible();
  });

  test('shows error for invalid credentials', async ({ page }) => {
    await page.fill('[data-testid=email]', 'wrong@example.com');
    await page.fill('[data-testid=password]', 'wrong');
    await page.click('[data-testid=login-button]');
    
    await expect(page.locator('[data-testid=error-message]')).toContainText('Invalid credentials');
  });
});
```

### Critical User Flows
1. **Registration → Verification → Login**
2. **Browse → Cart → Checkout → Payment**
3. **Password Reset Flow**
4. **Admin → User Management → Role Assignment**

---

## CONTRACT TESTING

### Pact (Consumer-Driven Contracts)
```typescript
// Consumer test
import { Pact } from '@pact-foundation/pact';

const provider = new Pact({
  consumer: 'frontend',
  provider: 'user-service',
  port: 1234,
});

describe('User Service Consumer', () => {
  beforeAll(() => provider.setup());
  afterAll(() => provider.finalize());

  it('returns user by ID', async () => {
    await provider.addInteraction({
      state: 'user with id 1 exists',
      uponReceiving: 'a request for user 1',
      withRequest: {
        method: 'GET',
        path: '/users/1',
        headers: { 'Accept': 'application/json' },
      },
      willRespondWith: {
        status: 200,
        body: { id: '1', name: 'John', email: 'john@example.com' },
      },
    });

    const user = await userClient.getUser('1');
    expect(user.name).toBe('John');
  });
});
```

---

## PERFORMANCE TESTING

### Load Testing (k6)
```javascript
// load-test.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '2m', target: 100 },
    { duration: '5m', target: 100 },
    { duration: '2m', target: 200 },
    { duration: '5m', target: 200 },
    { duration: '2m', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function() {
  const endpoints = ['/api/health', '/api/users', '/api/products'];
  for (const endpoint of endpoints) {
    const res = http.get(`https://api.example.com${endpoint}`);
    check(res, {
      'status 200': (r) => r.status === 200,
      'latency < 500ms': (r) => r.timings.duration < 500,
    });
    sleep(1);
  }
}
```

### Performance Budgets
```json
{
  "budgets": [
    { "type": "bundle", "name": "main", "maximumWarning": "170kb", "maximumError": "250kb" },
    { "type": "bundle", "name": "vendor", "maximumWarning": "200kb", "maximumError": "300kb" },
    { "type": "total", "maximumWarning": "500kb", "maximumError": "1mb" },
    { "type": "timing", "name": "LCP", "maximumWarning": "2000ms", "maximumError": "2500ms" },
    { "type": "timing", "name": "FID", "maximumWarning": "100ms", "maximumError": "200ms" },
    { "type": "timing", "name": "CLS", "maximumWarning": "0.05", "maximumError": "0.1" }
  ]
}
```

---

## VISUAL REGRESSION

### Playwright/Chromatic
```typescript
// tests/visual/button.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Button Visual Regression', () => {
  test('primary button matches snapshot', async ({ page }) => {
    await page.goto('/storybook/iframe.html?id=components-button--primary');
    await expect(page.locator('button')).toHaveScreenshot('button-primary.png');
  });

  test('button hover state', async ({ page }) => {
    await page.goto('/storybook/iframe.html?id=components-button--primary');
    await page.hover('button');
    await expect(page.locator('button')).toHaveScreenshot('button-primary-hover.png');
  });
});
```

---

## ACCESSIBILITY TESTING

### Automated
```bash
# axe-core
pnpm test:a11y

# Lighthouse CI
npx lighthouse-ci --config=lighthouse-config.js
```

### Manual Checklist
- [ ] Keyboard navigation
- [ ] Screen reader (NVDA/JAWS/VoiceOver)
- [ ] Zoom 200% / 400%
- [ ] High contrast mode
- [ ] Focus indicators visible
- [ ] Color contrast ratios

---

## TEST DATA MANAGEMENT

### Factories
```typescript
// tests/factories/user.factory.ts
import { faker } from '@faker-js/faker';

export function createUser(overrides = {}) {
  return {
    id: faker.string.uuid(),
    email: faker.internet.email(),
    name: faker.person.fullName(),
    createdAt: faker.date.recent(),
    ...overrides,
  };
}

export function createUserList(count: number, overrides = {}) {
  return Array.from({ length: count }, () => createUser(overrides));
}
```

### Test Database
```bash
# Separate test database
TEST_DATABASE_URL="postgresql://test:test@localhost:5432/test_db"

# Migration
uv run alembic upgrade head
uv run alembic downgrade -1
```

---

## CI/CD INTEGRATION

### GitHub Actions
```yaml
# .github/workflows/test.yml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'pnpm'
      - run: pnpm install --frozen-lockfile
      - run: pnpm test:unit --coverage
      - run: pnpm test:integration
      - run: pnpm test:e2e
      - uses: codecov/codecov-action@v4
```

---

## VALIDATION CHECKLIST

- [ ] Unit coverage > 80%
- [ ] Integration coverage > 60%
- [ ] E2E covers critical paths
- [ ] Contract tests passing
- [ ] Performance budgets met
- [ ] No flaky tests (< 1%)
- [ ] Visual regression clean
- [ ] Accessibility score > 90

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)