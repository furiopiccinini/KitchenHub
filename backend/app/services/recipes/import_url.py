from __future__ import annotations

import ipaddress
import json
import re
import socket
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlparse

import httpx

from app.schemas.recipe import (
    RecipeImportPreview,
    RecipeIngredientIn,
    RecipeStepIn,
)

MAX_BYTES = 1_500_000
FETCH_TIMEOUT = 10.0

_ISO_DURATION = re.compile(
    r"^P(?:(?P<weeks>\d+)W)?(?:(?P<days>\d+)D)?"
    r"(?:T(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?)?$",
    re.IGNORECASE,
)


class ImportUrlError(Exception):
    def __init__(self, message: str, *, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


class _JsonLdCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._in_ld = False
        self._chunks: list[str] = []
        self.blocks: list[str] = []
        self.title: str | None = None
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = {k.lower(): (v or "") for k, v in attrs}
        if tag.lower() == "script" and "ld+json" in attr.get("type", "").lower():
            self._in_ld = True
            self._chunks = []
        if tag.lower() == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._in_ld:
            self.blocks.append("".join(self._chunks).strip())
            self._in_ld = False
            self._chunks = []
        if tag.lower() == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_ld:
            self._chunks.append(data)
        if self._in_title and self.title is None:
            text = data.strip()
            if text:
                self.title = text


def _is_blocked_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_public_http_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ImportUrlError("Solo URL http/https sono consentiti")
    if not parsed.hostname:
        raise ImportUrlError("URL non valido")
    host = parsed.hostname.lower()
    if host in {"localhost"} or host.endswith(".local"):
        raise ImportUrlError("Host locali non consentiti")

    try:
        infos = socket.getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise ImportUrlError("Impossibile risolvere l'host") from exc

    for info in infos:
        ip_str = info[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            continue
        if _is_blocked_ip(ip):
            raise ImportUrlError("Destinazione di rete non consentita (SSRF)")

    return url


def parse_iso8601_duration_minutes(value: Any) -> int | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return max(0, int(value))
    if not isinstance(value, str):
        return None
    match = _ISO_DURATION.match(value.strip())
    if not match:
        return None
    parts = {k: int(v) if v else 0 for k, v in match.groupdict().items()}
    total = (
        parts["weeks"] * 7 * 24 * 60
        + parts["days"] * 24 * 60
        + parts["hours"] * 60
        + parts["minutes"]
        + (1 if parts["seconds"] else 0)
    )
    return total


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _find_recipe_nodes(data: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []

    def walk(node: Any) -> None:
        if isinstance(node, list):
            for item in node:
                walk(item)
            return
        if not isinstance(node, dict):
            return
        types = node.get("@type")
        type_names = [types] if isinstance(types, str) else list(types or [])
        if any(str(t).lower() == "recipe" for t in type_names):
            found.append(node)
        if "@graph" in node:
            walk(node["@graph"])
        for value in node.values():
            if isinstance(value, (dict, list)):
                walk(value)

    walk(data)
    return found


def _parse_ingredient_line(raw: str, sort_order: int) -> RecipeIngredientIn:
    text = re.sub(r"\s+", " ", raw.strip())
    quantity: float | None = None
    unit: str | None = None
    display = text
    match = re.match(
        r"^(?P<qty>\d+[.,]?\d*)\s*(?P<unit>[a-zA-Zàèéìòù%]{0,12})?\s+(?P<name>.+)$",
        text,
    )
    if match:
        qty_raw = match.group("qty").replace(",", ".")
        try:
            quantity = float(qty_raw)
        except ValueError:
            quantity = None
        unit = match.group("unit") or None
        display = match.group("name").strip()
    return RecipeIngredientIn(
        display_name=display or text,
        quantity=quantity,
        unit=unit,
        sort_order=sort_order,
    )


def _parse_instructions(raw: Any) -> list[RecipeStepIn]:
    steps: list[RecipeStepIn] = []
    for index, item in enumerate(_as_list(raw)):
        if isinstance(item, str):
            text = item.strip()
            if text:
                steps.append(RecipeStepIn(instruction=text, sort_order=index))
            continue
        if isinstance(item, dict):
            text = str(item.get("text") or item.get("name") or "").strip()
            if text:
                steps.append(RecipeStepIn(instruction=text, sort_order=index))
            elif item.get("itemListElement"):
                steps.extend(_parse_instructions(item["itemListElement"]))
    # re-number after flattening
    for index, step in enumerate(steps):
        step.sort_order = index
    return steps


def _recipe_from_jsonld(
    node: dict[str, Any],
    *,
    url: str,
    page_title: str | None,
) -> RecipeImportPreview:
    warnings: list[str] = []
    title = str(node.get("name") or page_title or "Ricetta importata").strip()
    description = node.get("description")
    if isinstance(description, list):
        description = " ".join(str(x) for x in description)
    if description is not None:
        description = str(description).strip() or None

    yield_raw = node.get("recipeYield")
    if isinstance(yield_raw, list) and yield_raw:
        yield_raw = yield_raw[0]
    servings: int | None = None
    if isinstance(yield_raw, (int, float)):
        servings = int(yield_raw)
    elif isinstance(yield_raw, str):
        match = re.search(r"\d+", yield_raw)
        if match:
            servings = int(match.group())

    ingredients = [
        _parse_ingredient_line(str(line), index)
        for index, line in enumerate(_as_list(node.get("recipeIngredient")))
        if str(line).strip()
    ]
    steps = _parse_instructions(node.get("recipeInstructions"))
    if not ingredients:
        warnings.append("Nessun ingrediente trovato nei dati strutturati")
    if not steps:
        warnings.append("Nessun passaggio trovato nei dati strutturati")

    image = node.get("image")
    image_path: str | None = None
    if isinstance(image, str):
        image_path = image
    elif isinstance(image, list) and image:
        first = image[0]
        image_path = first if isinstance(first, str) else str(first.get("url") or "") or None
    elif isinstance(image, dict):
        image_path = str(image.get("url") or "") or None

    category = node.get("recipeCategory")
    if isinstance(category, list):
        category = category[0] if category else None
    cuisine = node.get("recipeCuisine")
    if isinstance(cuisine, list):
        cuisine = cuisine[0] if cuisine else None

    author = node.get("author")
    source_name: str | None = None
    if isinstance(author, str):
        source_name = author
    elif isinstance(author, dict):
        source_name = str(author.get("name") or "") or None
    elif isinstance(author, list) and author:
        first = author[0]
        source_name = first if isinstance(first, str) else str(first.get("name") or "") or None
    if not source_name:
        source_name = urlparse(url).hostname

    return RecipeImportPreview(
        source_url=url,
        source_name=source_name,
        title=title,
        description=description,
        servings=servings,
        prep_time_minutes=parse_iso8601_duration_minutes(node.get("prepTime")),
        cook_time_minutes=parse_iso8601_duration_minutes(node.get("cookTime")),
        category=str(category) if category else None,
        cuisine=str(cuisine) if cuisine else None,
        image_path=image_path,
        ingredients=ingredients,
        steps=steps,
        warnings=warnings,
    )


def extract_recipe_preview(html: str, *, url: str) -> RecipeImportPreview:
    parser = _JsonLdCollector()
    parser.feed(html)
    nodes: list[dict[str, Any]] = []
    for block in parser.blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        nodes.extend(_find_recipe_nodes(data))

    if not nodes:
        raise ImportUrlError(
            "Nessun dato Recipe Schema.org/JSON-LD trovato. Usa l'inserimento manuale.",
            status_code=422,
        )
    return _recipe_from_jsonld(nodes[0], url=url, page_title=parser.title)


def fetch_and_extract_recipe(url: str) -> RecipeImportPreview:
    safe_url = validate_public_http_url(url)
    headers = {
        "User-Agent": "KitchenHub/0.1 (+local personal recipe archive)",
        "Accept": "text/html,application/xhtml+xml",
    }
    try:
        with httpx.Client(follow_redirects=True, timeout=FETCH_TIMEOUT) as client:
            response = client.get(safe_url, headers=headers)
    except httpx.HTTPError as exc:
        raise ImportUrlError("Download della pagina non riuscito", status_code=502) from exc

    # Re-validate final URL after redirects
    validate_public_http_url(str(response.url))

    if response.status_code >= 400:
        raise ImportUrlError(
            f"La pagina ha risposto {response.status_code}",
            status_code=502,
        )
    content_type = response.headers.get("content-type", "")
    if "html" not in content_type.lower() and "text/" not in content_type.lower():
        raise ImportUrlError("La risposta non è HTML")

    content = response.content[:MAX_BYTES]
    html = content.decode(response.encoding or "utf-8", errors="replace")
    return extract_recipe_preview(html, url=str(response.url))
