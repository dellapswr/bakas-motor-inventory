# Import library
from pathlib import Path
import pandas as pd
import streamlit as st

# Konfigurasi lokasi direktori
BASE_DIR = Path(__file__).resolve().parent.parent

# Lokasi utama Dataset V2
DATA_DIR = BASE_DIR / "data" / "private" / "v2"

# Lokasi dataset raw dan processed
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

# Fungsi pembacaan dataset CSV
def load_csv(file_path: Path) -> pd.DataFrame:
    """Membaca file CSV dan mengembalikan DataFrame."""

    # Memastikan file tersedia
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {file_path}"
        )

    # Membaca dataset menggunakan Pandas
    df = pd.read_csv(file_path)

    return df

# Pemetaan seluruh Dataset V2
DATASET_PATHS = {
    # Raw datasets
    "items": RAW_DIR / "synthetic_sparepart_items.csv",
    "summary": RAW_DIR / "synthetic_sparepart_summary.csv",
    "transactions": RAW_DIR / "synthetic_sparepart_transactions.csv",

    # Processed datasets
    "category_summary": PROCESSED_DIR / "category_summary.csv",
    "critical_restock_items": PROCESSED_DIR / "critical_restock_items.csv",
    "daily_movement_trend": PROCESSED_DIR / "daily_movement_trend.csv",
    "daily_outflow": PROCESSED_DIR / "daily_outflow.csv",
    "inventory_analytics": PROCESSED_DIR / "inventory_analytics.csv",
    "rack_location_summary": PROCESSED_DIR / "rack_location_summary.csv",
    "restock_recommendations": PROCESSED_DIR / "restock_recommendations.csv",
}

# Pemetaan kolom tanggal pada setiap dataset
DATE_COLUMNS = {
    "transactions": ["tx_date", "order_date"],
    "daily_movement_trend": ["tx_date"],
    "daily_outflow": ["tx_date"],
}

# Fungsi pemanggilan dataset berdasarkan nama
def load_dataset(dataset_name: str) -> pd.DataFrame:
    """Memuat dataset dan menyesuaikan tipe data."""

    # Memastikan nama dataset terdaftar
    if dataset_name not in DATASET_PATHS:
        raise ValueError(
            f"Dataset tidak terdaftar: {dataset_name}"
        )

    # Mengambil lokasi file
    file_path = DATASET_PATHS[dataset_name]

    # Membaca dataset
    df = load_csv(file_path)

    # Konversi kolom tanggal
    for column in DATE_COLUMNS.get(dataset_name, []):
        df[column] = pd.to_datetime(
            df[column],
            format="%Y-%m-%d",
            errors="raise"
        )

    return df

# Fungsi pemanggilan dataset dengan caching
@st.cache_data(ttl=300, show_spinner=False)
def load_dataset_cached(dataset_name: str) -> pd.DataFrame:
    """Memuat dataset menggunakan caching Streamlit."""

    return load_dataset(dataset_name)
