#!/usr/bin/env bash
# Startet TokenScope (falls noetig) und oeffnet es im Standardbrowser.
set -euo pipefail

ROOT="/Users/jonasglatz/dev/code/projects/NEXRON-TokenScope"
PORT="${NEXRON_TOKENSCOPE_PORT:-8787}"
LOG_DIR="$HOME/Library/Logs/TokenScope"
mkdir -p "$LOG_DIR"

if ! curl -fsS "http://127.0.0.1:$PORT/api/health" >/dev/null 2>&1; then
  cd "$ROOT"
  nohup ./start.sh >>"$LOG_DIR/tokenscope.log" 2>&1 &
  for _ in $(seq 1 60); do
    curl -fsS "http://127.0.0.1:$PORT/api/health" >/dev/null 2>&1 && break
    sleep 0.5
  done
fi

open "http://127.0.0.1:$PORT/"
