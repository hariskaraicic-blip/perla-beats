# Knowledge Base: Coding Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## TYPESTRIPT CODING STANDARDS

### General Principles
- **Strict Mode**: Always enable `strict: true` in tsconfig
- **Explicit Types**: Prefer explicit types over `any`
- **Immutability**: Prefer `const` over `let`, `readonly` for properties
- **Functional Style**: Prefer pure functions, avoid side effects

### Type Safety
```typescript
// ✅ Good: Explicit types, no any
interface User {
  id: string;
  email: string;
  name: string;
}

function getUserName(user: User): string {
  return user.name;
}

// ❌ Bad: Any types
function getUserName(user: any): string {
  return user.name;
}
```

### Generics
```typescript
// ✅ Good: Properly constrained generics
function first<T>(array: T[]): T | undefined {
  return array[0];
}

// ✅ Good: Constrained generics
function getLength<T extends { length: number }>(item: T): number {
  return item.length;
}
```

### Type Guards
```typescript
// ✅ Good: Type narrowing with type guards
function isUser(obj: unknown): obj is User {
  return (
    typeof obj === 'object' &&
    obj !== null &&
    'id' in obj &&
    'email' in obj &&
    'name' in obj
  );
}

// Usage
if (isUser(value)) {
  // TypeScript knows value is User here
  console.log(value.email);
}
```

---

## JAVASCRIPT/REACT CODING STANDARDS

### Component Patterns
```tsx
// ✅ Good: Functional component with proper typing
interface ButtonProps {
  variant: 'primary' | 'secondary';
  children: React.ReactNode;
  onClick: () => void;
}

export function Button({ variant, children, onClick }: ButtonProps) {
  return (
    <button className={variant} onClick={onClick}>
      {children}
    </button>
  );
}

// ✅ Good: Custom hook with proper typing
function useUser(userId: string) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    fetchUser(userId).then(user => {
      setUser(user);
      setLoading(false);
    });
  }, [userId]);
  
  return { user, loading };
}
```

### Hooks Rules
- Only call hooks at top level
- Only call hooks in React functions
- Prefix custom hooks with `use`
- Use `useCallback`/`useMemo` for performance

---

## PYTHON CODING STANDARDS

### Type Hints
```python
# ✅ Good: Full type hints
from typing import Optional
from pydantic import BaseModel

class UserCreate(BaseModel):
    email: str
    name: str
    age: Optional[int] = None

def create_user(user: UserCreate) -> User:
    # implementation
    pass

# ✅ Good: Type hints for collections
from typing import List, Dict, Set, Tuple

def process_users(users: List[User]) -> Dict[str, User]:
    return {user.id: user for user in users}
```

### Async Patterns
```python
# ✅ Good: Proper async/await
async def get_user(user_id: str) -> User:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

# ✅ Good: Concurrent operations
async def get_users(user_ids: list[str]) -> list[User]:
    tasks = [get_user(uid) for uid in user_ids]
    return await asyncio.gather(*tasks)
```

### Error Handling
```python
# ✅ Good: Custom exceptions
class UserNotFoundError(Exception):
    def __init__(self, user_id: str):
        self.user_id = user_id
        super().__init__(f"User {user_id} not found")

# ✅ Good: Result pattern for expected errors
from dataclasses import dataclass
from typing import Union

@dataclass
class Result:
    success: bool
    data: Any = None
    error: str | None = None

async def find_user(user_id: str) -> Result:
    user = await get_user(user_id)
    if not user:
        return Result(success=False, error="User not found")
    return Result(success=True, data=user)
```

---

## CSS/TAILWIND STANDARDS

### Class Organization
```html
<!-- ✅ Good: Logical grouping -->
<div class="
  flex items-center justify-center 
  p-4 m-2 
  bg-primary-600 text-white 
  rounded-lg shadow-md 
  hover:bg-primary-700 
  transition-colors duration-200
  focus:outline-none focus:ring-2 focus:ring-primary-500
">
  Content
</div>

<!-- ✅ Good: Responsive -->
<div class="
  grid grid-cols-1 
  md:grid-cols-2 
  lg:grid-cols-3 
  gap-4
">
  <!-- items -->
</div>
```

