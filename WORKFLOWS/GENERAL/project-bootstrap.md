# Project Bootstrap Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** GENERAL
**Golden Baseline:** v1.0+

---

## PURPOSE

Bootstrap new projects with standardized structure, tooling, and best practices.

## INPUTS

- Project name
- Project type (frontend, backend, fullstack, library, CLI, AI/ML)
- Tech stack preferences
- Team conventions

## OUTPUTS

- Initialized project repository
- Configured tooling (linting, formatting, testing, CI/CD)
- Documentation scaffold
- Development environment setup

## PREREQUISITES

- Git
- Node.js 20+ / Python 3.12+
- Package manager (pnpm, npm, yarn, uv, poetry)
- GitHub/GitLab account

## STEPS

### Phase 1: Project Initialization

#### Repository Creation
```bash
# Create repository
gh repo create org/project-name --private --clone
cd project-name

# Or manual
git init
git remote add origin git@github.com:org/project-name.git
```

#### Base Configuration
```bash
# Editor config
cat > .editorconfig << 'EOF'
root = true

[*]
indent_style = space
indent_size = 2
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true

[*.md]
trim_trailing_whitespace = false
EOF

# Git ignore
cat > .gitignore << 'EOF'
# Dependencies
node_modules/
.pnp
.pnp.js

# Build
dist/
build/
.next/
out/
*.local

# Environment
.env
.env.local
.env.*.local

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Testing
coverage/
.nyc_output/

# Misc
*.pem
.vercel
.turbo
EOF
```

### Phase 2: Tooling Configuration

#### Package Manager Setup
```bash
# pnpm (recommended)
corepack enable pnpm
pnpm init

# Or npm
npm init -y

# Or uv (Python)
uv init
```

#### TypeScript Configuration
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
  "include": ["src/**/*", "tests/**/*"],
  "exclude": ["node_modules", "dist", "build"]
}
```

#### Linting & Formatting
```bash
# ESLint
npm init @eslint/config@latest

# ESLint config (eslint.config.js)
export default [
  { ignores: ['dist/', 'build/', 'node_modules/'] },
  {
    files: ['**/*.{js,jsx,ts,tsx}'],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: 'module',
      parserOptions: { project: './tsconfig.json' },
    },
    settings: { react: { version: '18.2' } },
    plugins: {
      react: require('eslint-plugin-react'),
      'react-hooks': require('eslint-plugin-react-hooks'),
      '@typescript-eslint': require('@typescript-eslint/eslint-plugin'),
    },
    rules: {
      'react/react-in-jsx-scope': 'off',
      'react-hooks/rules-of-hooks': 'error',
      'react-hooks/exhaustive-deps': 'warn',
      '@typescript-eslint/no-explicit-any': 'warn',
      '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
    },
  },
  {
    files: ['**/*.test.{ts,tsx}'],
    rules: {
      '@typescript-eslint/no-explicit-any': 'off',
    },
  },
]

# Prettier
echo '{
  "semi": true,
  "singleQuote": true,
  "tabWidth": 2,
  "trailingComma": "es5",
  "printWidth": 100,
  "bracketSpacing": true,
  "arrowParens": "avoid",
  "endOfLine": "lf"
}' > .prettierrc

# .prettierignore
echo -e "dist\nbuild\nnode_modules\ncoverage\n*.lock" > .prettierignore
```

#### Git Hooks
```bash
# Husky
npx husky install
npx husky add .husky/pre-commit "npx lint-staged"
npx husky add .husky/commit-msg 'npx --no -- commitlint --edit $1'

# lint-staged config
echo '{
  "*.{js,jsx,ts,tsx}": ["eslint --fix", "prettier --write"],
  "*.{json,md,yml,yaml}": ["prettier --write"],
  "*.{css,scss}": ["stylelint --fix", "prettier --write"]
}' > .lintstagedrc

# Commitlint
echo 'module.exports = { extends: ["@commitlint/config-conventional"] }' > commitlint.config.js
```

#### TypeScript Project References
```json
// tsconfig.base.json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "skipLibCheck": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "composite": true
  }
}
```

### Phase 3: CI/CD Setup

#### GitHub Actions
```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

env:
  NODE_VERSION: '20'
  PYTHON_VERSION: '3.12'

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'pnpm'
      - run: pnpm install --frozen-lockfile
      - run: pnpm lint
      - run: pnpm typecheck

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'pnpm'
      - run: pnpm install --frozen-lockfile
      - run: pnpm test --coverage
      - uses: codecov/codecov-action@v4

  build:
    needs: [lint, test]
    runs-on: ubuntu-latest
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v5
        with:
          push: true
          tags: ghcr.io/org/app:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

### Phase 4: Project Structure
```
project-name/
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
├── src/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   ├── types/
│   ├── utils/
│   └── styles/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── docs/
│   ├── architecture.md
│   ├── contributing.md
│   └── changelog.md
├── .editorconfig
├── .gitignore
├── .prettierrc
├── .prettierignore
├── .eslintrc.js
├── .stylelintrc
├── commitlint.config.js
├── lintstagedrc
├── package.json
├── pnpm-lock.yaml
├── tsconfig.json
├── tsconfig.base.json
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── SECURITY.md
├── CODE_OF_CONDUCT.md
└── CHANGELOG.md
```

### Phase 5: Development Environment

#### VS Code Settings
```json
// .vscode/settings.json
{
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": "explicit",
    "source.fixAll.prettier": "explicit"
  },
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "typescript.preferences.importModuleSpecifier": "non-relative",
  "typescript.updateImportsOnFileMove.enabled": "always"
}
```

#### Recommended Extensions
```json
// .vscode/extensions.json
{
  "recommendations": [
    "dbaeumer.vscode-eslint",
    "esbenp.prettier-vscode",
    "bradlc.vscode-tailwindcss",
    "streetsidesoftware.code-spell-checker",
    "usernamehw.errorlens",
    "gruntfuggly.todo-tree"
  ]
}
```

#### Dev Container
```json
// .devcontainer/devcontainer.json
{
  "name": "Project Dev Container",
  "image": "mcr.microsoft.com/devcontainers/typescript-node:20",
  "features": {
    "ghcr.io/devcontainers/features/docker-in-docker:2": {},
    "ghcr.io/devcontainers/features/github-cli:1": {}
  },
  "customizations": {
    "vscode": {
      "extensions": [
        "dbaeumer.vscode-eslint",
        "esbenp.prettier-vscode"
      ]
    }
  },
  "postCreateCommand": "pnpm install"
}
```

## VALIDATION

- [ ] Repository created and cloned
- [ ] All tooling configured
- [ ] CI/CD pipeline passes
- [ ] Development environment ready
- [ ] Documentation scaffolded

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| GitHub API rate limit | Wait, retry with backoff |
| Dependency install fails | Clear cache, retry |
| CI fails | Check logs, fix issues |

## COMPLETION CHECKLIST

- [ ] Repository created
- [ ] Tooling configured
- [ ] CI/CD working
- [ ] Docs scaffolded
- [ ] Dev environment ready

---

*Workflow v1.0 | Baseline: v1.0+*