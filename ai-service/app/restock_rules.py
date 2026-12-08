"""Aturan restock (bukan machine learning). Murni Python, dipakai layanan dan notebook."""
import math
from typing import Sequence, Tuple

import numpy as np


def fallback_demand(history: Sequence[float]) -> float:
    """Rata-rata mingguan dari 28 hari terakhir. Dipakai bila model gagal (sama dengan fallback Express)."""
    return float(np.asarray(history[-28:], dtype=float).sum() / 4)


def plan_restock(pred_7d: float, item) -> Tuple[int, str]:
    """Aturan sementara, perlu disepakati dengan owner Bakas Motor.

    `item` cukup punya atribut current_stock, min_stock, lead_time_days.

    Jumlah restock  = prediksi kebutuhan 7 hari + stok minimum - stok saat ini (tidak kurang dari 0).
    Prioritas tinggi = stok sudah di bawah atau sama dengan batas minimum (aturan pesan-ulang owner),
                       atau stok tidak cukup untuk menunggu barang datang (lead time).
    Prioritas sedang = perlu restock tapi belum mendesak. Rendah = belum perlu.
    """
    daily_rate = pred_7d / 7
    qty = max(0, math.ceil(round(pred_7d + item.min_stock - item.current_stock, 6)))
    need_during_lead = daily_rate * item.lead_time_days
    if item.current_stock <= item.min_stock or item.current_stock < need_during_lead:
        priority = "tinggi"
    elif qty > 0:
        priority = "sedang"
    else:
        priority = "rendah"
    return qty, priority
