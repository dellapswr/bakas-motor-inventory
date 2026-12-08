"""Pemuatan model dan logika rekomendasi restock.

Fitur dihitung oleh app/features.py, file yang sama dengan yang dipakai notebook 02,
sehingga tidak ada selisih antara fitur saat pelatihan dan saat melayani request.
"""
import logging
from datetime import date
from pathlib import Path
from typing import List

import joblib
import numpy as np

from .features import feature_row, match_category
from .restock_rules import fallback_demand, plan_restock  # noqa: F401  (plan_restock diekspor ulang untuk tes)
from .schemas import RestockItem, RestockRecommendation

log = logging.getLogger("ai-service")

FALLBACK_VERSION = "fallback-aturan-v1"


class ModelService:
    def __init__(self):
        self.bundle = None
        self.error = None

    @property
    def loaded(self) -> bool:
        return self.bundle is not None

    @property
    def version(self) -> str:
        if not self.loaded:
            return FALLBACK_VERSION
        b = self.bundle
        sampai = (b.get("train_period") or ["?", "?"])[1]
        return f"{b.get('model_name', 'model')} (data latih sampai {sampai})"

    def load(self, path: Path) -> None:
        try:
            bundle = joblib.load(path)
            if "model" not in bundle or "features" not in bundle:
                raise ValueError("Isi file model tidak lengkap (butuh 'model' dan 'features')")
            self.bundle, self.error = bundle, None
            log.info("Model dimuat: %s", self.version)
        except Exception as e:  # file tidak ada, versi library beda, dsb.
            self.bundle, self.error = None, f"{type(e).__name__}: {e}"
            log.warning("Model tidak dimuat, memakai fallback aturan. Penyebab: %s", self.error)

    def _predict_with_model(self, items: List[RestockItem]) -> np.ndarray:
        names = self.bundle["features"]
        categories = self.bundle.get("categories", [])
        rows = []
        for item in items:
            if categories and match_category(item.category, categories) is None:
                log.warning("Kategori '%s' tidak dikenal model (item_id=%s)", item.category, item.item_id)
            rows.append(feature_row(item.daily_outflow_history, item.category, names, categories))
        pred = np.asarray(self.bundle["model"].predict(np.asarray(rows, dtype=float)), dtype=float)
        if not np.isfinite(pred).all():
            raise ValueError("Prediksi model berisi nilai tidak valid")
        return np.clip(pred, 0, None)

    def recommend(self, items: List[RestockItem], as_of: date):
        demands, fallback_used, version = None, True, FALLBACK_VERSION
        if self.loaded:
            try:
                demands = self._predict_with_model(items)
                fallback_used, version = False, self.version
            except Exception:
                log.exception("Prediksi model gagal, memakai fallback aturan")
        if demands is None:
            demands = np.array([fallback_demand(i.daily_outflow_history) for i in items])

        recs = []
        for item, d in zip(items, demands):
            d = max(0.0, float(d))
            qty, priority = plan_restock(d, item)
            recs.append(RestockRecommendation(
                item_id=item.item_id, name=item.name,
                predicted_demand_7d=round(d, 2), recommended_qty=qty,
                priority=priority, explanation=None,
            ))
        return recs, fallback_used, version
