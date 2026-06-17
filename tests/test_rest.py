from tests.conftest import make_payload


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_then_get_roundtrips(client):
    created = client.post("/evaluations", json=make_payload()).json()
    assert created["id"]
    assert created["ratings"] == []

    fetched = client.get(f"/evaluations/{created['id']}").json()
    assert fetched["prompt"] == "Explain a deadlock"


def test_create_rejects_empty_prompt(client):
    res = client.post("/evaluations", json=make_payload(prompt=""))
    assert res.status_code == 422  # Pydantic validation kicks in before the handler


def test_get_missing_returns_404(client):
    res = client.get("/evaluations/9999")
    assert res.status_code == 404
    assert "not found" in res.json()["error"]


def test_rating_flows_into_stats(client):
    eid = client.post("/evaluations", json=make_payload()).json()["id"]
    client.post(f"/evaluations/{eid}/ratings", json={"verdict": "a", "note": "clearer"})

    stats = client.get("/stats").json()
    assert stats["counts"]["a"] == 1
    assert stats["a_win_rate"] == 1.0


def test_bad_verdict_is_rejected(client):
    eid = client.post("/evaluations", json=make_payload()).json()["id"]
    res = client.post(f"/evaluations/{eid}/ratings", json={"verdict": "best", "note": None})
    assert res.status_code == 422
