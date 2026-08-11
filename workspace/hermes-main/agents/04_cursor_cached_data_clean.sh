#!/bin/bash
# Problem: Cursor Cache #2 — CachedData (320MB) blokiraju brz startup
# Action: Delete all files inside Cursor\CachedData\* to reclaim ~320MB
# Tool: rm (POSIX)
set -euo pipefail

CURSOR_DIR="/c/Users/DT User/AppData/Roaming/Cursor"
TARGET="$CURSOR_DIR/CachedData"

echo "[04] Cursor CachedData cleanup: $TARGET"

if [ ! -d "$TARGET" ]; then
    echo "  WARN: $TARGET does not exist. Nothing to clean."
    exit 0
fi

# Count files before deletion
BEFORE=$(find "$TARGET" -type f 2>/dev/null | wc -l)

# Remove contents (not the dir itself)
find "$TARGET" -mindepth 1 -delete 2>/dev/null || true

AFTER=$(find "$TARGET" -type f 2>/dev/null | wc -l)
RECLAIMED=$((BEFORE - AFTER))

echo "  OK: removed $RECLAIMED files from CachedData"
echo "  Remaining files: $AFTER"
