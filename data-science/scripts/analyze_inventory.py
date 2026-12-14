
import os
import numpy as np
import pandas as pd

# Periode pengamatan Dataset V2 (60 hari kalender).
SIMULATION_START = "2026-09-25"
SIMULATION_END = "2026-11-23"

# =====================================================
# 0. PERSIAPAN DIREKTORI DAN SUMBER DATA
# =====================================================

os.makedirs("data/processed", exist_ok=True)

items_path = "data/synthetic/synthetic_sparepart_items.csv"
tx_path = "data/synthetic/synthetic_sparepart_transactions.csv"
summary_path = "data/synthetic/synthetic_sparepart_summary.csv"

df_items = pd.read_csv(items_path)
df_tx = pd.read_csv(tx_path)
df_summary = pd.read_csv(summary_path)

df_tx["tx_date"] = pd.to_datetime(df_tx["tx_date"])

# =====================================================
# 1. DATA QUALITY & VALIDASI AWAL
# =====================================================

print("=" * 60)
print("ANALISIS INVENTORY BAKAS MOTOR - DATASET V2")
print("=" * 60)

print("\n=== 1. DATA QUALITY & WRANGLING CHECK ===")

print("Total Master Sparepart :", len(df_items))
print("Total Transaksi        :", len(df_tx))
print("Total Ringkasan        :", len(df_summary))

print("\nMissing Values Master :",
      df_items.isnull().sum().sum())

print("Duplikasi ID Master   :",
      df_items["item_id"].duplicated().sum())

print("\nMissing Values Transaksi :",
      df_tx.isnull().sum().sum())

print("Duplikasi ID Transaksi   :",
      df_tx["transaction_id"].duplicated().sum())

print("\nDuplikasi ID Ringkasan   :",
      df_summary["item_id"].duplicated().sum())

# Memastikan ID barang pada semua sumber konsisten
assert df_items["item_id"].is_unique, "ID master duplikat"
assert df_summary["item_id"].is_unique, "ID ringkasan duplikat"
assert df_tx["transaction_id"].is_unique, "ID transaksi duplikat"

assert set(df_items["item_id"]) == set(df_summary["item_id"]), (
    "ID master dan ringkasan tidak sesuai"
)

assert set(df_tx["item_id"]).issubset(set(df_items["item_id"])), (
    "Terdapat item_id transaksi yang tidak ditemukan di master"
)

# =====================================================
# 2. PENGGABUNGAN MASTER DAN RINGKASAN PERSEDIAAN
# =====================================================

summary_columns = [
    "item_id",
    "total_qty_in",
    "tx_in_count",
    "total_qty_out",
    "tx_out_count",
    "current_stock",
    "movement_category"
]

df_analytics = df_items.merge(
    df_summary[summary_columns],
    on="item_id",
    how="left",
    validate="one_to_one"
)

print("\n=== 2. PENGGABUNGAN DATA ===")
print("Jumlah SKU hasil penggabungan:", len(df_analytics))

# Memastikan tidak ada data stok kosong
assert df_analytics["current_stock"].notna().all()

# Memastikan seluruh nilai mutasi valid
assert (df_analytics["total_qty_in"] >= 0).all()
assert (df_analytics["total_qty_out"] >= 0).all()

# =====================================================
# 3. ANALISIS PERPUTARAN BARANG
# =====================================================

# Menggunakan klasifikasi yang sudah ditetapkan
# pada Dataset V2 berdasarkan median Q50.

valid_movement = ["Fast-Moving", "Slow-Moving"]

assert df_analytics["movement_category"].notna().all(), (
    "Terdapat movement_category kosong"
)
assert df_analytics["movement_category"].isin(
    valid_movement
).all(), "Ditemukan kategori movement selain Fast-Moving/Slow-Moving"

movement_summary = (
    df_analytics["movement_category"]
    .value_counts()
    .rename_axis("movement_category")
    .reset_index(name="jumlah_sku")
)

print("\n=== 3. DISTRIBUSI PERPUTARAN BARANG ===")
print(movement_summary.to_string(index=False))

# =====================================================
# 4. ANALISIS RATA-RATA BARANG KELUAR
# =====================================================

simulation_dates = pd.date_range(
    start=SIMULATION_START,
    end=SIMULATION_END,
    freq="D"
)
simulation_days = len(simulation_dates)

# Pastikan seluruh transaksi berada dalam periode simulasi.
assert not df_tx["tx_date"].isna().any(), "Terdapat tanggal transaksi kosong"
assert df_tx["tx_date"].between(
    pd.Timestamp(SIMULATION_START),
    pd.Timestamp(SIMULATION_END)
).all(), "Terdapat transaksi di luar periode simulasi"

df_analytics["avg_daily_out"] = (
    df_analytics["total_qty_out"] / simulation_days
).round(2)

df_analytics["estimated_days_left"] = np.where(
    df_analytics["avg_daily_out"] > 0,
    (
        df_analytics["current_stock"]
        / df_analytics["avg_daily_out"]
    ).round(1),
    np.nan
)

print("\n=== 4. ANALISIS BARANG KELUAR ===")
print("Jumlah hari pengamatan:", simulation_days)
print(
    "Total barang keluar:",
    df_analytics["total_qty_out"].sum()
)

