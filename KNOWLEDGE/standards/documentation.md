# Knowledge Base: Documentation Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## DOCUMENTATION PRINCIPLES

### Audience-First Writing
- Write for developers, not stakeholders
- Assume technical competence
- Be concise, not verbose
- Show, don't just tell

### Structure Standards
- Consistent heading hierarchy (H1 → H2 → H3)
- Table of contents for long docs
- Clear section summaries
- Cross-references between related docs

---

## DOCUMENT TYPES

### README.md (Project Level)
```markdown
# Project Name

## Description
One paragraph describing what this project does.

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
Link to API docs.

## Testing
How to run tests.

## Deployment
Deployment instructions.

## Contributing
Contribution guidelines.

## License
License information.
```

### API Reference
```markdown
# API Reference: [Endpoint Name]

## Endpoint
`METHOD /api/v1/resource/{id}`

## Description
What this endpoint does.

## Parameters

### Path Parameters
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | Yes | Unique identifier |

### Query Parameters
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| limit | integer | No | 20 | Results per page |

### Request Body
```json
{
  "name": "string",
  "email": "user@example.com"
}
```

### Response
```json
{
  "id": "uuid",
  "name": "string",
  "createdAt": "2026-08-01T12:00:00Z"
}
```

### Error Responses
| Status | Code | Message |
|--------|------|---------|
| 400 | VALIDATION_ERROR | Invalid input |
| 404 | NOT_FOUND | Resource not found |

### Examples
#### cURL
```bash
curl -X GET "https://api.example.com/v1/users/123" \
  -H "Authorization: Bearer <token>"
```

#### JavaScript
```javascript
const user = await fetch('/api/v1/users/123', {
  headers: { 'Authorization': `Bearer ${token}` }
}).then(r => r.json());
```
```

### Architecture Decision Record (ADR)
```markdown
# ADR-XXX: [Title]

**Status:** Proposed | Accepted | Superseded | Deprecated
**Date:** YYYY-MM-DD
**Deciders:** [Names]
**Technical Story:** [Link]

## Context
What problem are we solving?

## Decision
What we decided to do.

## Consequences

### Positive
- Benefit 1

### Negative
- Drawback 1

## Alternatives Considered
1. Alternative 1 - Rejected because...
2. Alternative 2 - Rejected because...

## Related ADRs
- ADR-XXX
```

### Runbook
```markdown
# Runbook: [Service Name]

## Overview
What this service does.

## Architecture
Diagram or description.

## Operations

### Start
```bash
command to start
```

### Stop
```bash
command to stop
```

### Restart
```bash
command to restart
```

### Health Check
```bash
curl -f https://service/health
```

## Troubleshooting

| Symptom | Cause | Resolution |
|---------|-------|------------|
| Symptom 1 | Cause 1 | Fix 1 |

## Alerts

| Alert | Condition | Action |
|-------|-----------|--------|
| Alert 1 | Condition | Action |

## Contacts
| Role | Name | Contact |
|------|------|---------|
| Primary | Name | Email/Slack |
```

---

## WRITING STYLE

### Voice & Tone
- **Active voice**: "The system validates input" not "Input is validated"
- **Present tense**: "The function returns" not "will return"
- **Second person**: "You configure" not "The user configures"
- **Imperative**: "Run the command" not "You should run"

### Clarity Rules
- One idea per sentence
- Short paragraphs (2-3 sentences)
- Bullet points over dense paragraphs
- Concrete examples over abstract descriptions
- Define acronyms on first use

### Formatting
- Code blocks for code, commands, JSON
- Bold for UI elements, file names
- Italics for emphasis, new terms
- Tables for structured data
- Diagrams for architecture

---

## DOCUMENTATION AUTOMATION

### Docs-as-Code Pipeline
```yaml
# .github/workflows/docs.yml
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - run: npm ci
      - run: npx markdownlint-cli2 "docs/**/*.md"
      - run: npx markdown-link-check "docs/**/*.md"

  build:
    needs: lint
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - run: npm run docs:build
      - uses: actions/upload-artifact@v4
        with:
          name: docs
          path: build/

  deploy-preview:
    needs: build
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: docs
          path: build/
      - uses: nwtgck/actions-netlify@v2
        with:
          publish-dir: build

  deploy-production:
    needs: build
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: docs
          path: build/
      - uses: nwtgck/actions-netlify@v2
        with:
          publish-dir: build
```

### Linting Rules
```json
// .markdownlint.json
{
  "default": true,
  "MD013": { "line_length": 120, "code_blocks": false },
  "MD024": { "siblings_only": true },
  "MD033": false,
  "MD041": false
}
```

---

## MAINTENANCE

### Review Cycle
| Document Type | Review Frequency |
|---------------|------------------|
| README | Per release |
| API Docs | Per API change |
| Architecture | Quarterly |
| Runbooks | Monthly |
| ADRs | When decision made |
| Runbooks | After incidents |

### Deprecation Process
1. Mark deprecated in doc
2. Add deprecation notice
3. Provide migration path
3. Set removal date
4. Remove after date

---

## VALIDATION CHECKLIST

- [ ] All code blocks tested
- [ ] All links valid
- [ ] No broken images
- [ ] Spelling/grammar checked
- [ ] Consistent formatting
- [ ] Cross-references valid
- [ ] Version numbers current
- [ ] Examples work

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)