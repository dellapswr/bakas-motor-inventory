import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Menyiapkan folder dan tampilan grafik
os.makedirs("reports/figures", exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 120

# Membaca hasil pengolahan Data Science
df_analytics = pd.read_csv("data/processed/inventory_analytics.csv")
df_category = pd.read_csv("data/processed/category_summary.csv")
df_trend = pd.read_csv("data/processed/daily_movement_trend.csv")
df_restock = pd.read_csv("data/processed/restock_recommendations.csv")

# Memastikan kolom yang dibutuhkan tersedia
required_columns = {
    "analytics": [
        "item_id", "category", "movement_category",
        "total_qty_out", "restock_status"
    ],
    "category": [
        "category", "total_qty_out", "need_restock_items"
    ],
    "trend": ["tx_date", "total_qty_in", "total_qty_out"],
    "restock": [
        "item_id", "category", "qty_out_direct_sales",
        "qty_out_service_usage", "urgency_level"
    ]
}

datasets = {
    "analytics": df_analytics,
    "category": df_category,
    "trend": df_trend,
    "restock": df_restock
}

for name, columns in required_columns.items():
    missing = [col for col in columns if col not in datasets[name].columns]
    if missing:
        raise ValueError(
            f"Kolom {missing} tidak ditemukan pada data {name}."
        )

# Memeriksa konsistensi data sebelum membuat grafik
if df_analytics["item_id"].nunique() != len(df_analytics):
    raise ValueError("Ditemukan item_id duplikat pada inventory_analytics.")

if df_restock["item_id"].nunique() != len(df_restock):
    raise ValueError("Ditemukan item_id duplikat pada restock_recommendations.")

movement_order = ["Fast-Moving", "Slow-Moving"]
movement_values = set(df_analytics["movement_category"].dropna().unique())

if not movement_values.issubset(set(movement_order)):
    raise ValueError(
        f"Ditemukan kategori perputaran yang tidak sesuai: {movement_values}"
    )

# Periode simulasi yang digunakan pada Dataset V2
start_date = pd.Timestamp("2026-09-25")
end_date = pd.Timestamp("2026-11-23")
date_range = pd.date_range(start=start_date, end=end_date, freq="D")

df_trend["tx_date"] = pd.to_datetime(df_trend["tx_date"])
df_trend = (
    df_trend.set_index("tx_date")
    .reindex(date_range, fill_value=0)
    .rename_axis("tx_date")
    .reset_index()
)

if len(df_trend) != 60:
    raise ValueError("Tren mutasi harian tidak mencakup 60 hari pengamatan.")

print("=" * 60)
print("VISUALISASI EDA - BAKAS MOTOR DATASET V2")
print("=" * 60)
print("Total SKU:", len(df_analytics))
print("Total kategori:", df_analytics["category"].nunique())
print("Jumlah hari pengamatan:", len(df_trend))

# Grafik 1: Distribusi perputaran barang
plt.figure(figsize=(8, 5))

movement_counts = (
    df_analytics["movement_category"]
    .value_counts()
    .reindex(movement_order, fill_value=0)
)

ax = sns.barplot(
    x=movement_counts.index,
    y=movement_counts.values,
    hue=movement_counts.index,
    palette=["#2ecc71", "#e74c3c"],
    legend=False
)

plt.title(
    "Distribusi SKU Berdasarkan Perputaran Barang",
    fontweight="bold"
)
plt.xlabel("Kategori Perputaran Barang")
plt.ylabel("Jumlah SKU")

for container in ax.containers:
    ax.bar_label(container, fmt="%d", padding=3)

plt.tight_layout()
plt.savefig("reports/figures/01_movement_distribution.png")
plt.close()

# Grafik 2: Barang keluar dan kebutuhan restock per kategori
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

cat_sorted = df_category.sort_values("total_qty_out", ascending=True)
axes[0].barh(
    cat_sorted["category"],
    cat_sorted["total_qty_out"],
    color="#3498db"
)
axes[0].set_title("Total Barang Keluar per Kategori", fontweight="bold")
axes[0].set_xlabel("Total Unit Keluar")
axes[0].set_ylabel("Kategori")

for container in axes[0].containers:
    axes[0].bar_label(container, fmt="%d", padding=3)

cat_restock = df_category.sort_values(
    "need_restock_items", ascending=True
)
axes[1].barh(
    cat_restock["category"],
    cat_restock["need_restock_items"],
    color="#e67e22"
)
axes[1].set_title(
    "Jumlah SKU Perlu Restock per Kategori",
    fontweight="bold"
)
axes[1].set_xlabel("Jumlah SKU")
axes[1].set_ylabel("")

for container in axes[1].containers:
    axes[1].bar_label(container, fmt="%d", padding=3)

plt.tight_layout()
plt.savefig("reports/figures/02_category_out_and_restock.png")
plt.close()

# Grafik 3: Tren mutasi selama 60 hari
plt.figure(figsize=(12, 5))

plt.plot(
    df_trend["tx_date"],
    df_trend["total_qty_in"],
    label="Barang Masuk (IN)",
    color="#27ae60",
    linewidth=1.8
)
plt.plot(
    df_trend["tx_date"],
    df_trend["total_qty_out"],
    label="Barang Keluar (OUT)",
    color="#c0392b",
    linewidth=1.8
)

plt.title(
    "Tren Mutasi Barang Harian - Periode 60 Hari",
    fontweight="bold"
)
plt.xlabel("Tanggal")
plt.ylabel("Jumlah Unit")
plt.legend()
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("reports/figures/03_daily_movement_trend.png")
plt.close()

# Grafik 4: Perbandingan sumber barang keluar
source_summary = (
    df_restock.groupby("category")[
        ["qty_out_direct_sales", "qty_out_service_usage"]
    ]
    .sum()
    .sort_values("qty_out_direct_sales")
)

total_out_analytics = df_analytics["total_qty_out"].sum()
total_out_sources = (
    df_restock["qty_out_direct_sales"].sum()
    + df_restock["qty_out_service_usage"].sum()
)

if total_out_analytics != total_out_sources:
    raise ValueError(
        "Total barang keluar pada analisis tidak sama dengan rincian sumber."
    )

source_summary.plot(
    kind="barh",
    stacked=True,
    figsize=(10, 5),
    color=["#3498db", "#16a085"]
)

plt.title(
    "Perbandingan Barang Keluar Berdasarkan Sumber",
    fontweight="bold"
)
plt.xlabel("Total Unit Keluar")
plt.ylabel("Kategori Barang")
plt.legend(["Penjualan Langsung", "Pemakaian Servis"])
plt.tight_layout()
plt.savefig("reports/figures/04_outflow_by_source.png")
plt.close()

# Grafik 5: Distribusi tingkat urgensi restock
urgency_order = [
    "Normal (Belum Perlu)",
    "Pantau - Jadwal Mingguan",
    "Prioritas Tinggi - Perlu Restock",
    "Kritis - Perlu Evaluasi Segera"
]

urgency_summary = (
    df_restock["urgency_level"]
    .value_counts()
    .reindex(urgency_order, fill_value=0)
)

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    x=urgency_summary.values,
    y=urgency_summary.index,
    color="#e67e22"
)

plt.title("Distribusi Tingkat Urgensi Restock", fontweight="bold")
plt.xlabel("Jumlah SKU")
plt.ylabel("Tingkat Urgensi")

for container in ax.containers:
    ax.bar_label(container, fmt="%d", padding=3)

plt.tight_layout()
plt.savefig("reports/figures/05_restock_urgency.png")
plt.close()

# Menampilkan ringkasan hasil visualisasi
print("\\n=== RINGKASAN VISUALISASI ===")
print("Grafik 1: Distribusi Movement Category")
print("Grafik 2: Total OUT dan Restock per Kategori")
print("Grafik 3: Tren Mutasi Harian (60 Hari)")
print("Grafik 4: Barang Keluar berdasarkan Sumber")
print("Grafik 5: Distribusi Urgensi Restock")
print("\\nSeluruh grafik berhasil disimpan di reports/figures/")
print("=== VISUALISASI EDA SELESAI ===")
