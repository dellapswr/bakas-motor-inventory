import streamlit as st
from data_loader import load_dataset_cached

# Fungsi format mata uang Rupiah
def format_rupiah(value):
    return f"Rp{int(value):,}".replace(",", ".")

# Konfigurasi halaman dashboard
st.set_page_config(
    page_title="Bakas Motor Analytics",
    page_icon="🏍️",
    layout="wide"
)

# Judul dashboard
st.title("🏍️ Bakas Motor Inventory Analytics")

st.subheader("Business Analytics Dashboard")

st.write(
    "Dashboard analitik persediaan sparepart "
    "untuk mendukung pengambilan keputusan "
    "pemilik Bengkel Bakas Motor."
)

st.divider()

# Informasi proyek
st.info("Capstone Project Asah 2026 | Team A26-CS209")

# Status pengembangan
st.success("Streamlit berhasil dijalankan!")

st.caption(
    "Dashboard dalam tahap pengembangan."
)

# Memuat dataset persediaan dan rekomendasi restock
inventory_df = load_dataset_cached("inventory_analytics")

restock_df = load_dataset_cached("restock_recommendations")

# Informasi sumber data
st.divider()
st.subheader("Data Inventory")
st.caption("Sumber data: Dataset V2 - Synthetic Data")

# Pengujian informasi persediaan
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total SKU", inventory_df["item_id"].nunique())

with col2:
    st.metric("Total Stok", int(inventory_df["current_stock"].sum()))

with col3:
    st.metric(
        "Perlu Restock",
        int((inventory_df["restock_status"] == "Perlu Restock").sum())
    )

# ==================================================
# KPI FINANSIAL PERSEDIAAN
# ==================================================

st.divider()
st.subheader("Ringkasan Finansial Persediaan")

st.caption(
    "Estimasi nilai finansial berdasarkan stok, harga modal, "
    "harga jual, dan rekomendasi restock pada Dataset V2."
)

# Menghitung total nilai modal persediaan
inventory_cost_value = int(
    (
        inventory_df["current_stock"]
        * inventory_df["cost_price"]
    ).sum()
)

# Menghitung total potensi nilai jual persediaan
inventory_retail_value = int(
    (
        inventory_df["current_stock"]
        * inventory_df["selling_price"]
    ).sum()
)

# Menghitung potensi laba kotor persediaan
potential_gross_profit = (
    inventory_retail_value - inventory_cost_value
)

# Menghitung estimasi biaya restock
estimated_restock_cost = int(
    restock_df["estimated_restock_cost"].sum()
)

# Menampilkan KPI finansial baris pertama
financial_col1, financial_col2 = st.columns(2)

with financial_col1:
    st.metric(
        label="Total Nilai Modal Persediaan",
        value=format_rupiah(inventory_cost_value),
        help=(
            "Total nilai modal yang tertanam pada "
            "seluruh stok persediaan saat ini."
        )
    )

with financial_col2:
    st.metric(
        label="Total Potensi Nilai Jual",
        value=format_rupiah(inventory_retail_value),
        help=(
            "Estimasi nilai penjualan apabila seluruh "
            "stok terjual sesuai harga jual yang tercatat."
        )
    )

# Menampilkan KPI finansial baris kedua
financial_col3, financial_col4 = st.columns(2)

with financial_col3:
    st.metric(
        label="Potensi Laba Kotor",
        value=format_rupiah(potential_gross_profit),
        help=(
            "Selisih antara potensi nilai jual dan "
            "total nilai modal persediaan. "
            "Bukan laba yang sudah terealisasi."
        )
    )

with financial_col4:
    st.metric(
        label="Estimasi Biaya Restock",
        value=format_rupiah(estimated_restock_cost),
        help=(
            "Estimasi kebutuhan modal untuk memenuhi "
            "rekomendasi restock berbasis aturan persediaan."
        )
    )

# Informasi tambahan mengenai KPI finansial
st.caption(
    "Catatan: Nilai finansial merupakan estimasi berdasarkan "
    "dataset sintetis, bukan laporan keuangan aktual bengkel. "
    "Potensi laba kotor bukan laba bersih maupun laba terealisasi."
)

st.divider()

# Menampilkan preview dataset
st.subheader("Preview Data Persediaan")

preview_columns = [
    "item_id",
    "item_name",
    "category",
    "current_stock",
    "movement_category",
    "restock_status"
]

st.dataframe(
    inventory_df[preview_columns].head(10),
    hide_index=True
)
