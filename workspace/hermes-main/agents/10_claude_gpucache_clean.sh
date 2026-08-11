#!/bin/bash
# Problem: Claude Cache #8 — GPUCache (5.6MB) is stale, causing visual glitches
# Action: Clear all files in Claude\GPUCache\ to force fresh rebuild on next launch
# Tool: rm (POSIX find -delete)
set -euo pipefail

CLAUDE_DIR="/c/Users/DT User/AppData/Roaming/Anthropic/Claude"
GPUCACHE_DIR="$CLAUDE_DIR/GPUCache"

echo "[10] Claude GPUCache clean: $GPUCACHE_DIR"

if [ ! -d "$GPUCACHE_DIR" ]; then
    echo "  WARN: GPUCache directory does not exist at $GPUCACHE_DIR"
    echo "  Claude may not be installed. Nothing to clean."
    exit 0
fi

# Count files before
BEFORE=$(find "$GPUCACHE_DIR" -type f 2>/dev/null | wc -l)

if [ "$BEFORE" -eq 0 ]; then
    echo "  GPUCache is already empty. No action needed."
    exit 0
fi

# Clear contents (dir itself is preserved)
find "$GPUCACHE_DIR" -mindepth 1 -delete 2>/dev/null || true

AFTER=$(find "$GPUCACHE_DIR" -type f 2>/dev/null | wc -l)

echo "  OK: removed $BEFORE files from GPUCache"
echo "  Claude will rebuild GPUCache on next launch + Chrome restart."
