import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import RestockItem

HISTORY = [1, 2, 1, 0, 3, 2, 1, 2] * 4
BODY = {"as_of_date": "2026-06-15", "items": [{
    "item_id": 1, "name": "Oli MPX2", "category": "Oli Mesin", "current_stock": 3,
    "min_stock": 5, "lead_time_days": 1, "daily_outflow_history": HISTORY}]}


class FakeGemini:
    configured = True

    def generate(self, system, prompt, json_output=False, max_tokens=1024):
        return json.dumps({"in_scope": True, "reply": "Halo"})


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "tidak_ada.joblib"))
    with TestClient(app) as c:
        c.app.state.gemini = FakeGemini()
        yield c


def test_tanpa_kunci_di_env_endpoint_terbuka(client):
    assert client.post("/api/v1/ai/restock-recommendation", json=BODY).status_code == 200


@pytest.mark.parametrize("path,payload", [
    ("/api/v1/ai/restock-recommendation", BODY),
    ("/api/v1/ai/chat", {"message": "Apa arti stok minimum?"}),
])
def test_kunci_internal_wajib_bila_diatur(client, monkeypatch, path, payload):
    monkeypatch.setenv("INTERNAL_API_KEY", "rahasia-123")
    for headers in ({}, {"X-Internal-Key": "salah"}):
        r = client.post(path, json=payload, headers=headers)
        assert r.status_code == 401 and r.json()["error"]["code"] == "UNAUTHORIZED"
    ok = client.post(path, json=payload, headers={"X-Internal-Key": "rahasia-123"})
    assert ok.status_code == 200


def test_health_tidak_dijaga_kunci(client, monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "rahasia-123")
    assert client.get("/health").status_code == 200


def test_lead_time_bawaan_1_hari():
    item = RestockItem(item_id=1, name="x", category="Oli Mesin", current_stock=1, min_stock=1,
                       daily_outflow_history=HISTORY)
    assert item.lead_time_days == 1
