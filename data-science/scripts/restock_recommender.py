
import os
import numpy as np
import pandas as pd

# =====================================================
# 0. PERSIAPAN DATA
# =====================================================

os.makedirs("data/processed", exist_ok=True)

analytics_path = "data/processed/inventory_analytics.csv"
tx_path = "data/synthetic/synthetic_sparepart_transactions.csv"
SIMULATION_DAYS = 60

df = pd.read_csv(analytics_path)
df_tx = pd.read_csv(tx_path)

df_tx["tx_date"] = pd.to_datetime(df_tx["tx_date"])

required_tx_columns = [
    "item_id",
    "tx_type",
    "tx_source",
    "quantity",
    "lead_time_days"
]

missing_tx_columns = [
    col for col in required_tx_columns
    if col not in df_tx.columns
]

if missing_tx_columns:
    raise ValueError(
        f"Kolom transaksi tidak ditemukan: {missing_tx_columns}"
    )

if df_tx[["item_id", "tx_type", "tx_source", "quantity"]].isna().any().any():
    raise ValueError("Ditemukan nilai kosong pada kolom utama transaksi.")

if (df_tx["quantity"] <= 0).any():
    raise ValueError("Kuantitas transaksi harus lebih besar dari nol.")

print("=" * 60)
print("RESTOCK RECOMMENDER - BAKAS MOTOR DATASET V2")
print("=" * 60)

# =====================================================
# 1. VALIDASI SUMBER DATA
# =====================================================

required_columns = [
    "item_id",
    "item_name",
    "category",
    "unit",
    "cost_price",
    "current_stock",
    "normal_stock_capacity",
    "min_stock_threshold",
    "total_qty_out",
    "avg_daily_out",
    "estimated_days_left",
    "movement_category"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Kolom inventory analytics tidak ditemukan: {missing_columns}"
    )

if not df["item_id"].is_unique:
    raise ValueError("Ditemukan item_id duplikat.")

valid_movement = ["Fast-Moving", "Slow-Moving"]

if not df["movement_category"].isin(valid_movement).all():
    raise ValueError("Kategori movement tidak sesuai Dataset V2.")

if df["movement_category"].isna().any():
    raise ValueError("Ditemukan movement_category kosong.")

if df["avg_daily_out"].isna().any():
    raise ValueError("Ditemukan avg_daily_out kosong.")

# Pastikan rata-rata barang keluar menggunakan periode simulasi 60 hari.
expected_avg_out = (df["total_qty_out"] / SIMULATION_DAYS).round(2)
if not np.allclose(
    df["avg_daily_out"].astype(float),
    expected_avg_out.astype(float),
    atol=0.02
):
    raise ValueError(
        "avg_daily_out belum sesuai dengan periode simulasi 60 hari. "
        "Jalankan analyze_inventory.py terlebih dahulu."
    )

print("\n=== VALIDASI SUMBER DATA ===")
print("Total SKU:", len(df))
print("Total transaksi:", len(df_tx))
print("Sumber data berhasil dibaca.")

# =====================================================
# 2. ANALISIS LEAD TIME SUPPLIER
# =====================================================

supplier_tx = df_tx[
    (df_tx["tx_type"] == "IN") &
    (df_tx["tx_source"] == "Pembelian Supplier")
].copy()

if supplier_tx.empty:
    raise ValueError("Tidak ditemukan transaksi pembelian supplier.")

if supplier_tx["lead_time_days"].isna().any():
    raise ValueError("Ditemukan lead_time_days kosong pada transaksi supplier.")

if (supplier_tx["lead_time_days"] < 0).any():
    raise ValueError("Ditemukan lead_time_days negatif pada transaksi supplier.")

lead_time_agg = (
    supplier_tx.groupby("item_id")["lead_time_days"]
    .agg(
        avg_lead_time_days="mean",
        max_lead_time_days="max"
    )
    .reset_index()
)

lead_time_agg["avg_lead_time_days"] = (
    lead_time_agg["avg_lead_time_days"].round(2)
)

# Rata-rata keseluruhan sebagai estimasi untuk SKU
# yang belum mempunyai histori pembelian supplier.
global_avg_lead = supplier_tx["lead_time_days"].mean()

