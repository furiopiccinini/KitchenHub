import pytest

from app.services.recipes.import_url import (
    ImportUrlError,
    extract_recipe_preview,
    parse_iso8601_duration_minutes,
    validate_public_http_url,
)

SAMPLE_HTML = """
<html>
<head><title>Torta di mele</title>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Torta di mele della nonna",
  "description": "Dolce semplice",
  "recipeYield": "8",
  "prepTime": "PT20M",
  "cookTime": "PT40M",
  "recipeCategory": "Dolci",
  "recipeCuisine": "Italiana",
  "recipeIngredient": ["3 mele", "200 g farina", "100 g zucchero"],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "Sbuccia le mele."},
    {"@type": "HowToStep", "text": "Mescola e inforna."}
  ],
  "author": {"@type": "Person", "name": "Nonna"}
}
</script>
</head><body></body></html>
"""


def test_parse_iso_duration() -> None:
    assert parse_iso8601_duration_minutes("PT1H30M") == 90
    assert parse_iso8601_duration_minutes("PT15M") == 15
    assert parse_iso8601_duration_minutes(None) is None


def test_extract_recipe_preview_from_jsonld() -> None:
    preview = extract_recipe_preview(SAMPLE_HTML, url="https://example.com/torta")
    assert preview.title == "Torta di mele della nonna"
    assert preview.servings == 8
    assert preview.prep_time_minutes == 20
    assert preview.cook_time_minutes == 40
    assert len(preview.ingredients) == 3
    assert len(preview.steps) == 2
    assert preview.source_name == "Nonna"


def test_extract_without_jsonld_fails() -> None:
    with pytest.raises(ImportUrlError):
        extract_recipe_preview("<html><body>niente</body></html>", url="https://example.com")


def test_ssrf_blocks_localhost() -> None:
    with pytest.raises(ImportUrlError):
        validate_public_http_url("http://127.0.0.1/secret")
    with pytest.raises(ImportUrlError):
        validate_public_http_url("http://localhost/secret")


def test_import_url_endpoint(client, monkeypatch) -> None:
    def fake_fetch(url: str):
        return extract_recipe_preview(SAMPLE_HTML, url=url)

    monkeypatch.setattr(
        "app.api.v1.recipes.fetch_and_extract_recipe",
        fake_fetch,
    )
    response = client.post(
        "/api/v1/recipes/import-url",
        json={"url": "https://example.com/torta"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Torta di mele della nonna"

    # Review then persist
    payload = response.json()
    payload.pop("warnings", None)
    saved = client.post("/api/v1/recipes", json=payload)
    assert saved.status_code == 201
    assert saved.json()["source_url"] == "https://example.com/torta"