### CSS Variables
```css
:root {
  --color-primary: 59 130 246;
  --color-primary-foreground: 255 255 255;
  --radius: 0.5rem;
  --transition-fast: 150ms ease;
}

@media (prefers-color-scheme: dark) {
  :root {
    --color-bg: 15 23 42;
    --color-text: 248 250 252;
  }
}
```

---

## GIT STANDARDS

### Commit Messages
```
# Format: <type>(<scope>): <subject>

# Types:
feat:     New feature
fix:      Bug fix
docs:     Documentation
style:    Formatting
refactor: Refactoring
test:     Tests
chore:    Maintenance
perf:     Performance
ci:       CI/CD

# Examples:
feat(auth): add OAuth2 Google login
fix(api): handle null user in getUser
docs(readme): update installation steps
refactor(user): extract user service
test(auth): add login integration tests
```

### Branch Naming
```
feat/<feature-name>     # New feature
fix/<bug-description>   # Bug fix
hotfix/<critical-fix>   # Critical production fix
docs/<doc-update>       # Documentation
refactor/<component>    # Refactoring
test/<test-coverage>    # Test improvements
```

### Branch Protection
- Main branch protected
- Require PR reviews (min 1)
- Require CI checks pass
- Require up-to-date with main
- No force pushes

---

## DOCUMENTATION STANDARDS

### README Structure
```markdown
# Project Name

## Description
Brief description of what this project does.

## Quick Start
```bash
# Installation and run commands
```

## Features
- Feature 1
- Feature 2

## Configuration
Environment variables and config options.

## API Documentation
Links to API docs.

## Testing
How to run tests.

## Deployment
Deployment instructions.

## Contributing
Contribution guidelines.

## License
License information.
```

### Code Comments
```typescript
// ✅ Good: Why, not what
// Calculate compound interest using standard formula
// A = P(1 + r/n)^(nt)
function calculateCompoundInterest(
  principal: number,
  rate: number,
  timesPerYear: number,
  years: number
): number {
  return principal * Math.pow(1 + rate / timesPerYear, timesPerYear * years);
}

// ❌ Bad: Obvious comment
// Loop through users
for (const user of users) {
  // ...
}
```

---

## TESTING STANDARDS

### Test Structure
```typescript
// ✅ Good: Descriptive test names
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
      // Arrange
      const invalidData = { ...validData, email: 'invalid' };
      
      // Act & Assert
      await expect(userService.createUser(invalidData))
        .rejects.toThrow(ValidationError);
    });
  });
});
```

### Test Naming
```
describe('<Component/Function>', () => {
  it('should <expected behavior> when <condition>', () => {})
  it('throws <ErrorType> when <invalid condition>', () => {})
})
```

---

## SECURITY STANDARDS

### Input Validation
```typescript
// ✅ Good: Schema validation
import { z } from 'zod';

const UserSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8).max(128),
  name: z.string().min(1).max(100),
});

function createUser(data: unknown) {
  const validated = UserSchema.parse(data); // Throws on invalid
  return createUserInternal(validated);
}
```

### Secrets Management
- Never commit secrets
- Use environment variables
- Use secret managers (Vault, AWS Secrets Manager)
- Rotate secrets regularly
- Audit access logs

---

## PERFORMANCE STANDARDS

### Bundle Size
- Main bundle: < 250KB gzipped
- Vendor bundle: < 300KB gzipped
- Lazy load non-critical code
- Code splitting by route

### Database
- Index foreign keys
- Use connection pooling
- Monitor slow queries
- Use read replicas for reads

### Caching
- HTTP caching headers
- Redis for session/data cache
- CDN for static assets
- SWR/React Query for client cache

---

## ACCESSIBILITY STANDARDS

### WCAG 2.1 AA Minimum
- Color contrast 4.5:1 (3:1 large text)
- Keyboard navigation
- Focus indicators
- Alt text for images
- Semantic HTML
- ARIA labels where needed
- Focus management in modals
- Skip links

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)