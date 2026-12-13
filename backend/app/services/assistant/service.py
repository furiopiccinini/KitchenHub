from __future__ import annotations

import re
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import Settings
from app.models.recipe import Recipe
from app.schemas.assistant import (
    AssistantAskResponse,
    ProposedAction,
    RecipeSuggestion,
)
from app.schemas.shopping import ShoppingItemCreate
from app.services.recipes.normalize import normalize_ingredient_name
from app.services.shopping import service as shopping_service

_PENDING: dict[str, dict[str, Any]] = {}


def status_payload(settings: Settings) -> dict[str, object]:
    return {
        "local_tools": True,
        "cloud_ai": settings.cloud_ai_enabled,
        "alexa": settings.alexa_enabled,
        "provider": settings.ai_provider if settings.cloud_ai_enabled else "local",
        "notes": (
            "Assistente locale attivo. Cloud LLM e Alexa restano opzionali e disabilitati "
            "finché non configurati."
        ),
    }


def _tokenize(text: str) -> list[str]:
    parts = re.split(r"[,;/]|\be\b|\band\b", text, flags=re.IGNORECASE)
    return [normalize_ingredient_name(part) for part in parts if part.strip()]


def _extract_ingredients(message: str, explicit: list[str]) -> list[str]:
    found = [normalize_ingredient_name(item) for item in explicit if item.strip()]
    if found:
        return found
    # Heuristic: "con uova, latte" / "con uova e latte"
    match = re.search(
        r"(?:con|with)\s+(.+)$",
        message.strip(),
        flags=re.IGNORECASE,
    )
    if match:
        return [token for token in _tokenize(match.group(1)) if token]
    return [token for token in _tokenize(message) if token]


def suggest_recipes_for_ingredients(
    db: Session,
    ingredients: list[str],
    *,
    limit: int = 8,
) -> list[RecipeSuggestion]:
    if not ingredients:
        return []
    recipes = list(
        db.scalars(
            select(Recipe)
            .options(selectinload(Recipe.ingredients))
            .order_by(Recipe.updated_at.desc())
        ).all()
    )
    scored: list[RecipeSuggestion] = []
    wanted = set(ingredients)
    for recipe in recipes:
        names = {
            normalize_ingredient_name(item.display_name)
            for item in recipe.ingredients
            if item.display_name
        }
        matched = sorted(
            name
            for name in wanted
            if any(name in hay or hay in name for hay in names)
        )
        if not matched:
            continue
        scored.append(
            RecipeSuggestion(
                id=recipe.id,
                title=recipe.title,
                matched_ingredients=matched,
                missing_count=max(0, len(wanted) - len(matched)),
            )
        )
    scored.sort(key=lambda row: (-len(row.matched_ingredients), row.missing_count, row.title))
    return scored[:limit]


def ask(
    db: Session,
    *,
    message: str,
    ingredients: list[str],
    settings: Settings,
) -> AssistantAskResponse:
    del settings  # cloud path reserved; local tools only for now
    lowered = message.lower()
    tokens = _extract_ingredients(message, ingredients)

    if any(word in lowered for word in ("spesa", "shopping", "lista")):
        shopping_service.ensure_default_list(db)
        lists = shopping_service.list_shopping_lists(db)
        primary = lists[0]
        unchecked = [item for item in primary.items if not item.is_checked]
        if not unchecked:
            reply = f"La lista “{primary.name}” non ha articoli da comprare."
        else:
            preview = ", ".join(item.display_name for item in unchecked[:8])
            more = "" if len(unchecked) <= 8 else f" (+{len(unchecked) - 8})"
            reply = f"Nella spesa ci sono {len(unchecked)} articoli: {preview}{more}."
        return AssistantAskResponse(reply=reply, used_cloud_ai=False)

    suggestions = suggest_recipes_for_ingredients(db, tokens)
    proposed: list[ProposedAction] = []

    if suggestions:
        top = suggestions[0]
        recipe = db.get(Recipe, top.id)
        if recipe is not None and recipe.ingredients:
            action_id = str(uuid.uuid4())
            items = [
                {
                    "display_name": item.display_name,
                    "quantity": item.quantity,
                    "unit": item.unit,
                }
                for item in recipe.ingredients
            ]
            action = ProposedAction(
                id=action_id,
                type="add_shopping_items",
                summary=f"Aggiungere gli ingredienti di “{recipe.title}” alla spesa",
                payload={"recipe_id": recipe.id, "items": items},
            )
            _PENDING[action_id] = {
                "type": action.type,
                "payload": action.payload,
            }
            proposed.append(action)
        reply = (
            f"Ho trovato {len(suggestions)} ricette compatibili"
            + (f" con: {', '.join(tokens)}." if tokens else ".")
            + " Puoi confermare l’azione proposta per aggiornare la spesa."
        )
        return AssistantAskResponse(
            reply=reply,
            suggestions=suggestions,
            proposed_actions=proposed,
            used_cloud_ai=False,
        )

    if tokens:
        reply = (
            "Non ho ricette che usano questi ingredienti nel ricettario locale. "
            "Aggiungi una ricetta oppure prova altri ingredienti."
        )
    else:
        reply = (
            "Prova a chiedere: “cosa posso cucinare con uova e latte” "
            "oppure “leggi la lista della spesa”."
        )
    return AssistantAskResponse(reply=reply, used_cloud_ai=False)


def confirm_action(
    db: Session,
    *,
    action_id: str,
    action_type: str,
    payload: dict[str, Any],
) -> str:
    pending = _PENDING.pop(action_id, None)
    if pending is None:
        # Allow confirm with explicit payload (UI replay) for the same type.
        if action_type != "add_shopping_items":
            raise ValueError("Azione non supportata")
    elif pending["type"] != action_type:
        raise ValueError("Tipo azione non corrispondente")

    data = pending["payload"] if pending is not None else payload
    if action_type == "add_shopping_items":
        shopping_list = shopping_service.ensure_default_list(db)
        recipe_id = data.get("recipe_id")
        if recipe_id is not None:
            added, skipped = shopping_service.add_from_recipe(db, shopping_list.id, int(recipe_id))
            return f"Spesa aggiornata: +{len(added)} (saltati {skipped})."
        items = data.get("items") or []
        count = 0
        for raw in items:
            shopping_service.add_item(
                db,
                shopping_list.id,
                ShoppingItemCreate(
                    display_name=str(raw.get("display_name") or "").strip(),
                    quantity=raw.get("quantity"),
                    unit=raw.get("unit"),
                ),
            )
            count += 1
        return f"Aggiunti {count} articoli alla spesa."
    raise ValueError("Azione non supportata")
