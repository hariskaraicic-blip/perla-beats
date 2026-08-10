# PROJECT_TEMPLATES_INDEX.md

**HERMES HQ Project Templates Catalog**
**Generated:** 2026-08-01
**Status:** Empty - Ready for project templates

---

## TEMPLATE CATEGORIES

### FULL-STACK TEMPLATES

| Template | Path | Stack | Status |
|----------|------|-------|--------|
| Next.js + TypeScript + Tailwind | `PROJECT_TEMPLATES/fullstack/nextjs-ts-tailwind/` | Next.js 14, TS, Tailwind | Empty |
| Next.js + TypeScript + Prisma | `PROJECT_TEMPLATES/fullstack/nextjs-ts-prisma/` | Next.js, TS, Prisma, Postgres | Empty |
| React + Vite + TypeScript | `PROJECT_TEMPLATES/fullstack/vite-react-ts/` | Vite, React, TS | Empty |
| Python FastAPI + React | `PROJECT_TEMPLATES/fullstack/fastapi-react/` | FastAPI, React, TS | Empty |
| Python Django + React | `PROJECT_TEMPLATES/fullstack/django-react/` | Django, React, TS | Empty |

### FRONTEND TEMPLATES

| Template | Path | Stack | Status |
|----------|------|-------|--------|
| React + TypeScript | `PROJECT_TEMPLATES/frontend/react-ts/` | React 18, TS, Vite | Empty |
| Next.js App Router | `PROJECT_TEMPLATES/frontend/nextjs-app/` | Next.js 14, App Router | Empty |
| Vue + TypeScript | `PROJECT_TEMPLATES/frontend/vue-ts/` | Vue 3, TS, Vite | Empty |
| Svelte + TypeScript | `PROJECT_TEMPLATES/frontend/svelte-ts/` | Svelte 4, TS, Vite | Empty |
| Astro + Tailwind | `PROJECT_TEMPLATES/frontend/astro-tailwind/` | Astro, Tailwind | Empty |
| Static HTML + Tailwind | `PROJECT_TEMPLATES/frontend/html-tailwind/` | HTML, Tailwind, Vite | Empty |

### BACKEND TEMPLATES

| Template | Path | Stack | Status |
|----------|------|-------|--------|
| Node.js Express + TypeScript | `PROJECT_TEMPLATES/backend/express-ts/` | Express, TS | Empty |
| Node.js Fastify + TypeScript | `PROJECT_TEMPLATES/backend/fastify-ts/` | Fastify, TS | Empty |
| Python FastAPI | `PROJECT_TEMPLATES/backend/fastapi/` | FastAPI, Pydantic, SQLAlchemy | Empty |
| Python Django | `PROJECT_TEMPLATES/backend/django/` | Django, DRF | Empty |
| Go Gin | `PROJECT_TEMPLATES/backend/go-gin/` | Go, Gin | Empty |
| Rust Axum | `PROJECT_TEMPLATES/backend/rust-axum/` | Rust, Axum | Empty |

### AI/ML TEMPLATES

| Template | Path | Stack | Status |
|----------|------|-------|--------|
| Python ML Project | `PROJECT_TEMPLATES/ai/ml-project/` | Python, PyTorch/TensorFlow | Empty |
| RAG Pipeline | `PROJECT_TEMPLATES/ai/rag-pipeline/` | LangChain, Vector DB | Empty |
| LLM Fine-tuning | `PROJECT_TEMPLATES/ai/llm-finetune/` | LoRA, PEFT, HuggingFace | Empty |
| Agent Framework | `PROJECT_TEMPLATES/ai/agent-framework/` | LangGraph, AutoGen | Empty |
| Prompt Engineering | `PROJECT_TEMPLATES/ai/prompt-engineering/` | Prompt templates, eval | Empty |

### INFRASTRUCTURE TEMPLATES

| Template | Path | Stack | Status |
|----------|------|-------|--------|
| Docker Compose | `PROJECT_TEMPLATES/infra/docker-compose/` | Multi-service | Empty |
| Kubernetes | `PROJECT_TEMPLATES/infra/kubernetes/` | K8s manifests | Empty |
| Terraform AWS | `PROJECT_TEMPLATES/infra/terraform-aws/` | AWS resources | Empty |
| Terraform Azure | `PROJECT_TEMPLATES/infra/terraform-azure/` | Azure resources | Empty |
| GitHub Actions CI | `PROJECT_TEMPLATES/infra/github-actions/` | CI/CD pipeline | Empty |
| GitLab CI | `PROJECT_TEMPLATES/infra/gitlab-ci/` | CI/CD pipeline | Empty |

### LIBRARY/COMPONENT TEMPLATES

| Template | Path | Type | Status |
|----------|------|------|--------|
| React Component Library | `PROJECT_TEMPLATES/library/react-components/` | React, Storybook | Empty |
| TypeScript Utility Library | `PROJECT_TEMPLATES/library/ts-utils/` | TS, Vitest | Empty |
| Python Package | `PROJECT_TEMPLATES/library/python-package/` | Poetry, pytest | Empty |
| Design System | `PROJECT_TEMPLATES/library/design-system/` | Tokens, Components | Empty |
| NPM Package | `PROJECT_TEMPLATES/library/npm-package/` | TS, Rollup/Vite | Empty |

---

## TEMPLATE STRUCTURE

Every project template should follow this structure:

```
template-name/
├── README.md              # Usage instructions
├── .github/
│   └── workflows/
│       └── ci.yml         # CI/CD pipeline
├── .gitignore
├── .editorconfig
├── .prettierrc
├── package.json / pyproject.toml
├── tsconfig.json / pyproject.toml
├── .eslintrc.js / .ruff.toml
├── .prettierrc
├── .github/
│   └── dependabot.yml
├── src/
│   ├── components/        # Components
│   ├── lib/               # Utilities
│   ├── hooks/             # Custom hooks
│   ├── types/             # Type definitions
│   ├── styles/            # Global styles
│   └── app/ or pages/     # App entry
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── .env.example
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
└── CODE_OF_CONDUCT.md
```

---

## TEMPLATE REGISTRY

| Template | Category | Path | Stack | Status |
|----------|----------|------|-------|--------|
| *Empty* | | | | |

---

## TEMPLATE NAMING CONVENTION

```
[category]/[stack]-[variant]/
```

Examples:
- `fullstack/nextjs-ts-tailwind/`
- `frontend/react-ts/`
- `backend/fastapi/`
- `ai/rag-pipeline/`
- `infra/docker-compose/`

---

**Auto-update:** Run after adding any template
**Location:** `PROJECT_TEMPLATES_INDEX.md`