# ADR 003 — Optional assistant and Alexa

## Status

Accepted (2026-12-13)

## Context

Milestone 6 adds optional voice/AI features. The core app must remain useful offline from cloud vendors. Alexa requires HTTPS public endpoints and skill publication; a home LAN FastAPI process must not be exposed raw to the Internet.

## Decision

1. **Local assistant first:** KitchenHub ships a deterministic assistant that answers with internal tools (recipe search by ingredients, shopping summary, draft shopping additions) without calling an external LLM.
2. **Cloud LLM optional:** If `AI_API_KEY` / provider settings are configured later, the assistant may enrich suggestions. Mutations still require explicit user confirmation in the UI.
3. **Alexa deferred behind feasibility:** Document requirements and a threat model; do not implement a Custom Skill until HTTPS relay + Italian locale + developer account are validated by the owner.
4. **No Amazon shopping-list API assumption:** Any future skill must write to KitchenHub lists, not Amazon’s native list.

## Consequences

- Households without AI keys get useful “what can I cook?” behavior from local data.
- Alexa work stays documentation + checklist until networking prerequisites exist.
- Security: no secrets in the frontend; assistant confirm endpoint is required for writes.
