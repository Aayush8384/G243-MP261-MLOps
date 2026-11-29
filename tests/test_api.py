from fastapi.testclient import TestClient
import app.main as api

client = TestClient(api.app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_rejects_more_than_350_cows():
    payload = {
        "cows": 351, "buffaloes": 10, "fodder_price_rs": 5.0,
        "temp_c": 32.0, "vet_visits": 2, "feed_kg": 100.0,
        "breed_mix": "desi", "village_cluster": "Cluster A"
    }
    assert client.post("/predict", json=payload).status_code == 422


def test_predict_rejects_feed_below_50():
    payload = {
        "cows": 100, "buffaloes": 10, "fodder_price_rs": 5.0,
        "temp_c": 32.0, "vet_visits": 2, "feed_kg": 49.9,
        "breed_mix": "desi", "village_cluster": "Cluster A"
    }
    assert client.post("/predict", json=payload).status_code == 422


def test_predict_rejects_unrequested_fields():
    payload = {
        "cows": 100, "buffaloes": 10, "fodder_price_rs": 5.0,
        "temp_c": 32.0, "vet_visits": 2, "feed_kg": 100.0,
        "breed_mix": "desi", "village_cluster": "Cluster A",
        "litres_paid_in_passbook": 500.0,
    }
    assert client.post("/predict", json=payload).status_code == 422


def test_predict_uses_model(monkeypatch):
    class FakeModel:
        def predict(self, frame):
            assert list(frame.columns) == [
                "cows", "buffaloes", "fodder_price_rs", "temp_c",
                "vet_visits", "feed_kg", "breed_mix", "village_cluster"
            ]
            return [123.4]
    monkeypatch.setattr(api, "load_model", lambda: FakeModel())
    payload = {
        "cows": 100, "buffaloes": 10, "fodder_price_rs": 5.0,
        "temp_c": 32.0, "vet_visits": 2, "feed_kg": 100.0,
        "breed_mix": "desi", "village_cluster": "Cluster A"
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    assert response.json()["prediction"] == 123.4
