# HTML Discovery Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** HTML
**Golden Baseline:** v1.0+

---

## PURPOSE

Systematically discover, catalog, and analyze all HTML projects in a workspace.

## INPUTS

- Root directory path to scan
- File patterns to include/exclude
- Maximum depth for recursive scanning

## OUTPUTS

- `html-inventory.json` - Complete inventory of discovered HTML projects
- `html-classification.csv` - Classification of each project
- `duplicate-report.json` - Identified duplicates
- `html-discovery-report.md` - Human-readable summary

## PREREQUISITES

- Node.js 18+ or Python 3.10+
- Read access to target directories
- `glob` and `fs` modules available

## STEPS

### Phase 1: Discovery Scan
```bash
# Find all HTML files
find /target/path -type f \( -name "*.html" -o -name "*.htm" \) \
  ! -path "*/node_modules/*" \
  ! -path "*/.git/*" \
  ! -path "*/dist/*" \
  ! -path "*/build/*" \
  ! -path "*/.next/*" \
  ! -path "*/.cache/*" \
  > html-files.txt
```

### Phase 2: Project Detection
Group HTML files into projects by:
1. Common parent directory with `index.html`
2. Presence of assets/ folder
3. Presence of css/, js/, images/ folders
4. Package.json or similar config files

### Phase 3: Classification
For each project, determine:
- **Type:** Static site, SPA template, Component library, Email template, Landing page, Dashboard, Admin panel, Blog, Documentation, Dashboard, E-commerce, Admin, Portfolio, Blog, Landing, Other
- **Framework:** Plain HTML, Bootstrap, Tailwind, React (static export), Vue (static export), Astro, Eleventy, Hugo, Jekyll, Unknown
- **Build System:** None, Vite, Webpack, Parcel, esbuild, Astro, Next.js (export), Eleventy, Hugo, Jekyll, Unknown
- **Purpose:** Production, Prototype, Template, Learning, Archive, Template, Component, Email, Landing, Dashboard, Admin, Blog, Docs, Portfolio, Other

### Phase 4: Quality Analysis
For each project:
- HTML validation (W3C validator)
- Accessibility scan (axe-core)
- Performance audit (Lighthouse)
- SEO audit
- Security headers check

### Phase 5: Duplicate Detection
- Compare file hashes (SHA256)
- Compare DOM structure similarity
- Compare asset fingerprints
- Report clusters of duplicates

### Phase 6: Reporting
Generate:
1. `html-inventory.json` - Machine-readable inventory
2. `html-classification.csv` - Spreadsheet-friendly classification
3. `duplicate-report.json` - Duplicate clusters with recommendations
4. `html-discovery-report.md` - Executive summary

## VALIDATION

- [ ] All HTML files discovered
- [ ] No false positives in project detection
- [ ] Classification accuracy > 90%
- [ ] Duplicates correctly identified
- [ ] Reports generate without errors
- [ ] Output matches manual verification

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Permission denied | Skip directory, log warning |
| File too large | Stream processing, chunked read |
| Encoding error | Try UTF-8, fallback to latin1 |
| Symlink loop | Track visited, max depth 10 |

## COMPLETION CHECKLIST

- [ ] Inventory complete
- [ ] Classification complete
- [ ] Duplicates identified
- [ ] Reports generated
- [ ] Validation passed

---

*Workflow v1.0 | Baseline: v1.0+*