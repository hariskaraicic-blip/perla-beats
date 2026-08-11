#!/bin/bash
# Problem: Hermes Agent #5 — Compression threshold 0.5 -> 0.4
# Action: Edit config.yaml line: threshold: 0.5 -> threshold: 0.4
# Tool: sed (git-bash MSYS sed)
set -euo pipefail

CONFIG="/c/Users/DT User/AppData/Local/hermes/config.yaml"

echo "[02] Compression threshold fix: 0.5 -> 0.4 in config.yaml"

if [ ! -f "$CONFIG" ]; then
    echo "  ERROR: config.yaml not found at $CONFIG" >&2
    exit 1
fi

# Check current value
CURRENT=$(grep -E '^\s*threshold:\s+0\.5\s*$' "$CONFIG" | head -1 || true)

if [ -z "$CURRENT" ]; then
    # Check if already set to 0.4
    ALREADY=$(grep -E '^\s*threshold:\s+0\.4\s*$' "$CONFIG" | head -1 || true)
    if [ -n "$ALREADY" ]; then
        echo "  Already set to 0.4. No change needed."
        exit 0
    else
        echo "  WARN: threshold: 0.5 not found. File may have been modified." >&2
        exit 1
    fi
fi

# Perform the replacement (only first occurrence of threshold: 0.5)
sed -i 's/^\([[:space:]]*\)threshold:[[:space:]]*0\.5$/\1threshold: 0.4/' "$CONFIG"

echo "  OK: threshold changed from 0.5 to 0.4"
echo "  Verify with: grep 'threshold:' \"$CONFIG\""
