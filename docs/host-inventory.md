# Host inventory — iMac KitchenHub

> Collected: 2026-12-10  
> Purpose: Milestone 0 discovery. Do not store serial numbers, MACs, or credentials here.

## macOS

| Field | Value |
| --- | --- |
| Product | macOS |
| Version | 12.6.5 (Monterey) |
| Build | 21G531 |

**Note:** Do not upgrade macOS without a recovery plan. Monterey is past Apple security support; stay on it only if hardware or software constraints require it.

## Hardware

| Field | Value |
| --- | --- |
| Model name | iMac |
| Model identifier | iMac16,2 |
| Approx. generation | Late 2015 |
| CPU | Quad-Core Intel Core i5 @ 2.8 GHz |
| Cores | 4 |
| RAM | 16 GB |
| Chipset / firmware | Intel, SMC present |

## Storage

| Field | Value |
| --- | --- |
| Physical drive | CT1000MX500SSD1 (Crucial MX500-class) |
| Medium | SSD |
| Protocol | SATA |
| Capacity | ~1 TB (APFS) |
| Free space (approx.) | ~63 GB |
| Volume layout | APFS container with system + data volumes |

**Risk:** Free space is limited (~63 GB). KitchenHub itself needs little disk, but backups, media, Node/Python toolchains, and system updates do. Plan cleanup or external backup before large installs.

## Network (observed at discovery)

| Field | Value |
| --- | --- |
| Ethernet (`en0`) | Present, **inactive** at discovery time |
| Wi‑Fi (`en1`) | Active |
| LAN IPv4 (Wi‑Fi) | `192.168.1.117/24` |
| Preferred host networking | Ethernet + DHCP reservation (not yet configured) |

## Tooling already present

| Tool | Version / path |
| --- | --- |
| Python (system previously) | 3.10.2 (`/Library/Frameworks/Python.framework/Versions/3.10/bin/python3`) |
| Python (KitchenHub target) | **3.12.16** via Homebrew (`/usr/local/bin/python3.12`) |
| Node.js | v20.19.0 |
| npm | 10.8.2 |
| Git | 2.37.1 (Apple Git-137.1) |

## Compatibility notes for KitchenHub

- **Native install preferred:** FastAPI + venv + launchd fits this host well.
- **Docker Desktop:** recent versions often require newer macOS; treat Docker as optional portability later, not as MVP prerequisite.
- **Python 3.10:** acceptable for FastAPI / SQLAlchemy 2 / Alembic / pytest on Monterey.
- **Node 20 LTS:** suitable to build a modern Angular app; browser target on the Kindle Fire may force a more conservative Angular/browserlist setting.
- **16 GB RAM:** comfortable for backend + occasional frontend builds; avoid heavy concurrent Docker + IDE + builds if RAM pressure appears.

## Open host actions

- [ ] Prefer Ethernet for the always-on host; reserve a stable IP on the router.
- [ ] Decide whether `kitchenhub.local` (mDNS) works on the home LAN; fall back to reserved IP.
- [ ] Free additional disk space or attach external backup volume.
- [ ] Confirm sleep/power settings so the server stays reachable while the display sleeps.
