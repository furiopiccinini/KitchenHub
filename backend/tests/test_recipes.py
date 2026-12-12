from fastapi.testclient import TestClient


def _sample_payload(**overrides):
    payload = {
        "title": "Pasta al pomodoro",
        "description": "Classica e veloce",
        "servings": 4,
        "prep_time_minutes": 10,
        "cook_time_minutes": 15,
        "difficulty": "facile",
        "category": "Primi",
        "cuisine": "Italiana",
        "is_favorite": False,
        "ingredients": [
            {"display_name": "pasta", "quantity": 320, "unit": "g", "sort_order": 0},
            {"display_name": "pomodori", "quantity": 400, "unit": "g", "sort_order": 1},
        ],
        "steps": [
            {"instruction": "Porta l'acqua a bollore.", "sort_order": 0},
            {"instruction": "Cuoci la pasta e condisci.", "sort_order": 1, "timer_seconds": 600},
        ],
    }
    payload.update(overrides)
    return payload


def test_recipe_crud_flow(client: TestClient) -> None:
    created = client.post("/api/v1/recipes", json=_sample_payload())
    assert created.status_code == 201
    body = created.json()
    recipe_id = body["id"]
    assert body["title"] == "Pasta al pomodoro"
    assert len(body["ingredients"]) == 2
    assert len(body["steps"]) == 2

    listed = client.get("/api/v1/recipes")
    assert listed.status_code == 200
    assert any(item["id"] == recipe_id for item in listed.json())

    searched = client.get("/api/v1/recipes", params={"q": "pomodoro"})
    assert searched.status_code == 200
    assert len(searched.json()) == 1

    detail = client.get(f"/api/v1/recipes/{recipe_id}")
    assert detail.status_code == 200
    assert detail.json()["steps"][1]["timer_seconds"] == 600

    updated = client.put(
        f"/api/v1/recipes/{recipe_id}",
        json=_sample_payload(title="Pasta al pomodoro fresco", is_favorite=True),
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Pasta al pomodoro fresco"
    assert updated.json()["is_favorite"] is True

    favorites = client.get("/api/v1/recipes", params={"favorites": True})
    assert len(favorites.json()) == 1

    duplicated = client.post(f"/api/v1/recipes/{recipe_id}/duplicate")
    assert duplicated.status_code == 201
    assert "(copia)" in duplicated.json()["title"]

    deleted = client.delete(f"/api/v1/recipes/{recipe_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/recipes/{recipe_id}").status_code == 404


def test_favorite_patch_and_ingredient_search(client: TestClient) -> None:
    created = client.post("/api/v1/recipes", json=_sample_payload()).json()
    recipe_id = created["id"]

    patched = client.patch(
        f"/api/v1/recipes/{recipe_id}/favorite",
        json={"is_favorite": True},
    )
    assert patched.status_code == 200
    assert patched.json()["is_favorite"] is True

    search = client.get("/api/v1/ingredients/search", params={"q": "pom"})
    assert search.status_code == 200
    assert any("pomodor" in item["normalized_name"] for item in search.json())
