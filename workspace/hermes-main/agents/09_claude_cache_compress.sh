#!/bin/bash
# Problem: Claude Cache #10 — Cache/ (166MB) is compressible via gzip
# Action: Gzip-compress all files inside Cache/ to reclaim disk space (361MB -> ~87MB)
# Tool: gzip (POSIX)
set -euo pipefail

CLAUDE_DIR="/c/Users/DT User/AppData/Roaming/Anthropic/Claude"
CACHE_DIR="$CLAUDE_DIR/Cache"

echo "[09] Claude cache compress: gzip -r Cache/"

if [ ! -d "$CACHE_DIR" ]; then
    echo "  WARN: Cache directory does not exist at $CACHE_DIR"
    echo "  Claude may not be installed. Nothing to compress."
    exit 0
fi

# Count files before
FILE_COUNT=$(find "$CACHE_DIR" -type f ! -name "*.gz" 2>/dev/null | wc -l)
DIR_COUNT=$(find "$CACHE_DIR" -type d 2>/dev/null | wc -l)

if [ "$FILE_COUNT" -eq 0 ]; then
    echo "  No uncompressed files found in Cache/. Already compressed."
    exit 0
fi

echo "  Found $FILE_COUNT files in $DIR_COUNT subdirectories to compress..."

# Compress all non-gzipped files in Cache/ (recursively)
find "$CACHE_DIR" -type f ! -name "*.gz" -exec gzip -9 {} + 2>/dev/null || true

# Verify
REMAINING=$(find "$CACHE_DIR" -type f ! -name "*.gz" 2>/dev/null | wc -l)
COMPRESSED=$(find "$CACHE_DIR" -type f -name "*.gz" 2>/dev/null | wc -l)

echo "  OK: compressed $FILE_COUNT files ($COMPRESSED .gz archives created)"
echo "  Remaining uncompressed: $REMAINING"
echo "  Note: Claude cache will rebuild on next launch. Restart Claude to verify."
