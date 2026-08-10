# Python Discovery Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** PYTHON
**Golden Baseline:** v1.0+

---

## PURPOSE

Discover, catalog, and analyze all Python projects in a workspace.

## INPUTS

- Root directory path to scan
- Include/exclude patterns
- Virtual environment detection

## OUTPUTS

- `python-inventory.json` - Complete Python project inventory
- `python-classification.csv` - Project classification
- `python-dependency-graph.json` - Dependency relationships
- `python-discovery-report.md` - Executive summary

## PREREQUISITES

- Python 3.10+
- uv/pip/poetry/pipenv available
- Read access to workspace

## STEPS

### Phase 1: Python Project Detection
```bash
# Find Python project files
find /target/path -type f \( -name "pyproject.toml" -o -name "setup.py" -o -name "setup.cfg" -o -name "requirements.txt" -o -name "requirements-dev.txt" -o -name "Pipfile" -o -name "poetry.lock" -o -name "uv.lock" \) \
  ! -path "*/.venv/*" \
  ! -path "*/venv/*" \
  ! -path "*/env/*" \
  ! -path "*/.venv/*" \
  ! -path "*/__pycache__/*" \
  ! -path "*/.pytest_cache/*" \
  ! -path "*/.mypy_cache/*" \
  ! -path "*/.ruff_cache/*" \
  ! -path "*/.git/*" \
  > python-project-files.txt

# Deduplicate to project roots
cat python-project-files.txt | xargs -I {} dirname {} | sort -u > python-projects.txt
```

### Phase 2: Package Manager Detection
```bash
for project in $(cat python-projects.txt); do
  pm="pip"
  
  if [ -f "$project/uv.lock" ]; then
    pm="uv"
  elif [ -f "$project/poetry.lock" ]; then
    pm="poetry"
  elif [ -f "$project/Pipfile.lock" ]; then
    pm="pipenv"
  elif [ -f "$project/requirements.txt" ]; then
    pm="pip"
  elif [ -f "$project/pyproject.toml" ]; then
    # Check for tool config
    if grep -q "tool.poetry" "$project/pyproject.toml"; then
      pm="poetry"
    elif grep -q "tool.pdm" "$project/pyproject.toml"; then
      pm="pdm"
    elif grep -q "tool.hatch" "$project/pyproject.toml"; then
      pm="hatch"
    fi
  fi
  
  echo "$project,$pm" >> python-package-managers.csv
done
```

### Phase 2: Project Classification
For each Python project, determine:
- **Type:** CLI tool, Library, API Server, Web App, ML/AI Model, Data Pipeline, ETL, Script, Bot, Lambda, Desktop App, Package, Plugin, Extension, Framework, CLI, Web Framework, ASGI, WSGI, Async Framework, Other
- **Framework:** FastAPI, Django, Flask, Starlette, FastAPI, Litestar, Sanic, Tornado, Bottle, Falcon, Quart, AIOHTTP, Django Ninja, Django REST Framework, FastAPI, SQLAlchemy, Django ORM, Peewee, Tortoise ORM, Pony ORM, SQLModel, Prisma, Django Admin, FastAPI Admin, Django Ninja, FastAPI Users, FastAPI Admin, None
- **Async:** Yes/No (asyncio, trio, anyio)
- **Type Checking:** mypy, pyright, pyre, none
- **Linting:** ruff, flake8, pylint, black, isort, pylama
- **Formatting:** black, ruff, isort, yapf, autopep8
- **Testing:** pytest, unittest, hypothesis, behave, lettuce
- **Packaging:** pyproject.toml (hatchling, setuptools, poetry, flit, pdm), setup.py, setup.cfg
- **Dependency Management:** uv, pip, poetry, pipenv, pdm, conda, conda-lock
- **Virtual Environment:** venv, virtualenv, conda, mamba, poetry, pipenv, uv, direnv

