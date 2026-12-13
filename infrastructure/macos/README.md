# macOS host packaging

Native install helpers for the always-on iMac (no Docker required).

## Backend LaunchAgent

1. Ensure the backend venv exists and migrations are applied.
2. Edit paths inside `launchd/com.kitchenhub.backend.plist` if the repo is not under `/Users/furio/dev/KitchenHub`.
3. Install:

```bash
chmod +x infrastructure/macos/scripts/run-backend.sh
cp infrastructure/macos/launchd/com.kitchenhub.backend.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.kitchenhub.backend.plist
```

Useful commands:

```bash
launchctl kickstart -k gui/$(id -u)/com.kitchenhub.backend
launchctl unload ~/Library/LaunchAgents/com.kitchenhub.backend.plist
```

Logs default to `/Users/Shared/KitchenHub/logs` when that tree exists, otherwise `./logs`.

## Daily backup LaunchAgent

See `docs/backup-restore.md` and `launchd/com.kitchenhub.backup.plist` (runs ~03:15 local time).
