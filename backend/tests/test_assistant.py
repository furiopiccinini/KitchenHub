from fastapi.testclient import TestClient


def test_assistant_status_and_recipe_suggestions(client: TestClient) -> None:
    status = client.get("/api/v1/assistant/status")
    assert status.status_code == 200
    body = status.json()
    assert body["local_tools"] is True
    assert body["cloud_ai"] is False
    assert body["alexa"] is False

    created = client.post(
        "/api/v1/recipes",
        json={
            "title": "Omelette",
            "ingredients": [
                {"display_name": "uova", "quantity": 3, "sort_order": 0},
                {"display_name": "latte", "quantity": 20, "unit": "ml", "sort_order": 1},
            ],
            "steps": [{"instruction": "Sbatti e cuoci.", "sort_order": 0}],
        },
    )
    assert created.status_code == 201

    asked = client.post(
        "/api/v1/assistant/ask",
        json={"message": "cosa posso cucinare con uova e latte"},
    )
    assert asked.status_code == 200
    payload = asked.json()
    assert payload["suggestions"]
    assert payload["suggestions"][0]["title"] == "Omelette"
    assert payload["proposed_actions"]
    action = payload["proposed_actions"][0]

    confirmed = client.post(
        "/api/v1/assistant/confirm",
        json={
            "action_id": action["id"],
            "action_type": action["type"],
            "payload": action["payload"],
        },
    )
    assert confirmed.status_code == 200
    assert confirmed.json()["ok"] is True

    lists = client.get("/api/v1/shopping-lists").json()
    items = client.get(f"/api/v1/shopping-lists/{lists[0]['id']}/items").json()
    names = {item["display_name"] for item in items}
    assert "uova" in names
    assert "latte" in names


def test_assistant_shopping_summary(client: TestClient) -> None:
    lists = client.get("/api/v1/shopping-lists").json()
    list_id = lists[0]["id"]
    client.post(
        f"/api/v1/shopping-lists/{list_id}/items",
        json={"display_name": "pane"},
    )
    asked = client.post("/api/v1/assistant/ask", json={"message": "leggi la lista della spesa"})
    assert asked.status_code == 200
    assert "pane" in asked.json()["reply"]