# Nilai maksimum keseluruhan digunakan sebagai
# estimasi konservatif untuk SKU tanpa histori supplier.
global_max_lead = supplier_tx["lead_time_days"].max()

df_rec = df.merge(
    lead_time_agg,
    on="item_id",
    how="left",
    validate="one_to_one"
)

df_rec["lead_time_basis"] = np.where(
    df_rec["avg_lead_time_days"].isna(),
    "Estimasi rata-rata supplier",
    "Histori pembelian SKU"
)

df_rec["avg_lead_time_days"] = (
    df_rec["avg_lead_time_days"].fillna(global_avg_lead)
)

df_rec["max_lead_time_days"] = (
    df_rec["max_lead_time_days"].fillna(global_max_lead)
)

print("\n=== ANALISIS LEAD TIME ===")
print("Rata-rata lead time supplier:",
      round(global_avg_lead, 2), "hari")
print("Maksimum lead time supplier:",
      global_max_lead, "hari")

# =====================================================
# 3. RINCIAN SUMBER BARANG KELUAR
# =====================================================

out_tx = df_tx[
    df_tx["tx_type"] == "OUT"
].copy()

valid_out_sources = ["Penjualan Langsung", "Pemakaian Servis"]
if not out_tx["tx_source"].isin(valid_out_sources).all():
    raise ValueError("Ditemukan sumber transaksi OUT yang tidak dikenali.")

source_pivot = (
    out_tx.pivot_table(
        index="item_id",
        columns="tx_source",
        values="quantity",
        aggfunc="sum",
        fill_value=0
    )
    .reset_index()
)

source_pivot.columns.name = None

source_pivot = source_pivot.rename(
    columns={
        "Penjualan Langsung": "qty_out_direct_sales",
        "Pemakaian Servis": "qty_out_service_usage"
    }
)

for col in [
    "qty_out_direct_sales",
    "qty_out_service_usage"
]:
    if col not in source_pivot.columns:
        source_pivot[col] = 0

df_rec = df_rec.merge(
    source_pivot,
    on="item_id",
    how="left",
    validate="one_to_one"
)

for col in [
    "qty_out_direct_sales",
    "qty_out_service_usage"
]:
    df_rec[col] = df_rec[col].fillna(0).astype(int)

# Validasi total barang keluar
assert (
    df_rec["qty_out_direct_sales"].sum()
    + df_rec["qty_out_service_usage"].sum()
    == df_rec["total_qty_out"].sum()
), "Rekonsiliasi sumber barang keluar tidak sesuai."

# =====================================================
# 4. RASIO PERSEDIAAN
# =====================================================

if (df_rec["normal_stock_capacity"] < 0).any():
    raise ValueError("Kapasitas stok normal tidak boleh negatif.")

if (df_rec["current_stock"] < 0).any():
    raise ValueError("Stok terkini tidak boleh negatif.")


df_rec["stock_ratio_to_normal"] = np.where(
    df_rec["normal_stock_capacity"] > 0,
    (
        df_rec["current_stock"]
        / df_rec["normal_stock_capacity"]
    ),
    0
).round(3)

# =====================================================
# 5. STATUS DAN JUMLAH RESTOCK
# =====================================================

df_rec["restock_status"] = np.where(
    df_rec["current_stock"] <= df_rec["min_stock_threshold"],
    "Perlu Restock",
    "Aman"
)

# Jumlah pemesanan dihitung sampai kapasitas stok normal.
# Lead time digunakan untuk menentukan tingkat urgensi.
df_rec["recommended_order_qty"] = np.where(
    df_rec["restock_status"] == "Perlu Restock",
    np.maximum(
        df_rec["normal_stock_capacity"]
        - df_rec["current_stock"],
        0
    ),
    0
).astype(int)

# =====================================================
# 6. ESTIMASI BIAYA RESTOCK
# =====================================================

df_rec["estimated_restock_cost"] = (
    df_rec["recommended_order_qty"]
    * df_rec["cost_price"]
)

# =====================================================
# 7. KLASIFIKASI URGENSI
# =====================================================

