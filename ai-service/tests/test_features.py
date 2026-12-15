"""Unit test untuk modul ekstraksi fitur (app/features.py). Tanpa FastAPI."""
import numpy as np
import pandas as pd
import pytest

from app.features import (
    FIRST_ORIGIN_INDEX, HORIZON_DAYS, NUMERIC_FEATURES, build_training_rows, design_matrix,
    feature_names, feature_row, history_features, match_category, normalize_category,
)

CATS = ["Aki", "Ban", "Kampas Rem", "Oli Mesin"]


def test_nilai_fitur_dihitung_benar_dengan_tangan():
    hist = [0] * 21 + [2, 0, 0, 1, 0, 3, 0]            # 28 hari; total 7 hari terakhir = 6, total 28 hari = 6
    f = history_features(hist)
    assert f["log_demand_7"] == pytest.approx(np.log1p(7 * 6 / 7))
    assert f["log_demand_14"] == pytest.approx(np.log1p(7 * 6 / 14))
    assert f["log_demand_28"] == pytest.approx(np.log1p(7 * 6 / 28))
    assert f["zero_share_28"] == pytest.approx(25 / 28)         # 3 hari ada transaksi, 25 hari kosong
    assert f["days_since_sale"] == pytest.approx(1 / 28)   # transaksi terakhir 1 hari lalu


def test_fitur_sama_dengan_perhitungan_pandas():
    rng = np.random.default_rng(1)
    s = pd.Series(rng.poisson(0.5, size=40), index=pd.date_range(end="2026-11-23", periods=40))
    f = history_features(s.tolist())
    assert f["log_demand_7"] == pytest.approx(np.log1p(7 * s.rolling(7).mean().iloc[-1]))
    assert f["log_demand_14"] == pytest.approx(np.log1p(7 * s.rolling(14).mean().iloc[-1]))
    assert f["log_demand_28"] == pytest.approx(np.log1p(7 * s.rolling(28).mean().iloc[-1]))
    assert f["zero_share_28"] == pytest.approx((s.iloc[-28:] == 0).mean())


def test_riwayat_lebih_dari_28_hari_hanya_28_terakhir_yang_dipakai():
    base = [1, 0, 2, 0, 0, 1, 0] * 4
    assert history_features([9, 9, 9, 9] + base) == history_features(base)


def test_tidak_pernah_terjual_dalam_28_hari():
    f = history_features([0] * 28)
    assert f["days_since_sale"] == 1.0 and f["zero_share_28"] == 1.0 and f["log_demand_28"] == 0.0


def test_riwayat_kosong_ditolak():
    with pytest.raises(ValueError):
        history_features([])


def test_kategori_huruf_besar_kecil_dan_spasi():
    assert normalize_category("  Oli   Mesin ") == "oli mesin"
    assert match_category("oli mesin", CATS) == "Oli Mesin"
    assert match_category("KAMPAS REM ", CATS) == "Kampas Rem"
    assert match_category("Oli & Pelumas", CATS) is None


def test_feature_row_urutan_dan_kategori_tak_dikenal():
    names = feature_names(["log_demand_28"], CATS)
    hist = [1] * 28
    known = feature_row(hist, "Ban", names, CATS)
    assert names == ["log_demand_28", "cat_Aki", "cat_Ban", "cat_Kampas Rem", "cat_Oli Mesin"]
    assert known[1:] == [0.0, 1.0, 0.0, 0.0]
    unknown = feature_row(hist, "Kategori Baru", names, CATS)
    assert unknown[1:] == [0.0, 0.0, 0.0, 0.0] and unknown[0] == known[0]


def test_data_latih_jumlah_baris_dan_target():
    rng = np.random.default_rng(0)
    G = rng.poisson(0.6, size=(3, 40)).astype(float)
    rows, y, origin, item = build_training_rows(G)
    assert len(rows) == 3 * (40 - HORIZON_DAYS - FIRST_ORIGIN_INDEX)
    k = 5                                                      # baris ke-5: cek manual nilai targetnya
    t, i = origin[k], item[k]
    assert y[k] == G[i, t + 1: t + 1 + HORIZON_DAYS].sum()


def test_tidak_ada_kebocoran_masa_depan():
    rng = np.random.default_rng(2)
    G = rng.poisson(0.6, size=(2, 45)).astype(float)
    rows_a, _, origin, item = build_training_rows(G)
    G2 = G.copy()
    t_pilih, i_pilih = 20, 1
    G2[i_pilih, t_pilih + 1:] += 7                             # ubah data masa depan setelah titik t_pilih
    rows_b, _, _, _ = build_training_rows(G2)
    k = int(np.where((origin == t_pilih) & (item == i_pilih))[0][0])
    assert rows_a[k] == rows_b[k]                              # fitur di titik t_pilih harus tetap sama


def test_matriks_desain_sama_dengan_feature_row():
    rng = np.random.default_rng(3)
    G = rng.poisson(0.6, size=(4, 40)).astype(float)
    cats_item = ["Aki", "Ban", "Kampas Rem", "Oli Mesin"]
    names = feature_names(NUMERIC_FEATURES, CATS)
    rows, _, origin, item = build_training_rows(G)
    X = design_matrix(rows, item, cats_item, CATS, names)
    for k in (0, 7, 31):
        hist = G[item[k], : origin[k] + 1]
        assert X[k].tolist() == pytest.approx(feature_row(hist, cats_item[item[k]], names, CATS))