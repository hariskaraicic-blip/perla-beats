# Node.js Discovery Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** NODE
**Golden Baseline:** v1.0+

---

## PURPOSE

Discover, catalog, and analyze all Node.js projects in a workspace.

## INPUTS

- Root directory path to scan
- Include/exclude patterns
- Package manager detection (pnpm, npm, yarn)

## OUTPUTS

- `node-inventory.json` - Complete Node.js project inventory
- `node-classification.csv` - Project classification
- `node-dependency-graph.json` - Dependency relationships
- `node-discovery-report.md` - Executive summary

## PREREQUISITES

- Node.js 18+
- pnpm/npm/yarn available
- Read access to workspace

## STEPS

### Phase 1: Node.js Project Detection
```bash
# Find all package.json files
find /target/path -name "package.json" \
  ! -path "*/node_modules/*" \
  ! -path "*/.git/*" \
  ! -path "*/dist/*" \
  ! -path "*/build/*" \
  ! -path "*/.next/*" \
  > package-files.txt

# Filter for Node.js projects (has main/exports/scripts)
for pkg in $(cat package-files.txt); do
  if jq -e '.main or .exports or .scripts' "$pkg" >/dev/null 2>&1; then
    dirname "$pkg" >> node-projects.txt
  fi
done
```

### Phase 2: Project Classification
For each Node.js project, determine:
- **Type:** CLI tool, Library, API Server, Web Server, Worker, Microservice, Lambda, Bot, Script, Build tool, Test runner, Linter, Formatter, Compiler, Bundler, Dev server, Proxy, Gateway, Middleware, Utility, Other
- **Framework:** Fastify, Express, Hono, Hapi, Koa, NestJS, Adonis, Fastify, Custom, None
- **Runtime:** Node.js 20+, Bun, Deno, Cloudflare Workers, Vercel Edge, AWS Lambda, Cloudflare Workers
- **Module System:** ESM, CommonJS, Dual, TypeScript
- **Package Manager:** pnpm, npm, yarn, bun
- **Testing:** Vitest, Jest, Node test runner, Mocha, Ava, Tap
- **Linting:** ESLint, Prettier, Oxlint, Biome
- **Type Checking:** TypeScript, JSDoc, None
- **Build:** tsup, tsx, esbuild, swc, babel, tsc, unbuild, rollup, webpack, vite

### Phase 2: Framework Detection
```bash
for project in $(cat node-projects.txt); do
  framework="none"
  
  if grep -q '"fastify"' "$project/package.json"; then
    framework="fastify"
  elif grep -q '"express"' "$project/package.json"; then
    framework="express"
  elif grep -q '"hono"' "$project/package.json"; then
    framework="hono"
  elif grep -q '"@nestjs/' "$project/package.json"; then
    framework="nestjs"
  elif grep -q '"koa"' "$project/package.json"; then
    framework="koa"
  elif grep -q '"hapi"' "$project/package.json"; then
    framework="hapi"
  elif grep -q '"@adonisjs/' "$project/package.json"; then
    framework="adonis"
  fi
  
  echo "$project,$framework" >> node-frameworks.csv
done
```

### Phase 3: Runtime Detection
```bash
for project in $(cat node-projects.txt); do
  runtime="node"
  
  if [ -f "$project/bun.lockb" ] || [ -f "$project/bun.lock" ]; then
    runtime="bun"
  elif [ -f "$project/deno.json" ] || [ -f "$project/deno.jsonc" ]; then
    runtime="deno"
  elif grep -q '"cloudflare:workers' "$project/package.json"; then
    runtime="cloudflare-workers"
  elif grep -q '"vercel' "$project/package.json"; then
    runtime="vercel-edge"
  fi
  
  echo "$project,$runtime" >> node-runtimes.csv
done
```

### Phase 3: Module System Detection
```bash
for project in $(cat node-projects.txt); do
  module_system="commonjs"
  
  if jq -e '.type == "module"' "$project/package.json" >/dev/null 2>&1; then
    module_system="esm"
  elif jq -e '.exports' "$project/package.json" >/dev/null 2>&1; then
    if jq -e '.exports | has("import")' "$project/package.json" >/dev/null 2>&1; then
      module_system="dual"
    else
      module_system="esm"
    fi
  fi
  
  echo "$project,$module_system" >> node-module-systems.csv
done
```

### Phase 3: Package Manager Detection
```bash
for project in $(cat node-projects.txt); do
  pm="npm"
  
  if [ -f "$project/pnpm-lock.yaml" ] || [ -f "$project/pnpm-lock.yaml" ]; then
    pm="pnpm"
  elif [ -f "$project/yarn.lock" ]; then
    pm="yarn"
  elif [ -f "$project/bun.lockb" ] || [ -f "$project/bun.lock" ]; then
    pm="bun"
  fi
  
  echo "$project,$pm" >> node-package-managers.csv
done
```

### Phase 4: Dependency Analysis
```bash
# Build dependency graph
for project in $(cat node-projects.txt); do
  pm=$(grep "^$project," node-package-managers.csv | cut -d',' -f2)
  
  case $pm in
    pnpm) pnpm list --json --depth=0 --prefix "$project" > "$project/deps.json" ;;
    npm) npm list --json --prefix "$project" > "$project/deps.json" ;;
    yarn) yarn list --json --prefix "$project" > "$project/deps.json" ;;
    bun) bun pm ls --json --cwd "$project" > "$project/deps.json" ;;
  esac
done
```

### Phase 4: Reporting
Generate:
1. `node-inventory.json` - Complete inventory
2. `node-classification.csv` - Classification spreadsheet
3. `node-dependency-graph.json` - Cross-project dependencies
4. `node-discovery-report.md` - Executive summary

## VALIDATION

- [ ] All Node.js projects discovered
- [ ] Framework detection > 95% accurate
- [ ] Runtime detection correct
- [ ] Module system detection accurate
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Invalid package.json | Skip, log error |
| Missing lockfile | Skip, log warning |
| Corrupt lockfile | Skip, log error |

## COMPLETION CHECKLIST

- [ ] Inventory complete
- [ ] Classification complete
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*