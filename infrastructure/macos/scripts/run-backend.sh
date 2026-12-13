#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../../.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
LOG_DIR="${KITCHENHUB_LOG_DIR:-/Users/Shared/KitchenHub/logs}"
if [[ ! -d "$(dirname "$LOG_DIR")" ]]; then
  LOG_DIR="$ROOT_DIR/logs"
fi
mkdir -p "$LOG_DIR"

cd "$BACKEND_DIR"
# shellcheck disable=SC1091
source .venv/bin/activate

if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

exec uvicorn app.main:app \
  --host "${HOST:-0.0.0.0}" \
  --port "${PORT:-8000}" \
  >>"$LOG_DIR/backend.stdout.log" \
  2>>"$LOG_DIR/backend.stderr.log"
