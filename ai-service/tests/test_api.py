from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.linear_model import Ridge

from app.main import app
from app.model_service import FALLBACK_VERSION, plan_restock
from app.schemas import RestockItem

ROOT = Path(__file__).resolve().parent.parent
REAL_MODEL = ROOT / "models" / "restock_model.joblib"
REAL_DAILY = ROOT / "data" / "processed" / "daily_outflow.csv"
REAL_ITEMS = ROOT / "data" / "processed" / "items_clean.csv"

HISTORY = [1, 2, 1, 0, 3, 2, 1, 2] * 4  # 32 hari


def make_item(**kw):
    base = dict(item_id=1, name="Oli MPX2", category="Oli Mesin", current_stock=3,
                min_stock=5, lead_time_days=3, daily_outflow_history=HISTORY)
    base.update(kw)
    return base


def body(items=None, as_of="2026-06-15"):
    return {"as_of_date": as_of, "items": items if items is not None else [make_item()]}


@pytest.fixture
def no_model(monkeypatch, tmp_path):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "tidak_ada.joblib"))
    with TestClient(app) as c:
        yield c


@pytest.fixture
def toy_model(monkeypatch, tmp_path):
    features = ["log_demand_28", "cat_Oli Mesin", "cat_Ban"]
    rng = np.random.default_rng(0)
    X = rng.random((50, len(features))) * 3
    model = Ridge().fit(X, X[:, 0] * 2.0)
    path = tmp_path / "toy.joblib"
    joblib.dump({"model": model, "model_name": "Toy", "features": features,
                 "categories": ["Oli Mesin", "Ban"],
                 "train_period": ["2026-01-01", "2026-04-30"]}, path)
    monkeypatch.setenv("MODEL_PATH", str(path))
    with TestClient(app) as c:
        yield c


# ---------- health ----------
def test_health_tanpa_model(no_model):
    r = no_model.get("/health").json()
    assert r["status"] == "ok" and r["model_loaded"] is False
    assert r["model_version"] == FALLBACK_VERSION


def test_health_dengan_model(toy_model):
    r = toy_model.get("/health").json()
    assert r["model_loaded"] is True and "Toy" in r["model_version"]


def test_file_model_tidak_lengkap_memakai_fallback(monkeypatch, tmp_path):
    path = tmp_path / "rusak.joblib"
    joblib.dump({"model": "bukan model"}, path)               # key 'features' tidak ada
    monkeypatch.setenv("MODEL_PATH", str(path))
    with TestClient(app) as c:
        assert c.get("/health").json()["model_loaded"] is False


# ---------- validasi input ----------
@pytest.mark.parametrize("payload", [
    {"as_of_date": "2026-06-15", "items": []},
    {"items": [make_item()]},                                              # as_of_date kosong
    body(as_of="15-06-2026"),                                             # format tanggal salah
    body([make_item(daily_outflow_history=HISTORY[:27])]),                # riwayat kurang dari 28 hari
    body([make_item(daily_outflow_history=[-1] + HISTORY[1:])]),          # ada nilai minus
    body([make_item(current_stock=-2)]),
])
def test_input_tidak_valid_422(no_model, payload):
    r = no_model.post("/api/v1/ai/restock-recommendation", json=payload)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "INVALID_INPUT"


# ---------- fallback ----------
def test_fallback_saat_model_tidak_ada(no_model):
    r = no_model.post("/api/v1/ai/restock-recommendation", json=body())
    assert r.status_code == 200
    j = r.json()
    assert j["fallback_used"] is True and j["model_version"] == FALLBACK_VERSION
    rec = j["recommendations"][0]
    assert rec["predicted_demand_7d"] == sum(HISTORY[-28:]) / 4   # rata-rata 4 minggu
    assert rec["recommended_qty"] >= 0


def test_fallback_saat_prediksi_model_error(toy_model):
    class Rusak:
        def predict(self, X):
            raise RuntimeError("model rusak")
    toy_model.app.state.service.bundle["model"] = Rusak()
    r = toy_model.post("/api/v1/ai/restock-recommendation", json=body())
    assert r.status_code == 200
    assert r.json()["fallback_used"] is True


def test_fallback_saat_prediksi_tidak_valid(toy_model):
    class Nan:
        def predict(self, X):
            return np.full(len(X), np.nan)
    toy_model.app.state.service.bundle["model"] = Nan()
    assert toy_model.post("/api/v1/ai/restock-recommendation", json=body()).json()["fallback_used"] is True


