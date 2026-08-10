# Knowledge Base: Git Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## GIT WORKFLOW

### Branching Strategy: Trunk-Based Development
- **Main branch**: Always deployable, protected
- **Feature branches**: Short-lived, merged via PR
- **Release branches**: Only for hotfixes on released versions
- **No long-lived feature branches**

### Branch Naming
```
feat/<feature-name>        # New features
fix/<bug-description>      # Bug fixes
hotfix/<critical-fix>      # Production hotfixes
docs/<doc-update>          # Documentation
refactor/<component>       # Refactoring
test/<test-coverage>       # Test improvements
chore/<maintenance>        # Maintenance
```

### Branch Lifecycle
1. Create branch from `main`
2. Develop with small, focused commits
3. Push frequently
4. Open PR early (draft if WIP)
5. Address review feedback
6. Squash merge to `main`
7. Delete branch

---

## COMMIT STANDARDS

### Commit Message Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
| Type | Description |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation |
| `style` | Code style (formatting, semicolons) |
| `refactor` | Code restructuring |
| `test` | Tests |
| `chore` | Build, deps, tools |
| `perf` | Performance |
| `ci` | CI/CD |
| `build` | Build system |
| `revert` | Revert commit |

### Examples
```
feat(auth): add OAuth2 Google login
fix(api): handle null user in getUser endpoint
docs(readme): update installation instructions
refactor(user): extract user service to separate module
test(auth): add integration tests for login flow
chore(deps): upgrade TypeScript to 5.3
perf(db): add index on users.email
ci(github): add dependabot configuration
```

### Rules
- Subject line ≤ 50 characters
- Body wraps at 72 characters
- Reference issues: `Closes #123`, `Fixes #456`
- Breaking changes: `BREAKING CHANGE:` in footer

---

## COMMIT PRACTICES

### Atomic Commits
- One logical change per commit
- Related changes grouped
- No mixing refactor + feature
- Tests in same commit as code

### Commit Hygiene
```bash
# Stage specific files
git add -p

# Amend last commit
git commit --amend

# Interactive rebase
git rebase -i HEAD~3
```

---

## PULL REQUEST PROCESS

### PR Requirements
- [ ] Descriptive title and description
- [ ] Linked issue(s)
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] CI passes (lint, typecheck, test, build)
- [ ] No merge conflicts
- [ ] Self-reviewed

### PR Template
```markdown
## Summary
Brief description of changes

## Changes
- Change 1
- Change 2

## Testing
- Unit tests added
- Integration tests pass
- Manual testing: [steps]

## Checklist
- [ ] Code follows style guide
- [ ] Tests pass
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
```

### Review Process
1. Author self-reviews
2. Assign reviewer(s)
3. Automated checks run
4. Reviewer comments
5. Author addresses feedback
6. Re-review if needed
7. Approve and merge

### Review Guidelines
- Focus on code, not person
- Be specific and actionable
- Praise good practices
- Ask questions vs. demands
- Approve when ready

---

## RELEASE PROCESS

### Versioning: Semantic Versioning (SemVer)
```
MAJOR.MINOR.PATCH

MAJOR: Breaking changes
MINOR: New features (backward compatible)
PATCH: Bug fixes (backward compatible)
```

### Release Types
| Type | Trigger | Example |
|------|---------|---------|
| Major | Breaking changes | 1.0.0 → 2.0.0 |
| Minor | New features | 1.0.0 → 1.1.0 |
| Patch | Bug fixes | 1.0.0 → 1.0.1 |
| Pre-release | Alpha/Beta/RC | 1.0.0-alpha.1 |

### Release Process
1. Create release branch: `release/v1.2.0`
2. Update version, CHANGELOG
3. Run full test suite
4. Create release tag: `v1.2.0`
5. Deploy to staging
5. Verify in staging
6. Deploy to production
7. Create GitHub release
8. Announce

### Automated Releases (Semantic Release)
```json
// .releaserc
{
  "branches": ["main"],
  "plugins": [
    "@semantic-release/commit-analyzer",
    "@semantic-release/release-notes-generator",
    "@semantic-release/github",
    "@semantic-release/npm",
    "@semantic-release/git"
  ]
}
```

---

## REPOSITORY STRUCTURE

### Monorepo vs Polyrepo
| Approach | Pros | Cons |
|----------|------|------|
| Monorepo | Shared code, atomic commits, easy refactoring | Large, complex CI |
| Polyrepo | Isolation, independent deploy | Duplication, version sync |

### Monorepo Structure (if chosen)
```
repo/
├── packages/
│   ├── ui-components/
│   ├── api-client/
│   └── shared-utils/
├── apps/
│   ├── web/
│   ├── mobile/
│   └── api/
├── turbo.json
└── package.json
```

---

## GIT HOOKS

### Pre-commit (Husky + lint-staged)
```bash
# .husky/pre-commit
npx lint-staged
```

```json
// lintstagedrc
{
  "*.{js,jsx,ts,tsx}": ["eslint --fix", "prettier --write"],
  "*.{json,md,yml,yaml}": ["prettier --write"],
  "*.{css,scss}": ["stylelint --fix", "prettier --write"]
}
```

### Commit Message Hook
```bash
# .husky/commit-msg
npx --no commitlint --edit $1
```

### Pre-push Hook (optional)
```bash
# .husky/pre-push
npm run test:unit
```

---

## GIT CONFIGURATION

### Global Config
```bash
git config --global user.name "Your Name"
git config --global user.email "email@example.com"
git config --global init.defaultBranch main
git config --global pull.rebase false
git config --global push.autoSetupRemote true
git config --global core.autocrlf input
git config --global core.editor "code --wait"
```

### Aliases
```bash
git config --global alias.st status
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.ci commit
git config --global alias.lg "log --oneline --graph --decorate"
git config --global alias.undo "reset --soft HEAD~1"
```

---

## SECURITY

### Signed Commits
```bash
# Generate GPG key
gpg --full-generate-key

# Configure Git
git config --global user.signingkey <key-id>
git config --global commit.gpgsign true
git config --global tag.gpgsign true
```

### Secret Prevention
```bash
# Pre-commit secret scan
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.0
    hooks:
      - id: gitleaks
```

---

## MONOREPO GIT PRACTICES

### Package Versioning
- Independent versioning per package
- Changesets for version management
- Independent publishing

```bash
# Changesets
pnpm changeset
pnpm changeset version
pnpm changeset publish
```

### Shared Code
- Shared packages in `packages/`
- Workspace protocol: `workspace:*`
- Independent CI/CD per package

---

## GIT LARGE FILES (LFS)

### Track Large Files
```bash
git lfs track "*.psd"
git lfs track "*.zip"
git lfs track "*.mp4"
git add .gitattributes
```

### Migration
```bash
git lfs migrate import --include="*.psd"
```

---

## GIT BEST PRACTICES SUMMARY

| Practice | Rule |
|----------|------|
| Commit often | Small, atomic commits |
| Write good messages | Conventional commits |
| Review before merge | PR required |
| Keep history clean | Squash merge |
| Protect main | Branch protection |
| Sign commits | GPG signing |
| No secrets | Pre-commit hooks |
| Document decisions | ADRs in repo |

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)