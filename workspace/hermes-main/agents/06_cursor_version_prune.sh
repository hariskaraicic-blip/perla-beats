#!/bin/bash
# Problem: Cursor Cache #10 — globalStorage ima stariju verziju agent-cli-a (v2026.07.17)
# Action: Remove old version directory (2026.07.17*) keeping najnoviji
# Tool: rm (POSIX)
set -euo pipefail

GLOBALSTORAGE="/c/Users/DT User/AppData/Roaming/Cursor/User/globalStorage"
AGENT_CLI="$GLOBALSTORAGE/anysphere.cursor-agent-worker/agent-cli"
OLD_VERSION_PATTERN="2026.07.17*"

echo "[06] Cursor version pruning: remove $OLD_VERSION_PATTERN"

if [ ! -d "$AGENT_CLI" ]; then
    echo "  WARN: agent-cli directory does not exist at $AGENT_CLI"
    echo "  Nothing to prune."
    exit 0
fi

# List current contents
echo "  Current contents:"
ls -la "$AGENT_CLI" 2>/dev/null || true

# Remove matching old version entries
# Using find for safe pattern matching
REMOVED=0
for item in "$AGENT_CLI"/2026.07.17*; do
    [ -e "$item" ] || continue
    echo "  Removing: $(basename "$item")"
    rm -rf "$item"
    REMOVED=$((REMOVED + 1))
done

if [ "$REMOVED" -eq 0 ]; then
    echo "  No old version (2026.07.17) entries found. Already pruned."
else
    echo "  OK: removed $REMOVED old version entry/entries"
fi
