# Next.js Discovery Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** NEXTJS
**Golden Baseline:** v1.0+

---

## PURPOSE

Discover, catalog, and analyze all Next.js projects in a workspace.

## INPUTS

- Root directory path to scan
- Include/exclude patterns
- Version detection (12, 13, 14+)

## OUTPUTS

- `nextjs-inventory.json` - Complete Next.js project inventory
- `nextjs-classification.csv` - Project classification
- `nextjs-feature-map.json` - Feature usage map
- `nextjs-discovery-report.md` - Executive summary

## PREREQUISITES

- Node.js 18+
- pnpm/npm/yarn available
- Read access to workspace

## STEPS

### Phase 1: Next.js Project Detection
```bash
# Find Next.js projects by package.json dependencies
find /target/path -name "package.json" \
  ! -path "*/node_modules/*" \
  ! -path "*/.git/*" \
  ! -path "*/.next/*" \
  ! -path "*/dist/*" \
  ! -path "*/build/*" | \
while read pkg; do
  if grep -q '"next"' "$pkg" || grep -q '"@next/' "$pkg"; then
    dirname "$pkg" >> nextjs-projects.txt
  fi
done
```

### Phase 2: Version & Router Detection
For each project, determine:
- **Next.js Version:** 12, 13, 14, 15+
- **Router:** Pages Router, App Router, Hybrid
- **Rendering:** SSR, SSG, ISR, CSR, Hybrid
- **TypeScript:** Yes/No, Strict mode
- **App Directory:** Yes/No (app/ directory exists)

### Phase 3: Feature Detection
```bash
# Check for App Router
if [ -d "$project/app" ]; then
  echo "App Router: Yes"
  # Check for Server Components
  grep -r "'use client'" "$project/app" >/dev/null && echo "Client Components: Yes"
  # Check for Server Actions
  grep -r "'use server'" "$project/app" >/dev/null && echo "Server Actions: Yes"
fi

# Check for Pages Router
if [ -d "$project/pages" ]; then
  echo "Pages Router: Yes"
  # Check for getStaticProps/getServerSideProps
  grep -r "getStaticProps\|getServerSideProps" "$project/pages" >/dev/null && echo "SSG/SSR: Yes"
fi

# Check for Middleware
[ -f "$project/middleware.ts" ] || [ -f "$project/middleware.js" ] && echo "Middleware: Yes"

# Check for Internationalization
[ -f "$project/next-i18next.config.js" ] || grep -r "next-i18next\|next-intl" package.json >/dev/null && echo "i18n: Yes"
```

### Phase 4: Feature Inventory
For each project, catalog:
- **Router:** App Router / Pages Router / Hybrid
- **Rendering:** SSR, SSG, ISR, CSR, Static Export
- **Features:**
  - Server Components: Yes/No
  - Client Components: Yes/No
  - Server Actions: Yes/No
  - Middleware: Yes/No
  - Image Optimization: Yes/No
  - Font Optimization: Yes/No
  - Script Optimization: Yes/No
  - Middleware: Yes/No
  - Internationalization: Yes/No
  - Middleware: Yes/No
- **Data Fetching:**
  - fetch() with cache: Yes/No
  - generateStaticParams: Yes/No
  - generateMetadata: Yes/No
  - unstable_cache: Yes/No
- **Styling:** Tailwind, CSS Modules, Styled Components, Emotion, CSS-in-JS
- **Database:** Prisma, Drizzle, Supabase, PlanetScale, Neon, None
- **Auth:** NextAuth, Clerk, Supabase Auth, Lucia, Custom, None
- **Deployment:** Vercel, Docker, Kubernetes, Static Export, Node.js Server
- **Testing:** Vitest, Jest, Playwright, Cypress, React Testing Library

### Phase 3: Configuration Analysis
```bash
# Check next.config.js
[ -f "$project/next.config.js" ] && cat "$project/next.config.js"

# Check TypeScript config
[ -f "$project/tsconfig.json" ] && cat "$project/tsconfig.json"

# Check for Turbo
[ -f "$project/turbo.json" ] && echo "Turbo: Yes"
```

### Phase 5: Reporting
Generate:
1. `nextjs-inventory.json` - Complete inventory
2. `nextjs-classification.csv` - Classification spreadsheet
3. `nextjs-feature-map.json` - Feature usage across projects
4. `nextjs-discovery-report.md` - Executive summary

## VALIDATION

- [ ] All Next.js projects discovered
- [ ] Version detection accurate
- [ ] Router detection correct
- [ ] Feature detection > 90% accuracy
- [ ] Reports generated without errors

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Missing next.config.js | Use defaults, log warning |
| Invalid package.json | Skip, log error |
| Missing .next folder | Not built yet, log info |
| TypeScript errors | Log, continue |

## COMPLETION CHECKLIST

- [ ] Inventory complete
- [ ] Classification complete
- [ ] Feature map complete
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*