### Phase 2: Framework Detection
```bash
for project in $(cat python-projects.txt); do
  framework="none"
  
  if grep -q '"fastapi"' "$project/pyproject.toml" 2>/dev/null || grep -q '"fastapi"' "$project/requirements.txt" 2>/dev/null; then
    framework="fastapi"
  elif grep -q '"django"' "$project/pyproject.toml" 2>/dev/null || grep -q '"django"' "$project/requirements.txt" 2>/dev/null; then
    framework="django"
  elif grep -q '"flask"' "$project/pyproject.toml" 2>/dev/null || grep -q '"flask"' "$project/requirements.txt" 2>/dev/null; then
    framework="flask"
  elif grep -q '"starlette"' "$project/pyproject.toml" 2>/dev/null; then
    framework="starlette"
  elif grep -q '"litestar"' "$project/pyproject.toml" 2>/dev/null; then
    framework="litestar"
  elif grep -q '"sanic"' "$project/pyproject.toml" 2>/dev/null; then
    framework="sanic"
  elif grep -q '"tornado"' "$project/pyproject.toml" 2>/dev/null; then
    framework="tornado"
  elif grep -q '"bottle"' "$project/pyproject.toml" 2>/dev/null; then
    framework="bottle"
  elif grep -q '"falcon"' "$project/pyproject.toml" 2>/dev/null; then
    framework="falcon"
  elif grep -q '"quart"' "$project/pyproject.toml" 2>/dev/null; then
    framework="quart"
  elif grep -q '"aiohttp"' "$project/pyproject.toml" 2>/dev/null; then
    framework="aiohttp"
  fi
  
  echo "$project,$framework" >> python-frameworks.csv
done
```

### Phase 3: Dependency Analysis
```bash
for project in $(cat python-projects.txt); do
  pm=$(grep "^$project," python-package-managers.csv | cut -d',' -f2)
  
  case $pm in
    uv)
      uv pip list --python "$project/.venv" --format=json > "$project/deps.json" 2>/dev/null || true
      ;;
    poetry)
      cd "$project" && poetry export --format=json > deps.json 2>/dev/null || true
      ;;
    pipenv)
      cd "$project" && pipenv lock --json > deps.json 2>/dev/null || true
      ;;
    pip)
      pip list --format=json > "$project/deps.json" 2>/dev/null || true
      ;;
    pipenv)
      cd "$project" && pipenv lock --json > deps.json 2>/dev/null || true
      ;;
  esac
done
```

### Phase 4: Virtual Environment Detection
```bash
for project in $(cat python-projects.txt); do
  venv_type="none"
  
  if [ -d "$project/.venv" ]; then
    venv_type="venv"
  elif [ -d "$project/venv" ]; then
    venv_type="venv"
  elif [ -d "$project/env" ]; then
    venv_type="virtualenv"
  elif [ -f "$project/Pipfile" ]; then
    venv_type="pipenv"
  elif [ -f "$project/poetry.lock" ]; then
    venv_type="poetry"
  elif [ -f "$project/uv.lock" ]; then
    venv_type="uv"
  fi
  
  echo "$project,$venv_type" >> python-venvs.csv
done
```

### Phase 5: Reporting
Generate:
1. `python-inventory.json` - Complete inventory
2. `python-classification.csv` - Classification spreadsheet
3. `python-dependency-graph.json` - Cross-project dependencies
4. `python-discovery-report.md` - Executive summary

## VALIDATION

- [ ] All Python projects discovered
- [ ] Package manager detection > 95% accurate
- [ ] Framework detection > 90% accurate
- [ ] Virtual environment detection correct
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Invalid pyproject.toml | Skip, log error |
| Missing lockfile | Skip, log warning |
| Corrupt lockfile | Skip, log error |
| Missing venv | Log info, continue |

## COMPLETION CHECKLIST

- [ ] Inventory complete
- [ ] Classification complete
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*