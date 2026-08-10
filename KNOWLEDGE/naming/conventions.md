# Knowledge Base: Naming Conventions

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## FILE NAMING

### General Principles
- **kebab-case** for files and directories
- **PascalCase** for React components, TypeScript interfaces, classes
- **camelCase** for variables, functions, methods, properties
- **UPPER_SNAKE_CASE** for constants, environment variables
- **snake_case** for database columns, Python variables, SQL

### File Extensions
| Type | Extension | Example |
|------|-----------|---------|
| TypeScript | `.ts` | `user-service.ts` |
| TSX | `.tsx` | `Button.tsx` |
| JavaScript | `.js` | `utils.js` |
| JSON | `.json` | `config.json` |
| Markdown | `.md` | `README.md` |
| CSS | `.css` | `styles.css` |
| SCSS | `.scss` | `styles.scss` |
| Python | `.py` | `user_service.py` |
| SQL | `.sql` | `migration_001.sql` |
| YAML | `.yml` / `.yaml` | `docker-compose.yml` |
| TOML | `.toml` | `pyproject.toml` |

---

## CODE NAMING

### Variables & Functions
```typescript
// ✅ Good: camelCase
const userName = 'John';
const getUserById = (id: string) => { ... };
const isUserActive = (user: User) => user.isActive;

// ❌ Bad
const user_name = 'John';
const GetUserById = (id: string) => { ... };
const is_user_active = (user: User) => user.isActive;
```

### Constants
```typescript
// ✅ Good: UPPER_SNAKE_CASE
const MAX_RETRY_ATTEMPTS = 3;
const DEFAULT_PAGE_SIZE = 20;
const API_BASE_URL = 'https://api.example.com';

// ❌ Bad
const maxRetryAttempts = 3;
const defaultPageSize = 20;
```

### Classes & Interfaces
```typescript
// ✅ Good: PascalCase
class UserService { }
interface UserRepository { }
type UserRole = 'admin' | 'user';

// ❌ Bad
class userService { }
interface userRepository { }
type userRole = 'admin' | 'user';
```

### Type Parameters
```typescript
// ✅ Good: Single uppercase letter or descriptive
interface Result<T> { data: T; error?: Error; }
interface Map<K, V> { get(key: K): V; }

// ❌ Bad
interface Result<t> { data: t; }
```

---

## REACT/COMPONENT NAMING

### Component Files
```
components/
├── ui/
│   ├── Button.tsx           # PascalCase
│   ├── Input.tsx
│   └── Modal.tsx
├── forms/
│   ├── LoginForm.tsx
│   └── RegisterForm.tsx
└── layout/
    ├── Header.tsx
    └── Footer.tsx
```

### Component Names
```tsx
// ✅ Good: PascalCase, descriptive
export function LoginForm() { }
export function UserProfileCard() { }
export function DataTableToolbar() { }

// ❌ Bad
export function loginForm() { }
export function user_profile_card() { }
```

### Props Interfaces
```tsx
// ✅ Good: ComponentName + Props suffix
interface ButtonProps {
  variant: 'primary' | 'secondary';
  onClick: () => void;
}

interface UserProfileCardProps {
  user: User;
  onEdit: (user: User) => void;
}
```

### Hook Names
```typescript
// ✅ Good: use + descriptive name
function useUser(userId: string) { }
function useAuth() { }
function useLocalStorage(key: string) { }
function useDebounce(value: T, delay: number) { }

// ❌ Bad
function getUser(userId: string) { }
function auth() { }
```

---

## GIT NAMING

### Branches
```
# Feature branches
feat/user-authentication
feat/payment-integration
feat/dashboard-analytics

# Bug fixes
fix/login-validation-error
fix/memory-leak-in-parser
fix/typo-in-readme

# Hotfixes
hotfix/security-patch-jwt
hotfix/critical-payment-bug

# Releases
release/v1.2.0
release/v2.0.0-rc.1

# Maintenance
chore/update-dependencies
docs/update-api-docs
refactor/user-service
test/add-integration-tests
```

### Commit Messages
```
# Format: <type>(<scope>): <subject>

# Types:
feat:     New feature
fix:      Bug fix
docs:     Documentation only
style:    Code style (formatting, semicolons, etc)
refactor: Code restructuring without behavior change
test:     Adding/modifying tests
chore:    Build process, tools, dependencies
perf:     Performance improvement
ci:       CI/CD changes
build:    Build system changes
revert:   Revert previous commit

# Examples:
feat(auth): add OAuth2 Google login
fix(api): handle null user in getUser endpoint
docs(readme): update installation instructions
refactor(user): extract user service to separate module
test(auth): add integration tests for login flow
chore(deps): upgrade TypeScript to 5.3
```

