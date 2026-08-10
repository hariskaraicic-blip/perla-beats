# CONFIG_INDEX.md

**HERMES HQ Config Catalog**
**Generated:** 2026-08-01
**Status:** Empty - Ready for configuration files

---

## CONFIG CATEGORIES

### EDITOR CONFIG

| Config | Path | Editor | Status |
|--------|------|--------|--------|
| VS Code Settings | `CONFIG/editors/vscode/settings.json` | VS Code | Empty |
| VS Code Keybindings | `CONFIG/editors/vscode/keybindings.json` | VS Code | Empty |
| Cursor Settings | `CONFIG/editors/cursor/settings.json` | Cursor | Empty |
| Cursor Keybindings | `CONFIG/editors/cursor/keybindings.json` | Cursor | Empty |

### LINTER CONFIG

| Config | Path | Tool | Status |
|--------|------|------|--------|
| ESLint | `CONFIG/linters/eslint.config.js` | ESLint | Empty |
| Prettier | `CONFIG/linters/prettier.config.js` | Prettier | Empty |
| Stylelint | `CONFIG/linters/stylelint.config.js` | Stylelint | Empty |
| TypeScript | `CONFIG/linters/tsconfig.json` | TypeScript | Empty |
| Python | `CONFIG/linters/ruff.toml` | Ruff | Empty |

### FORMATTER CONFIG

| Config | Path | Tool | Status |
|--------|------|------|--------|
| Prettier | `CONFIG/formatters/prettier.config.js` | Prettier | Empty |
| Black | `CONFIG/formatters/pyproject.toml` | Black | Empty |
| isort | `CONFIG/formatters/pyproject.toml` | isort | Empty |

### TESTING CONFIG

| Config | Path | Tool | Status |
|--------|------|------|--------|
| Jest | `CONFIG/testing/jest.config.js` | Jest | Empty |
| Vitest | `CONFIG/testing/vitest.config.ts` | Vitest | Empty |
| Playwright | `CONFIG/testing/playwright.config.ts` | Playwright | Empty |
| Cypress | `CONFIG/testing/cypress.config.ts` | Cypress | Empty |
| Pytest | `CONFIG/testing/pytest.ini` | Pytest | Empty |

### BUILD CONFIG

| Config | Path | Tool | Status |
|--------|------|------|--------|
| Turbo | `CONFIG/build/turbo.json` | Turbo | Empty |
| Vite | `CONFIG/build/vite.config.ts` | Vite | Empty |
| Webpack | `CONFIG/build/webpack.config.js` | Webpack | Empty |
| Rollup | `CONFIG/build/rollup.config.js` | Rollup | Empty |
| Next.js | `CONFIG/build/next.config.js` | Next.js | Empty |

### DEPLOYMENT CONFIG

| Config | Path | Tool | Status |
|--------|------|------|--------|
| Docker | `CONFIG/deployment/Dockerfile` | Docker | Empty |
| Docker Compose | `CONFIG/deployment/docker-compose.yml` | Docker Compose | Empty |
| Kubernetes | `CONFIG/deployment/k8s/` | Kubernetes | Empty |
| Terraform | `CONFIG/deployment/terraform/` | Terraform | Empty |
| Vercel | `CONFIG/deployment/vercel.json` | Vercel | Empty |
| Netlify | `CONFIG/deployment/netlify.toml` | Netlify | Empty |

### CI/CD CONFIG

| Config | Path | Tool | Status |
|--------|------|------|--------|
| GitHub Actions | `CONFIG/ci/.github/workflows/` | GitHub Actions | Empty |
| GitLab CI | `CONFIG/ci/.gitlab-ci.yml` | GitLab CI | Empty |
| Jenkins | `CONFIG/ci/Jenkinsfile` | Jenkins | Empty |

### ENVIRONMENT CONFIG

| Config | Path | Purpose | Status |
|--------|------|---------|--------|
| Environment Template | `CONFIG/env/.env.example` | Template | Empty |
| Development | `CONFIG/env/.env.development` | Dev | Empty |
| Staging | `CONFIG/env/.env.staging` | Staging | Empty |
| Production | `CONFIG/env/.env.production` | Prod | Empty |

### GIT CONFIG

| Config | Path | Purpose | Status |
|--------|------|---------|--------|
| Git Ignore | `CONFIG/git/.gitignore` | Global ignore | Empty |
| Git Attributes | `CONFIG/git/.gitattributes` | Line endings, etc. | Empty |
| Git Config | `CONFIG/git/gitconfig` | User config | Empty |
| Commitlint | `CONFIG/git/commitlint.config.js` | Conventional commits | Empty |
| Husky | `CONFIG/git/husky/` | Git hooks | Empty |

### EDITORCONFIG

| Config | Path | Purpose | Status |
|--------|------|---------|--------|
| EditorConfig | `CONFIG/.editorconfig` | Cross-editor settings | Empty |

---

## CONFIG REGISTRY

| Config File | Category | Path | Status |
|-------------|----------|------|--------|
| *Empty* | | | |

---

## CONFIG NAMING CONVENTION

```
[category]/[tool].[ext]
```

Examples:
- `linters/eslint.config.js`
- `formatters/prettier.config.js`
- `testing/vitest.config.ts`
- `deployment/docker-compose.yml`
- `ci/.github/workflows/ci.yml`

---

**Auto-update:** Run after adding any config file
**Location:** `CONFIG_INDEX.md`