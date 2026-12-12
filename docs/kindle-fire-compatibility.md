# Kindle Fire compatibility — checklist & findings

> Status: **partial survey** (device reported by owner, 2026-12-10)  
> The Fire tablet is a PWA client only. Do not assume modern Android, Google Play, or custom ROM support.

## Device identity

| Field | Value |
| --- | --- |
| Marketing / family | Amazon Fire tablet |
| Fire software build | `7.5.1_user_5182520` |
| Wi‑Fi MAC (LAN / DHCP) | `F0:A2:25:4A:F6:BF` |
| Browser | Silk `73.7.5.3683.90.10` |
| Reported OS string | Android `4.0.3`, device `KFTT`, build `IML74K` |

### Interpretation notes

- **Silk 73.x** is the planning baseline for JS/CSS: treat the client like a **Chromium ~73** browser (2019-era). Avoid relying on optional chaining without transpile, modern CSS (`gap` in flex is OK in 73; many newer APIs are not).
- The **KFTT / Android 4.0.3** string matches older Kindle Fire HD naming and may be a legacy/User-Agent artifact. Prefer a live feature probe from Silk over assuming Ice Cream Sandwich capabilities.
- Wake Lock API, modern PWA install prompts, and ES2022-native Angular builds are **high risk** on this client. Milestone 2 must verify a built app in Silk on the LAN.

## Recommended browser

**Use Firefox from the Amazon Appstore** as the primary KitchenHub client on this tablet.

| Option | Recommendation |
| --- | --- |
| **Firefox** (Amazon Appstore) | **Preferred** — usually the best modern engine available without sideloading Google Play |
| Silk (built-in) | Fallback only; Chromium ~73 is too old for the Angular target |
| Chrome | Only if Google Play / sideload is already set up — more friction than Firefox |
| Random APK browsers | Avoid unless Firefox is unavailable |

USB to the Mac is not required; install Firefox on the tablet, join the same Wi‑Fi, open `http://<iMac-IP>:4200/` (dev) or the served app URL.

## Browser & web platform

| Check | How to verify | Result |
| --- | --- | --- |
| Default browser name/version | Silk About | Silk `73.7.5.3683.90.10` |
| Alternative browsers available | Install **Firefox** from Amazon Appstore | Recommended |
| JavaScript enabled | Simple page | Assume yes; confirm on LAN |
| Viewport / responsive layout | Open KitchenHub UI | _TBD_ (Milestone 2) |
| Service Worker support | Runtime check | _TBD_ — do not require for MVP core UX |
| Local Storage / IndexedDB | Runtime check | _TBD_ |
| Wake Lock API | Runtime check | Likely missing — plan manual keep-awake |
| Fullscreen / kiosk-like mode | Manual test | _TBD_ |
| Keep screen awake manually | Display settings | _TBD_ |

## Network reachability

| Check | Result |
| --- | --- |
| Same Wi‑Fi as iMac | Expected for MVP |
| Can open `http://<iMac-IP>:PORT/` | _TBD_ after backend is running |
| Can open `http://kitchenhub.local:PORT/` | _TBD_ |
| USB connection to Mac | **Not required** for development; browser over LAN is enough |

## UX constraints

- Large touch targets (≥ 44–48 CSS px).
- No hover-only interactions.
- Italian UI copy for MVP.
- Cooking mode: assume manual display keep-awake.
- Angular version: choose after serving a smoke page to Silk; prefer transpile + polyfills over bleeding-edge defaults.

## Decision gates before Milestone 2 (PWA shell)

1. Serve a minimal static/Angular smoke page to Silk on LAN.
2. Record console errors and unsupported APIs.
3. Lock Angular major + `browserslist` (+ polyfills if needed).
4. Document kiosk / always-on display approach for cooking mode.
