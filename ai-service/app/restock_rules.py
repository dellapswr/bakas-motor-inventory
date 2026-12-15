"""Aturan bisnis restock (non-ML). Pure Python, dipakai bersamaan oleh service dan notebook."""
import math
from typing import Sequence, Tuple

import numpy as np


def fallback_demand(history: Sequence[float]) -> float:
    """Rata-rata mingguan dari 28 hari terakhir. Dipakai kalau model gagal (logikanya sama dengan fallback di Express)."""
    return float(np.asarray(history[-28:], dtype=float).sum() / 4)


def plan_restock(pred_7d: float, item) -> Tuple[int, str]:
    """Aturan sementara, nanti perlu divalidasi lagi sama owner Bakas Motor.

    `item` minimal punya atribut current_stock, min_stock, dan lead_time_days.

    Jumlah restock   = prediksi kebutuhan 7 hari + stok minimum - stok sekarang (minimal 0).
    Prioritas tinggi = stok udah mentok atau di bawah batas minimum (aturan reorder owner),
                       atau stok nggak bakal cukup nunggu barang datang (lead time).
    Prioritas sedang = perlu restock tapi belum mepet. Rendah = stok masih aman.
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