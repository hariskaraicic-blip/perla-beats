# Vite Discovery Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** VITE
**Golden Baseline:** v1.0+

---

## PURPOSE

Discover, catalog, and analyze all Vite projects in a workspace.

## INPUTS

- Root directory path to scan
- Include/exclude patterns
- Framework detection (React, Vue, Svelte, Solid, vanilla)

## OUTPUTS

- `vite-inventory.json` - Complete Vite project inventory
- `vite-classification.csv` - Project classification
- `vite-plugin-map.json` - Plugin usage across projects
- `vite-discovery-report.md` - Executive summary

## PREREQUISITES

- Node.js 18+
- pnpm/npm/yarn available
- Read access to workspace

## STEPS

### Phase 1: Vite Project Detection
```bash
# Find Vite projects by package.json dependencies
find /target/path -name "package.json" \
  ! -path "*/node_modules/*" \
  ! -path "*/.git/*" \
  ! -path "*/dist/*" \
  ! -path "*/build/*" \
  ! -path "*/.vite/*" | \
while read pkg; do
  if grep -q '"vite"' "$pkg" || grep -q '"@vitejs/' "$pkg"; then
    dirname "$pkg" >> vite-projects.txt
  fi
done
```

### Phase 2: Framework Detection
```bash
# Determine framework
for project in $(cat vite-projects.txt); do
  framework="vanilla"
  
  if grep -q '"@vitejs/plugin-react' "$project/package.json"; then
    framework="react"
  elif grep -q '"@vitejs/plugin-vue' "$project/package.json"; then
    framework="vue"
  elif grep -q '"@vitejs/plugin-svelte' "$project/package.json"; then
    framework="svelte"
  elif grep -q '"@vitejs/plugin-solid' "$project/package.json"; then
    framework="solid"
  elif grep -q '"@vitejs/plugin-preact' "$project/package.json"; then
    framework="preact"
  fi
  
  echo "$project,$framework" >> vite-frameworks.csv
done
```

### Phase 3: Plugin Analysis
```bash
# Extract all Vite plugins
for project in $(cat vite-projects.txt); do
  if [ -f "$project/vite.config.ts" ] || [ -f "$project/vite.config.js" ]; then
    grep -E "import.*from.*['\"](@vitejs/|vite-plugin-)" "$project/vite.config.*" | \
    sed -E "s/.*from ['\"]([^'\"]+)['\"].*/\1/" | \
    sort -u | \
    while read plugin; do
      echo "$project,$plugin" >> vite-plugins.csv
    done
  fi
done
```

### Phase 3: Build Configuration Analysis
```bash
# Analyze build config
for project in $(cat vite-projects.txt); do
  config="$project/vite.config.ts"
  [ -f "$config" ] || config="$project/vite.config.js"
  
  if [ -f "$config" ]; then
    # Check for library mode
    grep -q "lib:" "$config" && echo "$project,library" >> vite-library-mode.csv
    
    # Check for multi-page
    grep -q "build.rollupOptions.input" "$config" && echo "$project,multi-page" >> vite-multi-page.csv
    
    # Check for SSR
    grep -q "ssr:" "$config" && echo "$project,ssr" >> vite-ssr.csv
    
    # Check for worker
    grep -q "worker:" "$config" && echo "$project,worker" >> vite-worker.csv
  fi
done
```

### Phase 4: Plugin Inventory
```bash
# Common plugin categories
# Build: vite-plugin-pwa, vite-plugin-compression, vite-plugin-imagemin
# Dev: vite-plugin-mock, vite-plugin-inspect, vite-plugin-environment
# Framework: @vitejs/plugin-react, @vitejs/plugin-vue, @vitejs/plugin-svelte
# CSS: vite-plugin-css-injected-by-js, vite-plugin-tailwindcss
# Optimization: vite-plugin-compression, vite-plugin-image-optimizer
# PWA: vite-plugin-pwa
# Mock: vite-plugin-mock, vite-plugin-mock-dev-server
```

### Phase 5: Reporting
Generate:
1. `vite-inventory.json` - Complete inventory
2. `vite-classification.csv` - Framework classification
3. `vite-plugin-map.json` - Plugin usage heatmap
4. `vite-discovery-report.md` - Executive summary

## VALIDATION

- [ ] All Vite projects discovered
- [ ] Framework detection 100% accurate
- [ ] Plugin inventory complete
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Missing vite.config | Use defaults, log warning |
| Invalid config syntax | Skip, log error |
| Missing package.json | Skip, log warning |

## COMPLETION CHECKLIST

- [ ] Inventory complete
- [ ] Classification complete
- [ ] Plugin map complete
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*