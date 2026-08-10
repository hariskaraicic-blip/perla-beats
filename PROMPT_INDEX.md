# PROMPT_INDEX.md

**HERMES HQ Prompt Catalog**
**Generated:** 2026-08-01
**Status:** Empty - Ready for prompts

---

## PROMPT CATEGORIES

### MASTER_PROMPTS/ (Role-based master prompts)

| Prompt | Path | Role | Status |
|--------|------|------|--------|
| Senior Full Stack Engineer | `MASTER_PROMPTS/senior-fullstack-engineer.md` | Senior Full Stack | Empty |
| Senior Frontend Engineer | `MASTER_PROMPTS/senior-frontend-engineer.md` | Senior Frontend | Empty |
| Senior Backend Engineer | `MASTER_PROMPTS/senior-backend-engineer.md` | Senior Backend | Empty |
| Senior DevOps Engineer | `MASTER_PROMPTS/senior-devops-engineer.md` | Senior DevOps | Empty |
| Senior Security Engineer | `MASTER_PROMPTS/senior-security-engineer.md` | Senior Security | Empty |
| Senior UX Designer | `MASTER_PROMPTS/senior-ux-designer.md` | Senior UX | Empty |
| Senior UI Designer | `MASTER_PROMPTS/senior-ui-designer.md` | Senior UI | Empty |
| Senior SEO Engineer | `MASTER_PROMPTS/senior-seo-engineer.md` | Senior SEO | Empty |
| Senior Performance Engineer | `MASTER_PROMPTS/senior-performance-engineer.md` | Senior Performance | Empty |
| Senior AI Engineer | `MASTER_PROMPTS/senior-ai-engineer.md` | Senior AI | Empty |
| Senior Product Manager | `MASTER_PROMPTS/senior-product-manager.md` | Senior PM | Empty |
| Senior Software Architect | `MASTER_PROMPTS/senior-software-architect.md` | Senior Architect | Empty |
| Principal Engineer | `MASTER_PROMPTS/principal-engineer.md` | Principal Engineer | Empty |
| CTO | `MASTER_PROMPTS/cto.md` | CTO | Empty |

### PROMPTS/ (Task-specific reusable prompts)

| Category | Planned Prompts |
|----------|-----------------|
| Code Review | Security review, performance review, architecture review |
| Debugging | Root cause analysis, systematic debugging |
| Refactoring | Extract component, split function, reduce complexity |
| Testing | Unit test generation, integration test, e2e test |
| Documentation | API docs, README, architecture decision record |
| Git | Commit message, PR description, branch strategy |
| Deployment | Release notes, rollback plan, hotfix procedure |
| Security | Threat model, vulnerability scan, compliance check |
| Performance | Profile analysis, bottleneck identification, optimization |
| SEO | Technical audit, content audit, schema markup |
| Accessibility | WCAG audit, screen reader test, keyboard nav |
| UX/UI | Design review, component audit, design system |

---

## PROMPT TEMPLATE

Every prompt should follow this structure:

```markdown
# [Role/Task Name] Prompt

**Version:** 1.0
**Created:** YYYY-MM-DD
**Category:** [Role/Task]
**Golden Baseline:** Compatible with v1.0+

---

## ROLE DEFINITION

You are a [Role]. Your expertise includes...

## CONTEXT

[Baseline context, project state, constraints]

## INSTRUCTIONS

1. Step 1
2. Step 2
3. Step 3

## OUTPUT FORMAT

[Expected output format]

## VALIDATION CRITERIA

- [ ] Criterion 1
- [ ] Criterion 2

## GOLDEN BASELINE COMPLIANCE

- [ ] No baseline modification
- [ ] Incremental changes only
- [ ] Verify before destructive actions
- [ ] Reference baseline first
```

---

## PROMPT NAMING CONVENTION

```
[category]-[specific-task].md
```

Examples:
- `code-review-security.md`
- `debugging-root-cause.md`
- `refactoring-extract-component.md`
- `deployment-blue-green.md`

---

## PROMPT REGISTRY

| Prompt File | Category | Version | Last Updated | Status |
|-------------|----------|---------|--------------|--------|
| *Empty* | | | | |

---

**Auto-update:** Run after adding any prompt
**Location:** `PROMPT_INDEX.md`