---

## DATABASE NAMING

### Tables
```sql
-- ✅ Good: snake_case, plural
CREATE TABLE users ( ... );
CREATE TABLE user_sessions ( ... );
CREATE TABLE order_items ( ... );

-- ❌ Bad
CREATE TABLE Users ( ... );
CREATE TABLE userSessions ( ... );
CREATE TABLE orderItems ( ... );
```

### Columns
```sql
-- ✅ Good: snake_case, descriptive
id              UUID PRIMARY KEY
email           VARCHAR(255) NOT NULL UNIQUE
full_name       VARCHAR(100)
created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
deleted_at      TIMESTAMP WITH TIME ZONE
is_active       BOOLEAN DEFAULT TRUE
role_id         UUID REFERENCES roles(id)

-- ❌ Bad
ID              UUID PRIMARY KEY
Email           VARCHAR(255)
fullName        VARCHAR(100)
CreatedAt       TIMESTAMP
isActive        BOOLEAN
```

### Indexes
```sql
-- ✅ Good: descriptive, prefixed
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);
CREATE INDEX idx_orders_user_id_status ON orders(user_id, status);

-- ❌ Bad
CREATE INDEX email_idx ON users(email);
CREATE INDEX user_id ON orders(user_id);
```

### Foreign Keys
```sql
-- ✅ Good: fk_<table>_<column>
ALTER TABLE orders ADD CONSTRAINT fk_orders_user_id 
  FOREIGN KEY (user_id) REFERENCES users(id);

-- ❌ Bad
ALTER TABLE orders ADD CONSTRAINT user_id_fk 
  FOREIGN KEY (user_id) REFERENCES users(id);
```

---

## API NAMING

### REST Endpoints
```
# Resources: plural, kebab-case
GET    /api/v1/users
POST   /api/v1/users
GET    /api/v1/users/{id}
PATCH  /api/v1/users/{id}
DELETE /api/v1/users/{id}

# Nested resources
GET    /api/v1/users/{id}/orders
POST   /api/v1/users/{id}/orders
GET    /api/v1/orders/{id}/items

# Actions (use POST with action in body)
POST   /api/v1/users/{id}/activate
POST   /api/v1/orders/{id}/cancel
```

### Query Parameters
```
# Pagination
?page=1&limit=20
?offset=0&limit=50

# Filtering
?status=active&role=admin
?created_after=2024-01-01

# Sorting
?sort=created_at:desc
?sort=name:asc,email:asc

# Search
?q=john&fields=name,email

# Field selection
?fields=id,name,email,created_at
```

### Request/Response Fields
```json
// Request: camelCase
{
  "firstName": "John",
  "lastName": "Doe",
  "emailAddress": "john@example.com"
}

// Response: camelCase
{
  "id": "uuid",
  "firstName": "John",
  "lastName": "Doe",
  "emailAddress": "john@example.com",
  "createdAt": "2026-08-01T12:00:00Z",
  "updatedAt": "2026-08-01T12:00:00Z"
}
```

---

## ENVIRONMENT VARIABLES
```
# UPPER_SNAKE_CASE
DATABASE_URL=postgresql://...
JWT_SECRET=super-secret
API_PORT=3000
NODE_ENV=production
CORS_ORIGIN=https://app.example.com

# Feature flags
ENABLE_BETA_FEATURES=true
FEATURE_NEW_DASHBOARD=false

# External services
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
SENTRY_DSN=https://...
```

---

## KUBERNETES/DOCKER NAMING

### Resources
```yaml
# Labels: kebab-case
labels:
  app: user-service
  version: v1.2.0
  environment: production
  team: backend

# Annotations
annotations:
  description: "User management service"
  owner: "backend-team"
```

### Resources Names
```yaml
# Deployments: kebab-case
name: user-service
name: user-service-canary

# Services
name: user-service
name: user-service-headless

# ConfigMaps/Secrets
name: user-service-config
name: user-service-secrets

# Ingress
name: user-service-ingress
```

---

## MONITORING/LOGGING

### Metrics
```
# Prometheus: snake_case with _total suffix for counters
http_requests_total
http_request_duration_seconds
db_query_duration_seconds
cache_hit_ratio
active_connections

# Labels: snake_case
http_requests_total{method="GET",endpoint="/api/users",status="200"}
```

### Log Fields
```json
{
  "timestamp": "2026-08-01T12:00:00Z",
  "level": "info",
  "message": "User created",
  "service": "user-service",
  "trace_id": "abc-123",
  "user_id": "uuid",
  "duration_ms": 45
}
```

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)