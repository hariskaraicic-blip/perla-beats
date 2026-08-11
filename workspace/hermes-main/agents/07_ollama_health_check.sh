#!/bin/bash
# Problem: Ollama #10 — Nema heartbeat monitoring
# Action: curl Ollama API /api/ps, extract .models via jq, append to health log
# Tools: curl, jq
set -euo pipefail

OLLAMA_HOST="127.0.0.1"
OLLAMA_PORT="11434"
OLLAMA_API="http://${OLLAMA_HOST}:${OLLAMA_PORT}/api/ps"
LOG_DIR="/c/Users/DT User/HERMES/logs"
LOG_FILE="$LOG_DIR/ollama_health.log"

echo "[07] Ollama health check: $OLLAMA_API -> $LOG_FILE"

# Ensure log directory exists
mkdir -p "$LOG_DIR"

# Fetch and parse — jq extracts .models array as compact JSON
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
RESPONSE=$(curl -sf --max-time 10 "$OLLAMA_API" 2>/dev/null) || {
    echo "  ERROR: Could not reach Ollama at $OLLAMA_API" >&2
    echo "$TIMESTAMP | ERROR: connection failed" >> "$LOG_FILE"
    exit 1
}

# Extract .models and format as compact JSON
MODELS=$(echo "$RESPONSE" | jq -c '.models' 2>/dev/null) || {
    echo "  ERROR: jq failed to parse response" >&2
    echo "$TIMESTAMP | ERROR: jq parse failure" >> "$LOG_FILE"
    exit 1
}

# Append timestamped entry to log
echo "$TIMESTAMP | models: $MODELS" >> "$LOG_FILE"

echo "  OK: health log updated at $LOG_FILE"
echo "  Current line count: $(wc -l < "$LOG_FILE")"
