"""Ekstraksi fitur untuk model prediksi stok 7 hari ke depan.

File ini dipakai bersamaan dengan notebook 02 (training) dan service FastAPI (inferensi),
supaya fitur saat training dan inferensi selalu sama.

Karena data transaksi harian tiap barang cenderung kecil dan acak, sinyal
terbaiknya adalah rata-rata laju keluar barang beberapa hari terakhir. Semua laju
dinyatakan sebagai perkiraan stok 7 hari lalu di-log1p agar pas dengan model Poisson.
"""
import math
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

HORIZON_DAYS = 7           # target prediksi: total barang keluar 7 hari ke depan
WINDOW_DAYS = 28           # batas maksimal riwayat historis yang dilihat
FIRST_ORIGIN_INDEX = 14    # saat training, titik awal prediksi = hari ke-15 (indeks 14)

NUMERIC_FEATURES = [
    "log_demand_7",    # log(1 + 7 x rata-rata barang keluar per hari, 7 hari terakhir)
    "log_demand_14",   # sama, tapi pakai 14 hari terakhir
    "log_demand_28",   # sama, pakai 28 hari terakhir
    "zero_share_28",   # rasio hari kosong (tanpa transaksi) dalam 28 hari terakhir (0 sampai 1)
    "days_since_sale", # jarak hari sejak terakhir kali barang keluar dalam 28 hari terakhir, dibagi 28
]


def normalize_category(name: str) -> str:
    """Samakan format teks kategori (huruf kecil dan spasi berlebih dirapikan)."""
    return " ".join(str(name).lower().split())


def match_category(category: str, categories: Sequence[str]) -> Optional[str]:
    """Cari kecocokan nama kategori di daftar model, atau None kalau tidak ada."""
    key = normalize_category(category)
    for c in categories:
        if normalize_category(c) == key:
            return c
    return None


def history_features(history: Sequence[float]) -> Dict[str, float]:
    """Hitung fitur numerik dari deret riwayat harian (urut dari lama ke baru)."""
    h = np.asarray(history, dtype=float)
    if h.size == 0:
        raise ValueError("Riwayat kosong")
    w = h[-WINDOW_DAYS:]
    nonzero = np.flatnonzero(w > 0)
    days_since = float(len(w) - 1 - nonzero[-1]) if nonzero.size else float(WINDOW_DAYS)
    return {
        "log_demand_7": math.log1p(7.0 * float(h[-7:].mean())),
        "log_demand_14": math.log1p(7.0 * float(h[-14:].mean())),
        "log_demand_28": math.log1p(7.0 * float(w.mean())),
        "zero_share_28": float((w == 0).mean()),
        "days_since_sale": min(days_since, float(WINDOW_DAYS)) / WINDOW_DAYS,
    }


def feature_names(numeric: Sequence[str], categories: Sequence[str]) -> List[str]:
    return list(numeric) + [f"cat_{c}" for c in categories]


def feature_row(history: Sequence[float], category: str, names: Sequence[str],
                categories: Sequence[str]) -> List[float]:
    """Susun satu baris fitur sesuai urutan `names` untuk kebutuhan inferensi API."""
    base = history_features(history)
    matched = match_category(category, categories)
    row = []
    for n in names:
        if n.startswith("cat_"):
            row.append(1.0 if matched is not None and n == f"cat_{matched}" else 0.0)
        else:
            row.append(base[n])
    return row


def build_training_rows(daily: np.ndarray, horizon: int = HORIZON_DAYS,
                        first_origin: int = FIRST_ORIGIN_INDEX
                        ) -> Tuple[List[Dict[str, float]], np.ndarray, np.ndarray, np.ndarray]:
    """Bangun dataset training dari matriks harian [jumlah_barang, jumlah_hari].

    Tiap baris = satu barang di titik waktu t. Fitur cuma mengambil hari <= t,
    target = total barang keluar hari t+1 sampai t+horizon (bebas data leakage).
    Mengembalikan (daftar fitur, target, indeks hari asal, indeks barang).
    """
    daily = np.asarray(daily, dtype=float)
    n_item, n_day = daily.shape
    rows: List[Dict[str, float]] = []
    target, origin, item = [], [], []
    for t in range(first_origin, n_day - horizon):
        for i in range(n_item):
            rows.append(history_features(daily[i, : t + 1]))
            target.append(float(daily[i, t + 1: t + 1 + horizon].sum()))
            origin.append(t)
            item.append(i)
    return rows, np.asarray(target), np.asarray(origin), np.asarray(item)


def design_matrix(rows: Sequence[Dict[str, float]], item_index: Sequence[int],
                  item_categories: Sequence[str], categories: Sequence[str],
                  names: Sequence[str]) -> np.ndarray:
    """Konversi daftar fitur ke matriks numpy sesuai urutan `names` (numerik lalu one-hot kategori)."""
    out = np.zeros((len(rows), len(names)), dtype=float)
    cat_of = {n: j for j, n in enumerate(names) if n.startswith("cat_")}
    for r, (base, i) in enumerate(zip(rows, item_index)):
        for j, n in enumerate(names):
            if n not in cat_of:
                out[r, j] = base[n]
        matched = match_category(item_categories[i], categories)
        if matched is not None and f"cat_{matched}" in cat_of:
            out[r, cat_of[f"cat_{matched}"]] = 1.0
    return out