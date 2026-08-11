#!/bin/bash
# Problem: Cursor Cache #8 — Telemetry nije isključen u settings.json
# Action: Set "telemetry.enable": false in Cursor User/settings.json
# Tools: jq (JSON edit), sed (fallback)
set -euo pipefail

SETTINGS="/c/Users/DT User/AppData/Roaming/Cursor/User/settings.json"
# jq.exe (Windows binary) can't resolve MSYS paths — convert to Windows-style
SETTINGS_WIN=$(cygpath -w "$SETTINGS")

echo "[05] Cursor telemetry disable: settings.json"

if [ ! -f "$SETTINGS" ]; then
    echo "  ERROR: settings.json not found at $SETTINGS" >&2
    exit 1
fi

# Use jq to add/modify telemetry.enable
# jq handles both cases: key exists or doesn't exist
# Path converted via cygpath because jq.exe needs Windows-style paths
TMP_WIN=$(cygpath -w "$SETTINGS.tmp")
jq '. + {"telemetry.enable": false}' "$SETTINGS_WIN" > "$SETTINGS.tmp"

# Validate the output is valid JSON before replacing
if jq empty "$TMP_WIN" 2>/dev/null; then
    mv "$SETTINGS.tmp" "$SETTINGS"
    echo "  OK: telemetry.enable set to false"
else
    echo "  ERROR: jq produced invalid JSON. Original settings.json preserved." >&2
    rm -f "$SETTINGS.tmp"
    exit 1
fi
echo "  Verify: jq '.\"telemetry.enable\"' \"$SETTINGS_WIN\""
