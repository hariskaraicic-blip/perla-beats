#!/bin/bash
# Problem: Hermes Agent #7 — Cache TTL 5m -> 30m
# Action: Edit config.yaml line: cache_ttl: 5m -> cache_ttl: 30m
# Tool: sed (git-bash MSYS sed)
set -euo pipefail

CONFIG="/c/Users/DT User/AppData/Local/hermes/config.yaml"

echo "[03] Cache TTL fix: 5m -> 30m in config.yaml"

if [ ! -f "$CONFIG" ]; then
    echo "  ERROR: config.yaml not found at $CONFIG" >&2
    exit 1
fi

# Check current value
CURRENT=$(grep -E '^\s*cache_ttl:\s+5m\s*$' "$CONFIG" | head -1 || true)

if [ -z "$CURRENT" ]; then
    ALREADY=$(grep -E '^\s*cache_ttl:\s+30m\s*$' "$CONFIG" | head -1 || true)
    if [ -n "$ALREADY" ]; then
        echo "  Already set to 30m. No change needed."
        exit 0
    else
        echo "  WARN: cache_ttl: 5m not found. File may have been modified." >&2
        exit 1
    fi
fi

# Perform the replacement
sed -i 's/^\([[:space:]]*\)cache_ttl:[[:space:]]*5m$/\1cache_ttl: 30m/' "$CONFIG"

echo "  OK: cache_ttl changed from 5m to 30m"
echo "  Verify with: grep 'cache_ttl:' \"$CONFIG\""
