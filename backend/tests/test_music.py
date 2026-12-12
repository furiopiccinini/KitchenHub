from fastapi.testclient import TestClient


def test_music_stations_and_playback(client: TestClient) -> None:
    stations = client.get("/api/v1/music/stations")
    assert stations.status_code == 200
    assert len(stations.json()) >= 3
    first_id = stations.json()[0]["id"]

    providers = client.get("/api/v1/music/providers")
    assert providers.status_code == 200
    assert any(row["id"] == "stream" and row["available"] for row in providers.json())

    played = client.post("/api/v1/music/play", json={"station_id": first_id})
    assert played.status_code == 200
    assert played.json()["is_playing"] is True
    assert played.json()["station"]["id"] == first_id

    paused = client.post("/api/v1/music/pause")
    assert paused.status_code == 200
    assert paused.json()["is_playing"] is False

    nxt = client.post("/api/v1/music/next")
    assert nxt.status_code == 200
    assert nxt.json()["is_playing"] is True
    assert nxt.json()["station"]["id"] != first_id

    created = client.post(
        "/api/v1/music/stations",
        json={
            "name": "Custom Stream",
            "stream_url": "https://example.com/stream.mp3",
            "category": "Custom",
        },
    )
    assert created.status_code == 201
    assert created.json()["provider"] == "stream"

    status = client.get("/api/v1/music/status")
    assert status.status_code == 200
    assert "providers" in status.json()