def test_model_dipakai_bila_tersedia(toy_model):
    j = toy_model.post("/api/v1/ai/restock-recommendation", json=body()).json()
    assert j["fallback_used"] is False and "Toy" in j["model_version"]


def test_kategori_tidak_dikenal_tetap_diproses(toy_model):
    r = toy_model.post("/api/v1/ai/restock-recommendation", json=body([make_item(category="Kategori Baru")]))
    assert r.status_code == 200 and r.json()["fallback_used"] is False


def test_banyak_item_urutan_terjaga(toy_model):
    items = [make_item(item_id=i, name=f"Item {i}", category="Ban") for i in (7, 3, 9)]
    ids = [x["item_id"] for x in toy_model.post(
        "/api/v1/ai/restock-recommendation", json=body(items)).json()["recommendations"]]
    assert ids == [7, 3, 9]


# ---------- aturan rekomendasi ----------
def item_obj(**kw):
    return RestockItem(**make_item(**kw))


def test_plan_stok_di_bawah_minimum_prioritas_tinggi():
    qty, pr = plan_restock(11.0, item_obj(current_stock=3, min_stock=5))
    assert qty == 13 and pr == "tinggi"


def test_plan_stok_aman_tidak_perlu_restock():
    qty, pr = plan_restock(5.0, item_obj(current_stock=40, min_stock=5))
    assert qty == 0 and pr == "rendah"


def test_plan_perlu_restock_tapi_belum_mendesak():
    qty, pr = plan_restock(14.0, item_obj(current_stock=12, min_stock=4, lead_time_days=3))
    assert qty == 6 and pr == "sedang"


def test_plan_stok_tidak_cukup_menunggu_lead_time():
    # kebutuhan selama 3 hari lead time = 70/7*3 = 30 > stok 20, biarpun masih di atas stok minimum
    _, pr = plan_restock(70.0, item_obj(current_stock=20, min_stock=5, lead_time_days=3))
    assert pr == "tinggi"


def test_plan_stok_sama_dengan_minimum_prioritas_tinggi():
    # aturan dari owner: reorder pas stok tinggal setengah (stok <= min_stock)
    _, pr = plan_restock(2.0, item_obj(current_stock=5, min_stock=5))
    assert pr == "tinggi"


# ---------- model asli (skip kalau belum di-train) ----------
@pytest.mark.skipif(not (REAL_MODEL.exists() and REAL_DAILY.exists() and REAL_ITEMS.exists()),
                    reason="model asli atau data processed belum ada (jalankan notebook 01 dan 02)")
def test_model_asli_hasil_api_sama_dengan_perhitungan_independen(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(REAL_MODEL))
    bundle = joblib.load(REAL_MODEL)
    daily = pd.read_csv(REAL_DAILY, parse_dates=["date"])
    items = pd.read_csv(REAL_ITEMS)
    origin = daily["date"].max()

    payload_items, expected_rows = [], []
    for n, (_, it) in enumerate(items.head(8).iterrows(), start=1):
        s = daily[daily.item_id == it["item_id"]].sort_values("date").set_index("date")["qty_out"]
        w = s[:origin].iloc[-28:]
        payload_items.append(make_item(item_id=n, name=it["name"], category=it["category"], current_stock=10,
                                       min_stock=int(it["min_stock"]), lead_time_days=1,
                                       daily_outflow_history=w.tolist()))
        # hitung manual pakai pandas tanpa lewat app/features.py
        vals = w.to_numpy()
        nz = np.flatnonzero(vals > 0)
        row = {"log_demand_7": np.log1p(7 * w.iloc[-7:].mean()), "log_demand_14": np.log1p(7 * w.iloc[-14:].mean()),
               "log_demand_28": np.log1p(7 * w.mean()), "zero_share_28": float((vals == 0).mean()),
               "days_since_sale": (len(vals) - 1 - nz[-1]) / 28 if nz.size else 1.0}
        for f in bundle["features"]:
            if f.startswith("cat_"):
                row[f] = float(f == f"cat_{it['category']}")
        expected_rows.append([row[f] for f in bundle["features"]])

    expected = np.clip(bundle["model"].predict(np.array(expected_rows, dtype=float)), 0, None)
    with TestClient(app) as c:
        r = c.post("/api/v1/ai/restock-recommendation", json=body(payload_items, str(origin.date()))).json()
    assert r["fallback_used"] is False
    got = [x["predicted_demand_7d"] for x in r["recommendations"]]
    assert got == pytest.approx(expected.round(2).tolist(), abs=0.011)