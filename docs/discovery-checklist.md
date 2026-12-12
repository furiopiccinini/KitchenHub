# Discovery checklist (Milestone 0)

Use this list before scaffolding the application or installing new major tooling.

## iMac host

- [x] `sw_vers` recorded → see `host-inventory.md`
- [x] Model identifier / CPU / RAM recorded
- [x] Disk type (SSD) and free space recorded
- [ ] Ethernet preferred and tested (currently Wi‑Fi only)
- [ ] DHCP reservation (or static IP) decided
- [ ] mDNS/`kitchenhub.local` tested vs raw IP
- [ ] Sleep / wake / “prevent sleep while server runs” policy decided
- [ ] Extra free disk space or external backup volume planned
- [x] Python / Node / Git versions recorded

## Kindle Fire tablet

- [x] Fire software build recorded (`7.5.1_user_5182520`)
- [x] MAC recorded for DHCP (`F0:A2:25:4A:F6:BF`)
- [x] Default browser recorded (Silk `73.7.5.3683.90.10`)
- [ ] Install Firefox from Amazon Appstore
- [ ] Can open LAN URLs to the iMac in Firefox (`http://<ip>:4200/`)
- [ ] JavaScript / viewport sanity check on KitchenHub home
- [ ] Service Worker availability (yes/no)
- [ ] Screen keep-awake options for cooking mode
- [x] Results written into `kindle-fire-compatibility.md`

## Network / home LAN

- [ ] Router admin access available for DHCP reservation (tablet MAC known)
- [ ] Confirm tablet and iMac on same SSID/LAN
- [ ] Decide HTTP-only on LAN for MVP vs local HTTPS later
- [ ] Confirm no plan to expose FastAPI to the public Internet

## Product decisions

- [x] ADR 001 accepted (Python 3.12, native packaging)
- [ ] Confirm MIT (or other) license before public GitHub
- [x] UI language for MVP: **Italian**
- [x] Git repository initialized at project start

## Gate to Milestone 1

Accepted — proceeding with FastAPI skeleton. Angular/`browserslist` still gated on a Silk smoke test in Milestone 2.
