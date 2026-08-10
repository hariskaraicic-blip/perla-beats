# React Discovery Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** REACT
**Golden Baseline:** v1.0+

---

## PURPOSE

Discover, catalog, and analyze all React projects in a workspace.

## INPUTS

- Root directory path to scan
- Include/exclude patterns
- Package manager detection (pnpm, npm, yarn)

## OUTPUTS

- `react-inventory.json` - Complete React project inventory
- `react-classification.csv` - Project classification
- `react-dependency-graph.json` - Dependency relationships
- `react-discovery-report.md` - Executive summary

## PREREQUISITES

- Node.js 18+
- pnpm/npm/yarn available
- Read access to workspace

## STEPS

### Phase 1: Project Detection
```bash
# Find all package.json files
find /target/path -name "package.json" \
  ! -path "*/node_modules/*" \
  ! -path "*/.git/*" \
  ! -path "*/dist/*" \
  ! -path "*/build/*" \
  ! -path "*/.next/*" \
  > package-files.txt

# Filter for React projects
for f in $(cat package-files.txt); do
  if grep -q '"react"' "$f" || grep -q '"@types/react"' "$f"; then
    echo "$f" >> react-projects.txt
  fi
done
```

### Phase 2: Project Classification
For each React project, determine:
- **Framework:** React, Next.js, Remix, Gatsby, Expo, React Native, Vite, Create React App, Custom
- **Architecture:** SPA, MPA, SSR, SSG, Island, Micro-frontend, Monorepo package
- **State Management:** Redux, Zustand, Jotai, Recoil, Context, React Query, SWR, Apollo, Custom
- **Styling:** CSS Modules, Tailwind, Styled Components, Emotion, CSS-in-JS, CSS Modules, Vanilla CSS, PostCSS, SASS, Less, Styled JSX, Linaria, Vanilla Extract
- **Routing:** React Router, Next.js Router, Wouter, TanStack Router, Reach Router, File-based, Hash Router
- **Build Tool:** Vite, Webpack, Rspack, esbuild, Next.js, Turbo, Custom
- **Testing:** Vitest, Jest, React Testing Library, Playwright, Cypress, MSW, Storybook
- **TypeScript:** Yes/No, Strict mode, Version
- **Linting:** ESLint, Prettier, Stylelint, TypeScript ESLint, React Hooks

### Phase 3: Dependency Analysis
```bash
# Extract dependencies
for dir in $(cat react-projects.txt | xargs dirname | sort -u); do
  if [ -f "$dir/pnpm-lock.yaml" ]; then
    echo "pnpm: $dir"
  elif [ -f "$dir/package-lock.json" ]; then
    echo "npm: $dir"
  elif [ -f "$dir/yarn.lock" ]; then
    echo "yarn: $dir"
  fi
done
```

### Phase 4: Health Checks
- TypeScript compilation (`tsc --noEmit`)
- Linting (`eslint .`)
- Tests (`npm test` / `pnpm test`)
- Build (`npm run build` / `pnpm build`)
- Dependency audit (`npm audit` / `pnpm audit`)

### Phase 5: Reporting
Generate:
1. `react-inventory.json` - Complete inventory
2. `react-classification.csv` - Classification spreadsheet
3. `react-dependency-graph.json` - Cross-project dependencies
4. `react-health-report.md` - Health assessment
4. `react-discovery-report.md` - Executive summary

## VALIDATION

- [ ] All React projects discovered
- [ ] No false positives
- [ ] Classification accuracy > 95%
- [ ] Dependency graph accurate
- [ ] Health checks pass

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Missing package.json | Skip, log warning |
| Corrupt lockfile | Skip, log error |
| Permission denied | Skip, log warning |
| Circular dependency | Log warning, continue |

## COMPLETION CHECKLIST

- [ ] Inventory complete
- [ ] Classification complete
- [ ] Dependency graph built
- [ ] Health checks complete
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*