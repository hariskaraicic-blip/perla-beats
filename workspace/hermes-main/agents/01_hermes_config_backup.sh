#!/bin/bash
# Problem: Hermes Agent #10 — Backup strategija
# Action: robocopy /MIR of Hermes local config to backup directory
# Tools: robocopy
set -euo pipefail

# --- Paths ---
SRC_WIN="/c/Users/DT User/AppData/Local/hermes"
DST_WIN="/c/HERMES/backup"
# For robocopy we need Windows-style paths
SRC_ROBO="C:\\Users\\DT User\\AppData\\Local\\hermes"
DST_ROBO="C:\\HERMES\\backup"

# --- Ensure backup root exists ---
mkdir -p "$DST_WIN"

echo "[01] Hermes config backup: $SRC_WIN -> $DST_WIN"

if [ ! -d "$SRC_WIN" ]; then
    echo "  WARN: Source directory does not exist. Nothing to back up."
    exit 0
fi

# --- Robocopy (Windows-native binary, needs Windows-style paths) ---
# /MIR = mirror (equivalent to /E plus /PURGE)
# /R:3 = retry 3 times on failure
# /W:5 = wait 5s between retries
# Call robocopy.exe directly (cmd //c doesn't proxy correctly in git-bash)
ROBO="/c/Windows/System32/robocopy.exe"
"$ROBO" "$SRC_ROBO" "$DST_ROBO" /MIR /R:3 /W:5 > /dev/null 2>&1 || {
    rc=$?
    # robocopy returns bitmask — 0=success, 1=success+dups, 2+=errors
    if [ "$rc" -le 3 ]; then
        echo "  OK: backup completed (robocopy exit=$rc)."
    else
        echo "  FAIL: robocopy error (exit=$rc)." >&2
        exit "$rc"
    fi
}

echo "  Done. Files mirrored to $DST_WIN"
