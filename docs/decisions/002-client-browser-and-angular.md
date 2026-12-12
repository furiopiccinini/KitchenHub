# ADR 002 — Client browser target and Angular PWA

## Status

Accepted (2026-12-11)

## Context

The Kindle Fire ships with Silk `73.x` (roughly Chromium 73). That engine is too old for a modern Angular default build without heavy polyfills and likely version downgrades. The owner can install another browser from the Amazon Appstore.

## Decision

1. **Recommended tablet browser:** **Firefox** from the Amazon Appstore (primary supported client on the Fire).
2. **Silk:** best-effort only; not the design target for Milestone 2+.
3. **Desktop/LAN testing:** Firefox or Chromium-based browsers on other devices remain fully supported.
4. **Frontend:** Angular (standalone) PWA with Italian UI copy for MVP; `browserslist` aimed at reasonably modern Firefox/Chromium, not Chrome 73.
5. If Firefox cannot be installed on this Fire model, re-evaluate (Via Browser / sideload) before forcing a Silk-only stack.

## Consequences

- Milestone 2 can use a current Angular major without catering to Chromium 73.
- Setup docs must tell household users to install Firefox on the Fire.
- A quick Silk smoke test may still be run, but failures there do not block MVP if Firefox works.
