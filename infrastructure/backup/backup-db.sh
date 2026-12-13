#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
DEFAULT_DB="$ROOT_DIR/backend/data/kitchenhub.db"
SHARED_BACKUPS="/Users/Shared/KitchenHub/backups"
RETENTION_DAYS="${KITCHENHUB_BACKUP_RETENTION:-14}"

resolve_db() {
  if [[ -n "${KITCHENHUB_DB:-}" ]]; then
    echo "$KITCHENHUB_DB"
    return
  fi
  if [[ -n "${DATABASE_URL:-}" && "$DATABASE_URL" == sqlite:////* ]]; then
    echo "${DATABASE_URL#sqlite:///}"
    return
  fi
  if [[ -n "${DATABASE_URL:-}" && "$DATABASE_URL" == sqlite:///* ]]; then
    local rel="${DATABASE_URL#sqlite:///}"
    if [[ "$rel" == /* ]]; then
      echo "$rel"
    else
      echo "$ROOT_DIR/backend/$rel"
    fi
    return
  fi
  echo "$DEFAULT_DB"
}

DB_PATH="$(resolve_db)"
if [[ ! -f "$DB_PATH" ]]; then
  echo "Database not found: $DB_PATH" >&2
  exit 1
fi

if [[ -d "$SHARED_BACKUPS" ]]; then
  BACKUP_DIR="$SHARED_BACKUPS"
else
  BACKUP_DIR="$ROOT_DIR/backups"
fi
mkdir -p "$BACKUP_DIR"

STAMP="$(date -u +%Y%m%d)"
DEST="$BACKUP_DIR/kitchenhub-${STAMP}.db"

sqlite3 "$DB_PATH" ".backup '$DEST'"
echo "Backup written: $DEST"

# Keep newest N dated backups
ls -1t "$BACKUP_DIR"/kitchenhub-*.db 2>/dev/null | tail -n +"$((RETENTION_DAYS + 1))" | while read -r old; do
  rm -f "$old"
  echo "Removed old backup: $old"
done
