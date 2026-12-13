#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
DEFAULT_DB="$ROOT_DIR/backend/data/kitchenhub.db"

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 /path/to/kitchenhub-YYYYMMDD.db [target-db-path]" >&2
  exit 1
fi

SRC="$1"
if [[ ! -f "$SRC" ]]; then
  echo "Backup not found: $SRC" >&2
  exit 1
fi

TARGET="${2:-}"
if [[ -z "$TARGET" ]]; then
  if [[ -n "${KITCHENHUB_DB:-}" ]]; then
    TARGET="$KITCHENHUB_DB"
  else
    TARGET="$DEFAULT_DB"
  fi
fi

mkdir -p "$(dirname "$TARGET")"
if [[ -f "$TARGET" ]]; then
  SAFETY="$TARGET.pre-restore-$(date -u +%Y%m%dT%H%M%SZ).db"
  cp "$TARGET" "$SAFETY"
  echo "Existing DB copied to $SAFETY"
fi

cp "$SRC" "$TARGET"
echo "Restored $SRC -> $TARGET"
echo "Start the backend and verify GET /health before using the app."
