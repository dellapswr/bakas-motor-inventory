import streamlit as st
from data_loader import load_dataset_cached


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


# Memuat dataset persediaan
inventory_df = load_dataset_cached("inventory_analytics")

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