print(
    "Rata-rata barang keluar per hari:",
    round(
        df_analytics["total_qty_out"].sum()
        / simulation_days,
        2
    )
)

# =====================================================
# 5. ANALISIS STATUS DAN REKOMENDASI RESTOCK
# =====================================================

# Batas pemicu restock memakai min_stock_threshold.
# Target pengisian kembali adalah normal_stock_capacity.

df_analytics["restock_status"] = np.where(
    df_analytics["current_stock"]
    <= df_analytics["min_stock_threshold"],
    "Perlu Restock",
    "Aman"
)

df_analytics["suggested_restock_qty"] = np.where(
    df_analytics["restock_status"] == "Perlu Restock",
    np.maximum(
        df_analytics["normal_stock_capacity"]
        - df_analytics["current_stock"],
        0
    ),
    0
)

print("\n=== 5. STATUS PERSEDIAAN ===")

print(
    df_analytics["restock_status"]
    .value_counts()
    .to_string()
)

# =====================================================
# 6. REKAP PER KATEGORI BARANG
# =====================================================

category_summary = (
    df_analytics.groupby("category")
    .agg(
        total_sku=("item_id", "count"),
        total_current_stock=("current_stock", "sum"),
        total_qty_out=("total_qty_out", "sum"),
        fast_moving_items=(
            "movement_category",
            lambda s: (s == "Fast-Moving").sum()
        ),
        slow_moving_items=(
            "movement_category",
            lambda s: (s == "Slow-Moving").sum()
        ),
        need_restock_items=(
            "restock_status",
            lambda s: (s == "Perlu Restock").sum()
        )
    )
    .reset_index()
    .sort_values("total_qty_out", ascending=False)
)

print("\n=== 6. RINGKASAN PER KATEGORI ===")
print(category_summary.to_string(index=False))

# =====================================================
# 7. REKAP PER LOKASI RAK
# =====================================================

rack_summary = (
    df_analytics.groupby(
        ["rack_location", "category"]
    )
    .agg(
        total_sku=("item_id", "count"),
        total_current_stock=("current_stock", "sum"),
        total_qty_out=("total_qty_out", "sum"),
        need_restock_items=(
            "restock_status",
            lambda s: (s == "Perlu Restock").sum()
        )
    )
    .reset_index()
    .sort_values(["rack_location", "category"])
)

print("\n=== 7. RINGKASAN PER LOKASI RAK ===")
print(rack_summary.to_string(index=False))

# =====================================================
# 8. ANALISIS TREN MUTASI HARIAN
# =====================================================

daily_trend = (
    df_tx.groupby(["tx_date", "tx_type"])["quantity"]
    .sum()
    .unstack(fill_value=0)
    .reindex(
        index=simulation_dates,
        columns=["IN", "OUT"],
        fill_value=0
    )
    .rename_axis("tx_date")
    .reset_index()
)

daily_trend = daily_trend.rename(
    columns={
        "IN": "total_qty_in",
        "OUT": "total_qty_out"
    }
)

print("\n=== 8. TREN MUTASI HARIAN ===")
print("Jumlah tanggal:", len(daily_trend))
print(daily_trend.head().to_string(index=False))

# =====================================================
# 9. DAFTAR BARANG KRITIS
# =====================================================

critical_items = (
    df_analytics[
        df_analytics["restock_status"] == "Perlu Restock"
    ]
    .sort_values(
        ["movement_category", "current_stock"],
        ascending=[True, True]
    )
)

print("\n=== 9. DAFTAR BARANG PERLU RESTOCK ===")
print("Jumlah SKU:", len(critical_items))

# =====================================================
# 10. PENYIMPANAN HASIL ANALISIS
# =====================================================

outputs = {
    "inventory_analytics.csv": df_analytics,
    "category_summary.csv": category_summary,
    "rack_location_summary.csv": rack_summary,
    "daily_movement_trend.csv": daily_trend,
    "critical_restock_items.csv": critical_items
}

for filename, dataframe in outputs.items():
    output_path = os.path.join(
        "data/processed",
        filename
    )

    dataframe.to_csv(output_path, index=False)

    print("Berhasil disimpan:", output_path)

# =====================================================
# 11. RINGKASAN AKHIR
# =====================================================

print("\n" + "=" * 60)
print("ANALISIS INVENTORY SELESAI")
print("=" * 60)

print("Total SKU                 :", len(df_analytics))
print("Total transaksi           :", len(df_tx))
print("Total hari pengamatan     :", simulation_days)

print(
    "Total barang masuk        :",
    df_analytics["total_qty_in"].sum()
)

print(
    "Total barang keluar       :",
    df_analytics["total_qty_out"].sum()
)

print(
    "SKU Fast-Moving           :",
    (df_analytics["movement_category"] == "Fast-Moving").sum()
)

print(
    "SKU Slow-Moving           :",
    (df_analytics["movement_category"] == "Slow-Moving").sum()
)

print(
    "SKU Perlu Restock         :",
    len(critical_items)
)

print("\nSeluruh file analisis berhasil diperbarui.")
