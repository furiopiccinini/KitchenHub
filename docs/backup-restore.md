# Backup and restore

KitchenHub uses SQLite. Always back up with the SQLite Online Backup API / `.backup`, never with a naive copy of a live DB file.

## Recommended layout

```text
/Users/Shared/KitchenHub/
├── data/kitchenhub.db
├── media/
├── backups/
└── logs/
```

## Manual backup

From the repo:

```bash
./infrastructure/backup/backup-db.sh
```

Defaults:

- Source DB: `DATABASE_URL` / `KITCHENHUB_DB` or `backend/data/kitchenhub.db`
- Destination: `/Users/Shared/KitchenHub/backups` if present, else `./backups`
- Retention: keep the newest **14** daily backups

## Restore (documented test)

1. Stop the backend (`launchctl` or Ctrl-C).
2. Copy a backup aside, then restore:

```bash
./infrastructure/backup/restore-db.sh /path/to/kitchenhub-YYYYMMDD.db
```

3. Start the backend and check `GET /health`.
4. Open the PWA and confirm recipes/shopping still load.

## Automated daily backup (optional)

A LaunchAgent example is in `infrastructure/macos/launchd/com.kitchenhub.backup.plist`.
Load it after editing paths for your user:

```bash
cp infrastructure/macos/launchd/com.kitchenhub.backup.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.kitchenhub.backup.plist
```
