# Project Template: Vite + React + TypeScript

**Stack:** Vite 5+, React 18+, TypeScript 5+, Tailwind CSS
**Category:** Frontend SPA

---

## QUICK START

```bash
# Clone template
git clone https://github.com/org/vite-react-ts-template my-app
cd my-app

# Install dependencies
pnpm install

# Start development
pnpm dev
```

---

## TECHNOLOGY STACK

| Category | Technology | Version |
|----------|------------|---------|
| Build Tool | Vite | 5.x |
| Framework | React | 18.x |
| Language | TypeScript | 5.x |
| Styling | Tailwind CSS | 3.4+ |
| Package Manager | pnpm | 9.x |
| Linting | ESLint | 9.x |
| Formatting | Prettier | 3.x |
| Testing | Vitest + React Testing Library | Latest |
| State | Zustand / TanStack Query | Latest |
| Routing | React Router | 6.x |

---

## PROJECT STRUCTURE

```
vite-react-ts-template/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── release.yml
├── .husky/
│   ├── pre-commit
│   └── commit-msg
├── .vscode/
│   ├── settings.json
│   └── extensions.json
├── public/
│   ├── favicon.ico
│   └── robots.txt
├── src/
│   ├── assets/
│   ├── components/
│   │   ├── ui/
│   │   ├── layout/
│   │   └── forms/
│   ├── hooks/
│   ├── lib/
│   │   ├── utils.ts
│   │   └── api.ts
│   ├── pages/
│   │   ├── Home.tsx
│   │   ├── About.tsx
│   │   └── NotFound.tsx
│   ├── styles/
│   │   ├── index.css
│   │   └── variables.css
│   ├── types/
│   ├── App.tsx
│   ├── main.tsx
│   └── vite-env.d.ts
├── tests/
│   ├── unit/
│   └── e2e/
├── .editorconfig
├── .gitignore
├── .prettierrc
├── .eslintrc.js
├── commitlint.config.js
├── lintstagedrc
├── index.html
├── package.json
├── pnpm-lock.yaml
├── postcss.config.js
├── tailwind.config.ts
├── tsconfig.json
├── tsconfig.node.json
├── vite.config.ts
├── vitest.config.ts
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CHANGELOG.md
└── .env.example
```

---

## KEY CONFIGURATIONS

### Vite Config
```typescript
// vite.config.ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { resolve } from 'path';

export default defineConfig(({ mode, command }) => ({
  plugins: [
    react(),
    tailwindcss(),
  ],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
      '@components': resolve(__dirname, 'src/components'),
      '@hooks': resolve(__dirname, 'src/hooks'),
      '@lib': resolve(__dirname, 'src/lib'),
      '@assets': resolve(__dirname, 'src/assets'),
    },
  },
  build: {
    target: 'es2022',
    minify: 'esbuild',
    cssCodeSplit: true,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom', 'react-router-dom'],
          ui: ['@radix-ui/react-dialog', '@radix-ui/react-dropdown-menu'],
        },
      },
    },
  },
  server: {
    port: 3000,
    host: true,
    hmr: { overlay: false },
  },
  preview: { port: 4173 },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './tests/setup.ts',
    coverage: { provider: 'v8', reporter: ['text', 'html'] },
  },
});
```

### Tailwind Config
```typescript
// tailwind.config.ts
import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './index.html',
    './src/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          500: '#3b82f6',
          600: '#2563eb',
          900: '#1e3a8a',
        },
      },
      fontFamily: {
        sans: ['var(--font-inter)', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
};

export default config;
```

### TypeScript Config
```json
// tsconfig.json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noPropertyAccessFromIndexSignature": true,
    "forceConsistentCasingInFileNames": true,
    "skipLibCheck": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "target": "ES2022",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "verbatimModuleSyntax": true
  },
  "include": ["src", "tests"],
  "exclude": ["node_modules", "dist"]
}
```

---

## DEVELOPMENT COMMANDS

```bash
# Development
pnpm dev              # Start dev server
pnpm dev --host       # Expose to network

# Code Quality
pnpm lint             # Run ESLint
pnpm lint:fix         # Fix ESLint errors
pnpm format           # Format with Prettier
pnpm typecheck        # TypeScript check

# Testing
pnpm test             # Run unit tests
pnpm test:watch       # Watch mode
pnpm test:coverage    # Coverage report
pnpm test:ui          # Vitest UI
pnpm test:e2e         # Playwright E2E

# Build
pnpm build            # Production build
pnpm preview          # Preview production build

# Storybook (if configured)
pnpm storybook        # Start Storybook
pnpm build-storybook  # Build static Storybook
```

---

## ENVIRONMENT VARIABLES

```bash
# .env.example
VITE_API_URL=http://localhost:4000
VITE_APP_TITLE=My App
VITE_APP_VERSION=1.0.0

# Feature Flags
VITE_ENABLE_BETA=false
VITE_ENABLE_ANALYTICS=false

# External APIs
VITE_GOOGLE_MAPS_API_KEY=
VITE_SENTRY_DSN=
```

---

## TESTING STRATEGY

```typescript
// tests/unit/Button.test.tsx
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Button } from '@/components/ui/Button';

describe('Button', () => {
  it('renders correctly', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByRole('button', { name: 'Click me' })).toBeInTheDocument();
  });

  it('handles click', async () => {
    const handleClick = vi.fn();
    render(<Button onClick={handleClick}>Click me</Button>);
    await userEvent.click(screen.getByRole('button'));
    expect(handleClick).toHaveBeenCalledOnce();
  });

  it('shows loading state', () => {
    render(<Button loading>Loading...</Button>);
    expect(screen.getByRole('button')).toBeDisabled();
    expect(screen.getByRole('button')).toHaveTextContent('Loading...');
  });
});
```

---

## DEPLOYMENT

### Static Hosting (Vercel/Netlify/Cloudflare Pages)
```bash
# Build
pnpm build

# Deploy
# Connect repo to Vercel/Netlify/Cloudflare Pages
```

### Docker
```dockerfile
# Dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
RUN corepack enable pnpm
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY . .
RUN pnpm build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### Nginx Config
```nginx
# nginx.conf
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Gzip
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;
}
```

---

## CONTRIBUTING

1. Fork the repository
2. Create feature branch: `git checkout -b feat/amazing-feature`
2. Commit changes: `git commit -m 'feat: add amazing feature'`
3. Push to branch: `git push origin feat/amazing-feature`
4. Open Pull Request

---

## LICENSE

MIT License - see LICENSE file for details.

---

**Template Version:** 1.0
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)