def assign_urgency(row):

    if row["restock_status"] == "Aman":
        return "Normal (Belum Perlu)"

    if (
        row["estimated_days_left"] <= row["max_lead_time_days"]
        or (
            row["movement_category"] == "Fast-Moving"
            and row["stock_ratio_to_normal"] <= 0.30
        )
    ):
        return "Kritis - Perlu Evaluasi Segera"

    if row["movement_category"] == "Fast-Moving":
        return "Prioritas Tinggi - Perlu Restock"

    return "Pantau - Jadwal Mingguan"


df_rec["urgency_level"] = df_rec.apply(
    assign_urgency,
    axis=1
)

# =====================================================
# 8. SKOR PRIORITAS
# =====================================================

movement_weight = {
    "Fast-Moving": 30,
    "Slow-Moving": 5
}

df_rec["priority_score"] = np.where(
    df_rec["restock_status"] == "Perlu Restock",

    (
        df_rec["movement_category"]
        .map(movement_weight)
        + (
            (1 - df_rec["stock_ratio_to_normal"])
            .clip(0, 1) * 50
        )
        + np.where(
            df_rec["estimated_days_left"]
            <= df_rec["max_lead_time_days"],
            20,
            0
        )
    ).round(1),

    0.0
)

# =====================================================
# 9. PENJELASAN REKOMENDASI
# =====================================================

def build_reason(row):

    if row["restock_status"] == "Aman":
        return (
            f"Stok tersedia {row['current_stock']} "
            f"{row['unit']}, masih di atas batas minimum "
            f"{row['min_stock_threshold']} {row['unit']}."
        )

    return (
        f"Stok tersedia {row['current_stock']} "
        f"{row['unit']} atau "
        f"{row['stock_ratio_to_normal'] * 100:.1f}% "
        f"dari kapasitas normal. "
        f"Rata-rata barang keluar "
        f"{row['avg_daily_out']} unit per hari. "
        f"Estimasi sisa persediaan "
        f"{row['estimated_days_left']} hari. "
        f"Disarankan memesan "
        f"{row['recommended_order_qty']} "
        f"{row['unit']} untuk mencapai kapasitas normal."
    )


df_rec["recommendation_note"] = df_rec.apply(
    build_reason,
    axis=1
)

# =====================================================
# 10. PENGURUTAN PRIORITAS
# =====================================================

df_rec = df_rec.sort_values(
    ["priority_score", "total_qty_out"],
    ascending=[False, False]
).reset_index(drop=True)

# =====================================================
# 11. PENYIMPANAN HASIL
# =====================================================

output_path = (
    "data/processed/restock_recommendations.csv"
)

df_rec.to_csv(output_path, index=False)

# =====================================================
# 12. RINGKASAN HASIL
# =====================================================

need_order = df_rec[
    df_rec["recommended_order_qty"] > 0
]

print("\n=== RINGKASAN REKOMENDASI RESTOCK ===")

print("Total SKU dianalisis:",
      len(df_rec))

print("Total SKU perlu restock:",
      len(need_order))

print(
    "Estimasi total modal restock: Rp",
    f"{need_order['estimated_restock_cost'].sum():,.0f}"
)

print("\nDistribusi Status Restock:")
print(
    df_rec["restock_status"]
    .value_counts()
    .to_string()
)

print("\nDistribusi Tingkat Urgensi:")
print(
    df_rec["urgency_level"]
    .value_counts()
    .to_string()
)

print("\n=== TOP 10 PRIORITAS RESTOCK ===")

preview_columns = [
    "item_id",
    "item_name",
    "movement_category",
    "current_stock",
    "min_stock_threshold",
    "normal_stock_capacity",
    "recommended_order_qty",
    "estimated_restock_cost",
    "urgency_level"
]

print(
    need_order[preview_columns]
    .head(10)
    .to_string(index=False)
)

print("\n=== REKONSILIASI ===")

print(
    "Jumlah SKU Perlu Restock sesuai Analytics:",
    (
        df_rec["restock_status"] == "Perlu Restock"
    ).sum()
)

print(
    "Total quantity OUT:",
    df_rec["total_qty_out"].sum()
)

print("\nFile berhasil disimpan:", output_path)
print("=== RESTOCK RECOMMENDER SELESAI ===")
