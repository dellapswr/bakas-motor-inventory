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


# ==================================================
# SUMBER DATA DASHBOARD POSTGRESQL
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def load_dashboard_data_cached() -> dict:
    """Memuat dan mengolah satu snapshot PostgreSQL untuk seluruh dashboard.

    Fungsi CSV di atas tetap tersedia untuk pengujian baseline, tetapi
    tidak digunakan sebagai fallback ketika koneksi database gagal.
    """
    from datetime import datetime, timedelta, timezone

    # Mendukung streamlit run dashboard/app.py dan import sebagai package.
    if __package__:
        from .database_loader import load_database_snapshot
        from .analytics_transformer import build_analytics
    else:
        from database_loader import load_database_snapshot
        from analytics_transformer import build_analytics

    snapshot = load_database_snapshot()
    result = build_analytics(snapshot)

    dates = pd.to_datetime(
        snapshot["transactions"]["transaction_date"], errors="raise"
    ).dt.normalize()

    if dates.empty:
        history_start = None
        history_end = None
        history_days = 0
    else:
        history_start = dates.min()
        history_end = dates.max()
        history_days = (history_end - history_start).days + 1

    return {
        "inventory_analytics": result["inventory_analytics"],
        "restock_recommendations": result["restock_recommendations"],
        "metadata": {
            "history_start": history_start,
            "history_end": history_end,
            "history_days": history_days,
            "loaded_at": datetime.now(timezone(timedelta(hours=8))),
        },
    }
