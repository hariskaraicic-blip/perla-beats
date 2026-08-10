# Repository Audit Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** GIT
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive audit of Git repositories in a workspace.

## INPUTS

- Root directory path to scan
- Include/exclude patterns
- Remote URL patterns

## OUTPUTS

- `git-inventory.json` - Complete repository inventory
- `git-health-report.md` - Health assessment
- `git-cleanup-recommendations.md` - Cleanup recommendations
- `git-audit-report.md` - Executive summary

## PREREQUISITES

- Git 2.30+
- Read access to workspace
- GitHub/GitLab CLI (optional)

## STEPS

### Phase 1: Repository Discovery
```bash
# Find all Git repositories
find /target/path -type d -name ".git" \
  ! -path "*/node_modules/*" \
  ! -path "*/.git/*" \
  > git-repos.txt

# Convert to project paths
sed 's|/\.git$||' git-repos.txt > git-repos-paths.txt
```

### Phase 2: Repository Analysis
```bash
for repo in $(cat git-repos-paths.txt); do
  cd "$repo"
  
  # Basic info
  repo_name=$(basename "$repo")
  remote_url=$(git remote get-url origin 2>/dev/null || echo "no-remote")
  current_branch=$(git branch --show-current)
  
  # Branch info
  branch_count=$(git branch -a | wc -l)
  local_branches=$(git branch | wc -l)
  remote_branches=$(git branch -r | wc -l)
  
  # Commit stats
  total_commits=$(git rev-list --all --count)
  authors=$(git log --all --format='%an' | sort -u | wc -l)
  
  # Status
  status=$(git status --porcelain | wc -l)
  stash_count=$(git stash list | wc -l)
  
  # Size
  repo_size=$(du -sh .git | cut -f1)
  
  # Remotes
  remotes=$(git remote -v)
  
  # Last activity
  last_commit=$(git log -1 --format="%ci %an %s")
  
  # Output CSV line
  echo "$repo,$repo_name,$remote_url,$current_branch,$branch_count,$local_branches,$remote_branches,$total_commits,$authors,$status,$stash_count,$repo_size,$last_commit" >> git-repos-analysis.csv
done
```

### Phase 2: Branch Analysis
```bash
for repo in $(cat git-repos-paths.txt); do
  cd "$repo"
  
  # Find merged branches
  git branch -a --merged | grep -v "^\*" | while read branch; do
    echo "$repo,$branch,merged" >> git-merged-branches.csv
  done
  
  # Find unmerged branches
  git branch -a --no-merged | while read branch; do
    echo "$repo,$branch,unmerged" >> git-unmerged-branches.csv
  done
  
  # Find stale branches (no commits in 90 days)
  git for-each-ref --format='%(refname:short) %(committerdate:iso8601)' refs/heads/ | \
  while read branch date; do
    days_ago=$(( ($(date +%s) - $(date -d "$date" +%s)) / 86400 ))
    if [ $days_ago -gt 90 ]; then
      echo "$repo,$branch,$days_ago" >> git-stale-branches.csv
    fi
  done
done
```

### Phase 3: Commit Analysis
```bash
for repo in $(cat git-repos-paths.txt); do
  cd "$repo"
  
  # Conventional commits compliance
  total=$(git log --oneline -100 | wc -l)
  conventional=$(git log --oneline -100 | grep -E "^[a-f0-9]+ (feat|fix|docs|style|refactor|test|chore|perf|ci|build|revert)(\(.+\))?: " | wc -l)
  
  # Large commits
  git log --all --format="%h %s" --stat | awk '/files? changed/ {files+=$1; insert+=$3; delete+=$5} END {print files, insert, delete}' >> git-commit-stats.csv
  
  # Large files in history
  git log --all --full-history --format="" -- "*.zip" "*.tar" "*.gz" "*.rar" "*.exe" "*.dmg" "*.iso" "*.bin" | sort -u >> git-large-files.csv
done
```

### Phase 3: Remote Analysis
```bash
for repo in $(cat git-repos-paths.txt); do
  cd "$repo"
  
  # Remote URLs
  git remote -v | while read name url type; do
    echo "$repo,$name,$url,$type" >> git-remotes.csv
  done
  
  # Check for upstream
  if git remote get-url upstream >/dev/null 2>&1; then
    echo "$repo,has-upstream" >> git-upstream.csv
  else
    echo "$repo,no-upstream" >> git-upstream.csv
  fi
  
  # Check for fork
  if git remote get-url origin | grep -q "fork"; then
    echo "$repo,fork" >> git-forks.csv
  fi
done
```

### Phase 4: Reporting
Generate:
1. `git-inventory.json` - Complete inventory
2. `git-health-report.md` - Health assessment
3. `git-cleanup-recommendations.md` - Cleanup recommendations
4. `git-audit-report.md` - Executive summary

## VALIDATION

- [ ] All Git repositories discovered
- [ ] Remote URLs valid
- [ ] Branch analysis complete
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Not a git repo | Skip, log warning |
| No remote | Log info, continue |
| Corrupt repo | Skip, log error |

## COMPLETION CHECKLIST

- [ ] Inventory complete
- [ ] Branch analysis complete
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*