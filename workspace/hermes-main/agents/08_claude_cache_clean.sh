#!/bin/bash
# Problem: Claude Cache #1 — Cache/ (166MB) + Code Cache/ (144MB) = 310MB
# Action: Remove all contents inside Cache/ and Code Cache/ directories
# Tool: rm (POSIX find -delete)
set -euo pipefail

CLAUDE_DIR="/c/Users/DT User/AppData/Roaming/Anthropic/Claude"

echo "[08] Claude cache clean: Cache/ + Code Cache/"

if [ ! -d "$CLAUDE_DIR" ]; then
    echo "  WARN: Claude directory does not exist at $CLAUDE_DIR"
    echo "  Claude may not be installed. Nothing to clean."
    exit 0
fi

TOTAL_REMOVED=0

for subdir in "Cache" "Code Cache"; do
    TARGET="$CLAUDE_DIR/$subdir"
    if [ -d "$TARGET" ]; then
        BEFORE=$(find "$TARGET" -type f 2>/dev/null | wc -l)
        find "$TARGET" -mindepth 1 -delete 2>/dev/null || true
        AFTER=$(find "$TARGET" -type f 2>/dev/null | wc -l)
        REMOVED=$((BEFORE - AFTER))
        TOTAL_REMOVED=$((TOTAL_REMOVED + REMOVED))
        echo "  Cleaned $subdir: removed $REMOVED files"
    else
        echo "  $subdir not found — skipping"
    fi
done

echo "  OK: total $TOTAL_REMOVED files removed from Claude cache"
