from fastapi.testclient import TestClient


def _recipe(client: TestClient) -> int:
    response = client.post(
        "/api/v1/recipes",
        json={
            "title": "Frittata",
            "category": "Secondi",
            "ingredients": [
                {"display_name": "uova", "quantity": 4, "unit": "pz", "sort_order": 0},
                {"display_name": "latte", "quantity": 50, "unit": "ml", "sort_order": 1},
            ],
            "steps": [{"instruction": "Mescola e cuoci.", "sort_order": 0}],
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_shopping_flow_and_from_recipe(client: TestClient) -> None:
    lists = client.get("/api/v1/shopping-lists")
    assert lists.status_code == 200
    assert len(lists.json()) >= 1
    list_id = lists.json()[0]["id"]

    created = client.post(
        f"/api/v1/shopping-lists/{list_id}/items",
        json={"display_name": "pane", "quantity": 1, "unit": "pz"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    items = client.get(f"/api/v1/shopping-lists/{list_id}/items")
    assert any(row["id"] == item_id for row in items.json())

    patched = client.patch(
        f"/api/v1/shopping-items/{item_id}",
        json={"is_checked": True},
    )
    assert patched.status_code == 200
    assert patched.json()["is_checked"] is True

    recipe_id = _recipe(client)
    from_recipe = client.post(f"/api/v1/shopping-lists/{list_id}/from-recipe/{recipe_id}")
    assert from_recipe.status_code == 200
    assert from_recipe.json()["added"] == 2

    # second add should skip duplicates still unchecked
    again = client.post(f"/api/v1/shopping-lists/{list_id}/from-recipe/{recipe_id}")
    assert again.json()["added"] == 0
    assert again.json()["skipped"] == 2

    deleted = client.delete(f"/api/v1/shopping-items/{item_id}")
    assert deleted.status_code == 204
