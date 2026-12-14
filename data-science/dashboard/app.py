from decimal import Decimal, ROUND_HALF_UP
from math import isfinite
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# Gunakan package dashboard yang sama seperti script validasi.
BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dashboard.data_loader import load_dashboard_data_cached


# Fungsi format mata uang Rupiah
def format_rupiah(value):
    amount = Decimal(str(value)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    formatted = f"{amount:,.2f}".translate(
        str.maketrans(",.", ".,")
    )

    return f"Rp{formatted.removesuffix(',00')}"


# Fungsi penjumlahan nilai finansial
def sum_money(values):
    return sum(
        (Decimal(str(value)) for value in values),
        Decimal("0.00"),
    )

# Fungsi perhitungan nilai persediaan
def calculate_stock_value(quantities, prices):
    return sum(
        (
            int(quantity) * Decimal(str(price))
            for quantity, price in zip(
                quantities, prices, strict=True
            )
        ),
        Decimal("0.00"),
    )

# Konfigurasi halaman dashboard
st.set_page_config(
    page_title="Bakas Motor Analytics",
    page_icon="🏍️",
    layout="wide"
)

# ==================================================
# HEADER DASHBOARD
# ==================================================

st.html("""
<style>
    .bm-header {
        background: linear-gradient(
            120deg,
            #142B43 0%,
            #203E5A 100%
        );
        border-radius: 18px;
        padding: 32px;
        color: #FFFFFF;
        margin-bottom: 20px;
    }

    .bm-brand {
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 24px;
    }

    .bm-logo {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 52px;
        height: 52px;
        flex-shrink: 0;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.12);
        font-size: 20px;
        font-weight: 700;
        color: #FFFFFF;
    }

    .bm-brand-name {
        font-size: 20px;
        font-weight: 700;
        letter-spacing: 1.5px;
        color: #FFFFFF;
    }

    .bm-brand-subtitle {
        font-size: 11px;
        letter-spacing: 1px;
        color: #CBD5E1;
        margin-top: 3px;
    }

    .bm-header-divider {
        border: none;
        border-top: 1px solid rgba(255, 255, 255, 0.18);
        margin: 0 0 24px;
    }

    .bm-header-title {
        font-size: clamp(26px, 4vw, 36px);
        font-weight: 700;
        line-height: 1.3;
        color: #FFFFFF;
        margin: 0 0 10px;
        padding: 0;
    }

    .bm-header-description {
        font-size: 15px;
        line-height: 1.7;
        color: #E2E8F0;
        max-width: 760px;
        margin: 0 0 20px;
    }

    .bm-data-label {
        display: inline-block;
        padding: 7px 12px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.12);
        color: #E2E8F0;
        font-size: 12px;
        font-weight: 500;
    }

    @media (max-width: 640px) {
        .bm-header {
            padding: 22px;
            border-radius: 14px;
        }

        .bm-brand-name {
            font-size: 17px;
        }

        .bm-header-description {
            font-size: 14px;
        }
    }
</style>

<div class="bm-header">
    <div class="bm-brand">
        <div class="bm-logo" aria-hidden="true">BM</div>

        <div>
            <div class="bm-brand-name">
                BAKAS MOTOR
            </div>

            <div class="bm-brand-subtitle">
                SISTEM MANAJEMEN PERSEDIAAN
            </div>
        </div>
    </div>

    <hr class="bm-header-divider">

    <h1 class="bm-header-title">
        Dashboard Persediaan
    </h1>

    <p class="bm-header-description">
        Pantau kondisi stok, pergerakan barang, dan
        kebutuhan pembelian sparepart bengkel dalam
        satu tempat.
    </p>

    <div class="bm-data-label">
        Mode demonstrasi &middot; Data sintetis &middot; PostgreSQL
    </div>
</div>
""")

st.caption(
    "Informasi untuk membantu pengambilan keputusan "
    "persediaan Bengkel Bakas Motor."
)

# Memuat kedua DataFrame dari satu snapshot PostgreSQL.
# Cache diperbarui saat rerun setelah TTL atau melalui tombol berikut.
if st.button(
    "Perbarui Data",
    key="bm_refresh_data",
    help="Ambil ulang data PostgreSQL tanpa menunggu cache 5 menit."
):
    load_dashboard_data_cached.clear()

try:
    with st.spinner("Memuat data persediaan dari PostgreSQL..."):
        dashboard_data = load_dashboard_data_cached()
except Exception:
    # Jangan tampilkan exception koneksi yang dapat memuat kredensial.
    st.error(
        "Data PostgreSQL belum dapat dimuat. "
        "Periksa konfigurasi dan koneksi, lalu klik Perbarui Data."
    )
    st.caption("Dashboard dihentikan agar tidak menampilkan data yang keliru.")
    st.stop()

inventory_df = dashboard_data["inventory_analytics"]
restock_df = dashboard_data["restock_recommendations"]
metadata = dashboard_data["metadata"]

if metadata["history_days"] > 0:
    st.caption(
        f"Histori transaksi: {metadata['history_start']:%d/%m/%Y} – "
        f"{metadata['history_end']:%d/%m/%Y} "
        f"({metadata['history_days']} hari kalender)."
    )
else:
    st.caption("Histori transaksi belum tersedia; estimasi berbasis histori terbatas.")

st.caption(
    f"Sumber: PostgreSQL | Terakhir berhasil dimuat: "
    f"{metadata['loaded_at']:%d/%m/%Y %H:%M:%S} WITA. "
    "Cache 5 menit (diperbarui saat interaksi/rerun atau secara manual)."
)


# ==================================================
# RINGKASAN PERSEDIAAN
# ==================================================

st.html("""
<style>
    .st-key-bm_kpi_types,
    .st-key-bm_kpi_stock,
    .st-key-bm_kpi_restock,
    .st-key-bm_kpi_safe {
        background-color: #FFFFFF;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    .st-key-bm_kpi_types,
    .st-key-bm_kpi_stock {
        border-bottom: 3px solid #2563EB;
    }

    .st-key-bm_kpi_restock {
        border-bottom: 3px solid #DC2626;
    }

    .st-key-bm_kpi_safe {
        border-bottom: 3px solid #15803D;
    }
</style>
""")

st.subheader("Ringkasan Persediaan")

st.caption(
    "Ketahui jumlah barang dan kondisi stok "
    "bengkel Anda saat ini."
)

# Menghitung indikator persediaan
total_sku = int(
    inventory_df["item_id"].nunique()
)

total_stock = int(
    inventory_df["current_stock"].sum()
)

restock_count = int(
    inventory_df["restock_status"].eq("Perlu Restock").sum()
)

safe_stock_count = int(
    inventory_df["restock_status"].eq("Aman").sum()
)

# Membuat empat kolom KPI
col1, col2, col3, col4 = st.columns(4)

# KPI 1 - Jenis barang
with col1:
    with st.container(
        border=True,
        key="bm_kpi_types"
    ):
        st.markdown(":blue[**📦 Katalog Barang**]")

        st.metric(
            label="Jenis Barang",
            value=total_sku,
            help=(
                "Jumlah jenis sparepart unik "
                "yang terdaftar dalam persediaan."
            )
        )

        st.caption("Jenis sparepart terdaftar.")

# KPI 2 - Total stok
with col2:
    with st.container(
        border=True,
        key="bm_kpi_stock"
    ):
        st.markdown(":blue[**📋 Persediaan**]")

        st.metric(
            label="Total Stok",
            value=f"{total_stock:,}".replace(",", "."),
            help=(
                "Jumlah seluruh unit barang "
                "yang tersedia saat ini."
            )
        )

        st.caption("Total unit barang tersedia.")

# KPI 3 - Barang perlu dibeli
with col3:
    with st.container(
        border=True,
        key="bm_kpi_restock"
    ):
        st.markdown(":red[**⚠️ Perlu Perhatian**]")

        st.metric(
            label="Perlu Dibeli",
            value=restock_count,
            help=(
                "Jumlah jenis barang yang stoknya "
                "telah mencapai atau berada di bawah "
                "batas minimum persediaan."
            )
        )

        st.caption("Mencapai batas minimum stok.")

# KPI 4 - Barang dengan stok aman
with col4:
    with st.container(
        border=True,
        key="bm_kpi_safe"
    ):
        st.markdown(":green[**✓ Kondisi Aman**]")

        st.metric(
            label="Stok Aman",
            value=safe_stock_count,
            help=(
                "Jumlah jenis barang yang memiliki "
                "status persediaan aman."
            )
        )

        st.caption("Jenis barang dengan stok aman.")

# ==================================================
# KONDISI STOK DAN KEBUTUHAN PEMBELIAN
# ==================================================

st.divider()

st.subheader("Kondisi Stok dan Kebutuhan Pembelian")

st.caption(
    "Ketahui kondisi persediaan dan tentukan "
    "barang yang perlu mendapatkan perhatian."
)

# Menghitung persentase kondisi persediaan
safe_percentage = (
    safe_stock_count / total_sku * 100
    if total_sku > 0 else 0
)

restock_percentage = (
    restock_count / total_sku * 100
    if total_sku > 0 else 0
)

# Mengambil barang yang membutuhkan restock
purchase_df = restock_df[
    restock_df["restock_status"].eq("Perlu Restock")
].copy()

# Menghitung kebutuhan pembelian
total_purchase_qty = int(
    purchase_df["recommended_order_qty"].sum()
)

total_purchase_cost = sum_money(
    purchase_df["estimated_restock_cost"]
)

# Menghitung jumlah barang berdasarkan urgensi
critical_count = int(
    purchase_df["urgency_level"]
    .eq("Kritis - Perlu Evaluasi Segera")
    .sum()
)

high_priority_count = int(
    purchase_df["urgency_level"]
    .eq("Prioritas Tinggi - Perlu Restock")
    .sum()
)

minimum_stock_count = int(
    purchase_df["urgency_level"]
    .eq("Perlu Restock - Batas Minimum")
    .sum()
)

# Menghitung jumlah pembelian berdasarkan satuan
purchase_unit_summary = (
    purchase_df
    .groupby("unit")["recommended_order_qty"]
    .sum()
)

purchase_unit_text = " · ".join(
    f"{int(qty):,} {unit}".replace(",", ".")
    for unit, qty in purchase_unit_summary.items()
)

# ==================================================
# STYLING KARTU ANALITIK KONDISI STOK
# ==================================================

st.html("""
<style>
    .st-key-bm_stock_condition,
    .st-key-bm_purchase_summary {
        background-color: #FFFFFF;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    .bm-stock-progress {
        display: flex;
        height: 16px;
        width: 100%;
        border-radius: 20px;
        overflow: hidden;
        background-color: #E2E8F0;
        margin: 8px 0;
    }

    .bm-stock-safe {
        background-color: #15803D;
    }

    .bm-stock-restock {
        background-color: #DC2626;
    }

    .bm-status-list {
        display: flex;
        flex-direction: column;
        gap: 14px;
        margin: 8px 0;
    }

    .bm-status-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 0.9rem;
        line-height: 1.5;
    }

    .bm-status-label {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 600;
    }

    .bm-status-dot {
        display: inline-block;
        width: 9px;
        height: 9px;
        flex-shrink: 0;
        border-radius: 50%;
        background-color: currentColor;
    }

    .bm-status-value {
        font-weight: 600;
        white-space: nowrap;
    }

    .bm-status-safe {
        color: #15803D;
    }

    .bm-status-critical {
        color: #B91C1C;
    }

    .bm-status-high {
        color: #C2410C;
    }

    .bm-status-minimum {
        color: #A16207;
    }

    .bm-restock-percentage-label {
        font-size: 0.85rem;
        color: #475569;
        margin-bottom: 4px;
    }

    .bm-restock-percentage-value {
        font-size: 1.75rem;
        font-weight: 600;
        line-height: 1.4;
        color: #B91C1C;
    }
</style>
""")


# ==================================================
# LAYOUT KARTU ANALITIK
# ==================================================

condition_col, purchase_col = st.columns(
    2,
    gap="small",
    vertical_alignment="top"
)


# ==================================================
# KARTU KONDISI STOK BENGKEL
# ==================================================

with condition_col:

    with st.container(
        border=True,
        key="bm_stock_condition",
        height="stretch"
    ):

        st.markdown("**📊 Kondisi Stok Bengkel**")

        # Format persentase stok aman
        safe_percentage_text = (
            f"{safe_percentage:.2f}%".replace(".", ",")
            if total_sku > 0 else "—"
        )

        st.metric(
            label="Persentase Stok Aman",
            value=safe_percentage_text,
            help=(
                "Persentase jenis barang dengan stok aman "
                "dibandingkan seluruh jenis barang."
            )
        )

        if total_sku > 0:

            # Visualisasi proporsi kondisi stok
            st.html(f"""
                <div class="bm-stock-progress"
                     aria-hidden="true">

                    <div class="bm-stock-safe"
                         style="width: {safe_percentage:.4f}%;">
                    </div>

                    <div class="bm-stock-restock"
                         style="width: {restock_percentage:.4f}%;">
                    </div>

                </div>
            """)

            # Ringkasan jumlah barang berdasarkan kondisi stok
            st.html(f"""
                <div class="bm-status-list">

                    <div class="bm-status-row bm-status-safe">

                        <span class="bm-status-label">
                            <span class="bm-status-dot"
                                  aria-hidden="true"></span>
                            Stok aman
                        </span>

                        <span class="bm-status-value">
                            {safe_stock_count} barang
                        </span>

                    </div>

                    <div class="bm-status-row bm-status-critical">

                        <span class="bm-status-label">
                            <span class="bm-status-dot"
                                  aria-hidden="true"></span>
                            Perlu dibeli
                        </span>

                        <span class="bm-status-value">
                            {restock_count} barang
                        </span>

                    </div>

                </div>
            """)

            st.divider()

            # Persentase barang yang membutuhkan pembelian
            restock_percentage_text = (
                f"{restock_percentage:.2f}%"
                .replace(".", ",")
            )

            st.html(f"""
                <div class="bm-restock-percentage-label">
                    Persentase barang perlu dibeli
                </div>

                <div class="bm-restock-percentage-value">
                    {restock_percentage_text}
                </div>
            """)

            st.caption(
                "Persentase dihitung berdasarkan jumlah "
                "jenis barang, bukan jumlah unit stok."
            )

        else:

            st.info("Belum ada data persediaan.")

# ==================================================
# KARTU KEBUTUHAN PEMBELIAN BARANG
# ==================================================

with purchase_col:

    with st.container(
        border=True,
        key="bm_purchase_summary",
        height="stretch"
    ):

        st.markdown("**🛒 Kebutuhan Pembelian Barang**")

        # Total jumlah barang yang disarankan untuk dibeli
        st.metric(
            label="Jumlah Pembelian Disarankan",
            value=(
                f"{total_purchase_qty:,}".replace(",", ".")
                + " unit"
            ),
            help=(
                "Total jumlah barang yang disarankan "
                "untuk dibeli berdasarkan aturan persediaan."
            )
        )

        # Rincian pembelian berdasarkan satuan
        if purchase_unit_text:

            st.caption(purchase_unit_text)

        # Estimasi modal pembelian
        st.metric(
            label="Estimasi Modal Pembelian",
            value=format_rupiah(total_purchase_cost),
            help=(
                "Estimasi total biaya pembelian "
                "berdasarkan harga modal barang."
            )
        )

        st.divider()

        # Ringkasan barang berdasarkan tingkat urgensi
        st.html(f"""
            <div class="bm-status-list">

                <div class="bm-status-row bm-status-critical">

                    <span class="bm-status-label">
                        <span class="bm-status-dot"
                              aria-hidden="true"></span>
                        Periksa Segera
                    </span>

                    <span class="bm-status-value">
                        {critical_count} barang
                    </span>

                </div>

                <div class="bm-status-row bm-status-high">

                    <span class="bm-status-label">
                        <span class="bm-status-dot"
                              aria-hidden="true"></span>
                        Prioritas Tinggi
                    </span>

                    <span class="bm-status-value">
                        {high_priority_count} barang
                    </span>

                </div>

                <div class="bm-status-row bm-status-minimum">

                    <span class="bm-status-label">
                        <span class="bm-status-dot"
                              aria-hidden="true"></span>
                        Batas Minimum
                    </span>

                    <span class="bm-status-value">
                        {minimum_stock_count} barang
                    </span>

                </div>

            </div>
        """)

        st.caption(
            "Periksa Segera: stok nol; Prioritas Tinggi: stok di bawah minimum; "
            "Batas Minimum: stok tepat pada minimum (selain stok nol)."
        )

# ==================================================
# DAFTAR PRIORITAS PEMBELIAN BARANG
# ==================================================

st.divider()

st.subheader("Daftar Prioritas Pembelian Barang")

st.caption(
    "Daftar barang yang mencapai atau berada di bawah "
    "batas minimum persediaan, diurutkan berdasarkan "
    "tingkat prioritas pembelian."
)

# Mapping istilah agar mudah dipahami pengguna
urgency_labels = {
    "Kritis - Perlu Evaluasi Segera": "Periksa Segera",
    "Prioritas Tinggi - Perlu Restock": "Prioritas Tinggi",
    "Perlu Restock - Batas Minimum": "Batas Minimum"
}

# Membuat salinan data untuk kebutuhan tampilan
priority_df = purchase_df.copy()

# Menambahkan label prioritas untuk dashboard
priority_df["purchase_priority"] = (
    priority_df["urgency_level"]
    .map(urgency_labels)
    .fillna("Belum Diklasifikasikan")
)

# Urutan prioritas mengikuti hasil analytics transformer.
priority_df = priority_df.reset_index(drop=True)

# Memeriksa ketersediaan data pembelian
if priority_df.empty:

    st.success(
        "Tidak ada barang yang membutuhkan "
        "pembelian berdasarkan aturan persediaan."
    )

else:

    st.markdown(
        f"**{len(priority_df)} jenis barang "
        "membutuhkan perhatian.**"
    )

    # Menentukan kolom yang ditampilkan
    priority_columns = [
        "item_id",
        "item_name",
        "category",
        "purchase_priority",
        "current_stock",
        "min_stock_threshold",
        "stock_gap",
        "estimated_demand_7d",
        "target_stock",
        "estimated_days_left",
        "recommended_order_qty",
        "unit",
        "estimated_restock_cost"
    ]

    # Menampilkan tabel prioritas pembelian
    st.dataframe(
        priority_df[priority_columns],
        hide_index=True,
        height=430,
        column_config={
            "item_id": st.column_config.TextColumn(
                "ID Barang"
            ),
            "item_name": st.column_config.TextColumn(
                "Nama Barang",
                width="large"
            ),
            "category": st.column_config.TextColumn(
                "Kategori"
            ),
            "purchase_priority": st.column_config.TextColumn(
                "Prioritas Pembelian"
            ),
            "current_stock": st.column_config.NumberColumn(
                "Stok Saat Ini",
                format="%d"
            ),
            "min_stock_threshold": st.column_config.NumberColumn(
                "Batas Minimum",
                format="%d"
            ),
            "stock_gap": st.column_config.NumberColumn(
                "Kekurangan ke Minimum",
                format="%d"
            ),
            "estimated_demand_7d": st.column_config.NumberColumn(
                "Estimasi Kebutuhan 7 Hari",
                format="%d"
            ),
            "target_stock": st.column_config.NumberColumn(
                "Target Stok",
                format="%d"
            ),
            "estimated_days_left": st.column_config.NumberColumn(
                "Estimasi Sisa Hari",
                format="%.1f"
            ),
            "recommended_order_qty": st.column_config.NumberColumn(
                "Disarankan Beli",
                format="%d"
            ),
            "unit": st.column_config.TextColumn(
                "Satuan"
            ),
            "estimated_restock_cost": st.column_config.NumberColumn(
                "Estimasi Modal (Rp)",
                format="localized"
            )
        }
    )

    st.caption(
        "Urutan awal tabel mengikuti tingkat urgensi, "
        "estimasi stok bertahan (terpendek dahulu), "
        "dan kekurangan stok ke batas minimum (terbesar dahulu)."
    )

    # ==============================================
    # DETAIL REKOMENDASI PEMBELIAN
    # ==============================================

    # Styling kartu detail rekomendasi
    st.html("""
    <style>
        .st-key-bm_purchase_detail {
            background-color: #FFFFFF;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }

        .st-key-bm_detail_stock,
        .st-key-bm_detail_purchase {
            background-color: #F8FAFC;
            border-radius: 10px;
        }

        .bm-detail-priority {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 6px 12px;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 600;
            line-height: 1.5;
        }

        .bm-detail-priority-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: currentColor;
            flex-shrink: 0;
        }

        .bm-detail-critical {
            background-color: #FEE2E2;
            color: #B91C1C;
        }

        .bm-detail-high {
            background-color: #FFEDD5;
            color: #C2410C;
        }

        .bm-detail-minimum {
            background-color: #FEF3C7;
            color: #A16207;
        }

        .bm-detail-unknown {
            background-color: #E2E8F0;
            color: #475569;
        }

        .bm-detail-progress {
            width: 100%;
            height: 12px;
            border-radius: 20px;
            background-color: #E2E8F0;
            overflow: hidden;
            margin: 4px 0;
        }

        .bm-detail-progress-fill {
            height: 100%;
            border-radius: 20px;
            background-color: #DC2626;
        }
    </style>
    """)

    with st.container(
        border=True,
        key="bm_purchase_detail"
    ):

        st.markdown("**Detail Rekomendasi Pembelian**")

        # Membuat pilihan barang dengan identitas unik
        item_options = {
            f"{row.item_id} — {row.item_name}": row.item_id
            for row in priority_df.itertuples(index=False)
        }

        # Pilihan sebelumnya mungkin tidak lagi perlu restock setelah refresh.
        if st.session_state.get("bm_selected_purchase_item") not in item_options:
            st.session_state.pop("bm_selected_purchase_item", None)

        selected_item = st.selectbox(
            "Pilih barang untuk melihat detail rekomendasi",
            options=list(item_options.keys()),
            key="bm_selected_purchase_item"
        )

        selected_item_id = item_options[selected_item]

        # Mengambil detail barang yang dipilih
        selected_row = priority_df.loc[
            priority_df["item_id"].eq(selected_item_id)
        ].iloc[0]

        # ==========================================
        # PERSIAPAN DATA DETAIL BARANG
        # ==========================================

        selected_priority = selected_row["purchase_priority"]

        selected_stock = int(
            selected_row["current_stock"]
        )

        selected_minimum = int(
            selected_row["min_stock_threshold"]
        )

        selected_target = int(selected_row["target_stock"])
        selected_gap = int(selected_row["stock_gap"])
        selected_demand = selected_row["estimated_demand_7d"]
        demand_text = (
            "Tidak tersedia (belum ada histori)"
            if pd.isna(selected_demand)
            else f"{int(selected_demand)} {selected_row['unit']}"
        )

        selected_order_qty = int(
            selected_row["recommended_order_qty"]
        )

        selected_unit = selected_row["unit"]

        selected_cost_price = selected_row["cost_price"]

        selected_total_cost = selected_row[
            "estimated_restock_cost"
        ]

        raw_days_left = selected_row["estimated_days_left"]
        selected_days_left = (
            float(raw_days_left) if pd.notna(raw_days_left) else float("nan")
        )

        # Menghitung persentase stok terhadap target berbasis aturan.
        target_valid = selected_target > 0

        if target_valid:

            stock_target_percentage = (
                selected_stock / selected_target * 100
            )

            # Membatasi lebar progress bar antara 0-100%
            stock_progress_width = min(
                max(stock_target_percentage, 0),
                100
            )

            stock_target_text = (
                f"{stock_target_percentage:.1f}%"
                .replace(".", ",")
            )

        else:

            stock_progress_width = 0
            stock_target_text = "Tidak tersedia"

        target_text = f"{selected_target:,}".replace(",", ".")

        # Format estimasi stok bertahan
        if (
            isfinite(selected_days_left)
            and selected_days_left >= 0
        ):

            days_left_text = (
                f"{selected_days_left:.1f}"
                .replace(".", ",")
                + " hari"
            )

        else:

            days_left_text = "Tidak tersedia"

        # ==========================================
        # LABEL PRIORITAS PEMBELIAN
        # ==========================================

        priority_styles = {
            "Periksa Segera": (
                "bm-detail-critical",
                "Periksa Segera"
            ),
            "Prioritas Tinggi": (
                "bm-detail-high",
                "Prioritas Tinggi"
            ),
            "Batas Minimum": (
                "bm-detail-minimum",
                "Batas Minimum"
            )
        }

        priority_class, priority_text = (
            priority_styles.get(
                selected_priority,
                (
                    "bm-detail-unknown",
                    "Belum Diklasifikasikan"
                )
            )
        )

        st.html(f"""
            <div class="bm-detail-priority {priority_class}">
                <span class="bm-detail-priority-dot"
                      aria-hidden="true"></span>
                {priority_text}
            </div>
        """)

        # ==========================================
        # IDENTITAS BARANG
        # ==========================================

        st.markdown(
            f"### {selected_row['item_name']}"
        )

        st.caption(
            f"ID: {selected_row['item_id']} | "
            f"Kategori: {selected_row['category']} | "
            f"Satuan: {selected_unit}"
        )

        st.divider()

        # ==========================================
        # LAYOUT KARTU DETAIL
        # ==========================================

        detail_col1, detail_col2 = st.columns(
            2,
            gap="small",
            vertical_alignment="top"
        )

        # ==========================================
        # KARTU KONDISI PERSEDIAAN
        # ==========================================

        with detail_col1:

            with st.container(
                border=True,
                key="bm_detail_stock",
                height="stretch"
            ):

                st.markdown(
                    "**📦 Kondisi Persediaan**"
                )

                st.caption("Stok saat ini")

                st.markdown(
                    f"### :red[{selected_stock} "
                    f"{selected_unit}]"
                )

                # Visualisasi persentase terhadap target stok
                if target_valid:

                    st.html(f"""
                        <div class="bm-detail-progress"
                             aria-hidden="true">

                            <div class="bm-detail-progress-fill"
                                 style="width:
                                 {stock_progress_width:.4f}%;">
                            </div>

                        </div>
                    """)

                    st.caption(
                        f"{stock_target_text} "
                        "dari target stok berbasis aturan"
                    )

                else:

                    st.caption(
                        "Persentase terhadap target tidak tersedia "
                        "karena target stok bernilai nol."
                    )

                st.divider()

                st.write(
                    f"Batas minimum: "
                    f"**{selected_minimum} "
                    f"{selected_unit}**"
                )

                st.write(
                    f"Kekurangan ke batas minimum: "
                    f"**{selected_gap} {selected_unit}**"
                )

                st.write(
                    f"Estimasi kebutuhan 7 hari: **{demand_text}**"
                )

                st.write(
                    f"Target stok: **{target_text} {selected_unit}**"
                )

                st.caption(
                    "Target = batas minimum + estimasi kebutuhan 7 hari. "
                    "Jika histori kosong, target hanya memakai batas minimum."
                )

                st.write(
                    f"Estimasi stok bertahan: "
                    f"**{days_left_text}**"
                )

        # ==========================================
        # KARTU REKOMENDASI PEMBELIAN
        # ==========================================

        with detail_col2:

            with st.container(
                border=True,
                key="bm_detail_purchase",
                height="stretch"
            ):

                st.markdown(
                    "**🛒 Rekomendasi Pembelian**"
                )

                st.caption("Jumlah disarankan")

                st.markdown(
                    f"### :blue[{selected_order_qty} "
                    f"{selected_unit}]"
                )

                st.caption(
                    "Untuk stok yang mencapai atau di bawah minimum: "
                    "jumlah beli = selisih target dan stok saat ini (minimal 0)."
                )

                st.divider()

                st.caption("Harga modal per satuan")

                st.markdown(
                    f"**{format_rupiah(selected_cost_price)}**"
                )

                st.caption("Estimasi total modal")

                st.markdown(
                    f"### {format_rupiah(selected_total_cost)}"
                )

        # ==========================================
        # ALASAN REKOMENDASI PEMBELIAN
        # ==========================================

        st.divider()

        st.markdown(
            "**Alasan Rekomendasi Pembelian**"
        )

        note = selected_row.get("recommendation_note")
        if pd.notna(note) and str(note).strip():
            st.info(str(note))
        else:
            st.info(
                "Barang mencapai atau berada di bawah batas minimum. "
                "Evaluasi pembelian berdasarkan target stok dan histori yang tersedia."
            )

        if selected_order_qty == 0:
            st.caption(
                "Barang tetap memerlukan evaluasi meskipun jumlah beli hasil aturan nol."
            )

        st.caption(
            "Rekomendasi menggunakan aturan persediaan "
            "dan rata-rata pengeluaran harian selama histori yang tersedia. "
            "Estimasi kebutuhan 7 hari dibulatkan ke atas; bukan hasil "
            "prediksi Machine Learning."
        )

# ==================================================
# KPI FINANSIAL PERSEDIAAN
# ==================================================

st.divider()
st.subheader("Ringkasan Finansial Persediaan")

st.caption(
    "Ketahui nilai modal persediaan, potensi nilai jual, "
    "dan kebutuhan biaya pembelian barang."
)


# Menghitung total nilai modal persediaan
inventory_cost_value = calculate_stock_value(
    inventory_df["current_stock"],
    inventory_df["cost_price"],
)

# Menghitung total potensi nilai jual persediaan
inventory_retail_value = calculate_stock_value(
    inventory_df["current_stock"],
    inventory_df["selling_price"],
)

# Menghitung potensi laba kotor persediaan
potential_gross_profit = (
    inventory_retail_value - inventory_cost_value
)

# Menghitung estimasi biaya restock
estimated_restock_cost = sum_money(
    restock_df["estimated_restock_cost"]
)

# ==================================================
# STYLING KARTU FINANSIAL
# ==================================================

st.html("""
<style>
    .st-key-bm_financial_cost,
    .st-key-bm_financial_retail,
    .st-key-bm_financial_profit,
    .st-key-bm_financial_restock {
        background-color: #FFFFFF;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    .st-key-bm_financial_cost,
    .st-key-bm_financial_retail {
        border-bottom: 3px solid #2563EB;
    }

    .st-key-bm_financial_profit {
        border-bottom: 3px solid #15803D;
    }

    .st-key-bm_financial_restock {
        border-bottom: 3px solid #D97706;
    }
</style>
""")

# ==================================================
# KARTU KPI FINANSIAL BARIS PERTAMA
# ==================================================

financial_col1, financial_col2 = st.columns(2)

# KPI 1 - Nilai modal persediaan
with financial_col1:

    with st.container(
        border=True,
        key="bm_financial_cost"
    ):

        st.markdown(
            ":blue[**💼 Modal Persediaan**]"
        )

        st.metric(
            label="Total Nilai Modal Persediaan",
            value=format_rupiah(inventory_cost_value),
            help=(
                "Total nilai modal yang tertanam pada "
                "seluruh stok persediaan saat ini."
            )
        )

        st.caption(
            "Nilai modal yang tertanam dalam stok saat ini."
        )

# KPI 2 - Potensi nilai jual
with financial_col2:

    with st.container(
        border=True,
        key="bm_financial_retail"
    ):

        st.markdown(
            ":blue[**📈 Nilai Penjualan**]"
        )

        st.metric(
            label="Total Potensi Nilai Jual",
            value=format_rupiah(inventory_retail_value),
            help=(
                "Estimasi nilai penjualan apabila seluruh "
                "stok terjual sesuai harga jual yang tercatat."
            )
        )

        st.caption(
            "Estimasi nilai jual seluruh stok tersedia."
        )

# ==================================================
# KARTU KPI FINANSIAL BARIS KEDUA
# ==================================================

financial_col3, financial_col4 = st.columns(2)

# KPI 3 - Potensi laba kotor
with financial_col3:

    with st.container(
        border=True,
        key="bm_financial_profit"
    ):

        st.markdown(
            ":green[**💰 Potensi Keuntungan**]"
        )

        st.metric(
            label="Potensi Laba Kotor",
            value=format_rupiah(potential_gross_profit),
            help=(
                "Selisih antara potensi nilai jual dan "
                "total nilai modal persediaan. "
                "Bukan laba yang sudah terealisasi."
            )
        )

        st.caption(
            "Potensi keuntungan, belum terealisasi."
        )

# KPI 4 - Estimasi biaya restock
with financial_col4:

    with st.container(
        border=True,
        key="bm_financial_restock"
    ):

        st.markdown(
            ":orange[**🛒 Rencana Pembelian**]"
        )

        st.metric(
            label="Estimasi Biaya Restock",
            value=format_rupiah(estimated_restock_cost),
            help=(
                "Estimasi kebutuhan modal untuk memenuhi "
                "rekomendasi restock berbasis aturan persediaan."
            )
        )

        st.caption(
            "Estimasi modal untuk pembelian barang."
        )

# Informasi tambahan mengenai KPI finansial
st.caption(
    "Catatan: Nilai finansial merupakan estimasi berdasarkan "
    "dataset sintetis, bukan laporan keuangan aktual bengkel. "
    "Potensi laba kotor bukan laba bersih maupun laba terealisasi."
)


# ==================================================
# EKSPLORASI DATA PERSEDIAAN
# ==================================================

st.divider()

st.subheader("Eksplorasi Data Persediaan")

st.caption(
    "Cari dan pantau kondisi persediaan sparepart "
    "berdasarkan kategori, satuan, kondisi stok, "
    "dan pergerakan barang."
)

# ==================================================
# STYLING INVENTORY EXPLORER
# ==================================================

st.html("""
<style>
    .st-key-bm_inventory_explorer {
        background-color: #FFFFFF;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
</style>
""")

# ==================================================
# PERSIAPAN DATA PERSEDIAAN
# ==================================================

# Membuat salinan dataset agar filter tidak
# memengaruhi data utama dashboard
inventory_explorer_df = inventory_df.copy()

# Mapping kondisi stok untuk tampilan dashboard
inventory_status_labels = {
    "Aman": "Aman",
    "Perlu Restock": "Perlu Dibeli"
}

# Mapping kategori pergerakan barang
inventory_movement_labels = {
    "Fast-Moving": "Pergerakan Cepat",
    "Slow-Moving": "Pergerakan Lambat"
}

# Mengubah istilah teknis menjadi istilah
# yang lebih mudah dipahami pengguna
inventory_explorer_df["restock_status"] = (
    inventory_explorer_df["restock_status"]
    .replace(inventory_status_labels)
)

inventory_explorer_df["movement_category"] = (
    inventory_explorer_df["movement_category"]
    .replace(inventory_movement_labels)
)

# Mengurutkan data berdasarkan ID barang
inventory_explorer_df = (
    inventory_explorer_df
    .sort_values("item_id", key=pd.to_numeric)
    .reset_index(drop=True)
)

# ==================================================
# MENYIAPKAN PILIHAN FILTER
# ==================================================

category_options = sorted(
    inventory_explorer_df["category"]
    .dropna()
    .unique()
    .tolist()
)

unit_options = sorted(
    inventory_explorer_df["unit"]
    .dropna()
    .unique()
    .tolist()
)

stock_status_options = sorted(
    inventory_explorer_df["restock_status"]
    .dropna()
    .unique()
    .tolist()
)

movement_options = sorted(
    inventory_explorer_df["movement_category"]
    .dropna()
    .unique()
    .tolist()
)

# Hapus pilihan yang tidak lagi tersedia setelah data diperbarui.
for filter_key, options in (
    ("bm_inventory_category", category_options),
    ("bm_inventory_unit", unit_options),
    ("bm_inventory_status", stock_status_options),
    ("bm_inventory_movement", movement_options),
):
    if filter_key in st.session_state:
        previous = st.session_state[filter_key]
        valid = [value for value in previous if value in options]
        if previous != valid:
            st.session_state[filter_key] = valid

# ==================================================
# FUNGSI RESET FILTER
# ==================================================

def reset_inventory_filters():

    st.session_state["bm_inventory_search"] = ""

    st.session_state["bm_inventory_category"] = []

    st.session_state["bm_inventory_unit"] = []

    st.session_state["bm_inventory_status"] = []

    st.session_state["bm_inventory_movement"] = []


# ==================================================
# CONTAINER EKSPLORASI PERSEDIAAN
# ==================================================

with st.container(
    border=True,
    key="bm_inventory_explorer"
):

    st.markdown(
        "**🔎 Pencarian dan Filter Persediaan**"
    )

    st.caption(
        "Gunakan pencarian atau pilih satu maupun "
        "beberapa filter untuk menemukan barang."
    )

    # ==============================================
    # PENCARIAN DAN TOMBOL RESET
    # ==============================================

    search_col, reset_col = st.columns(
        [4, 1],
        gap="small",
        vertical_alignment="bottom"
    )

    with search_col:

        search_query = st.text_input(
            "Cari barang",
            placeholder=(
                "Masukkan ID atau nama barang..."
            ),
            key="bm_inventory_search"
        )

    with reset_col:

        st.button(
            "Reset Filter",
            key="bm_inventory_reset",
            on_click=reset_inventory_filters,
            help=(
                "Menghapus pencarian dan seluruh "
                "filter persediaan."
            )
        )

    # ==============================================
    # FILTER KATEGORI DAN SATUAN
    # ==============================================

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:

        selected_categories = st.multiselect(
            "Kategori Barang",
            options=category_options,
            placeholder="Semua kategori",
            key="bm_inventory_category"
        )

    with filter_col2:

        selected_units = st.multiselect(
            "Satuan Barang",
            options=unit_options,
            placeholder="Semua satuan",
            key="bm_inventory_unit"
        )

    # ==============================================
    # FILTER KONDISI DAN PERGERAKAN BARANG
    # ==============================================

    filter_col3, filter_col4 = st.columns(2)

    with filter_col3:

        selected_statuses = st.multiselect(
            "Kondisi Stok",
            options=stock_status_options,
            placeholder="Semua kondisi stok",
            key="bm_inventory_status"
        )

    with filter_col4:

        selected_movements = st.multiselect(
            "Pergerakan Barang",
            options=movement_options,
            placeholder="Semua pergerakan barang",
            key="bm_inventory_movement"
        )

    # ==============================================
    # PENERAPAN PENCARIAN DAN FILTER
    # ==============================================

    filtered_inventory_df = (
        inventory_explorer_df.copy()
    )

    # Menghapus spasi tambahan pada pencarian
    search_query = search_query.strip()

    # Pencarian berdasarkan ID atau nama barang
    if search_query:

        search_mask = (
            filtered_inventory_df["item_id"]
            .astype(str)
            .str.contains(
                search_query,
                case=False,
                regex=False,
                na=False
            )
            |
            filtered_inventory_df["item_name"]
            .astype(str)
            .str.contains(
                search_query,
                case=False,
                regex=False,
                na=False
            )
        )

        filtered_inventory_df = (
            filtered_inventory_df.loc[search_mask]
        )

    # Filter kategori barang
    if selected_categories:

        filtered_inventory_df = (
            filtered_inventory_df[
                filtered_inventory_df["category"]
                .isin(selected_categories)
            ]
        )

    # Filter satuan barang
    if selected_units:

        filtered_inventory_df = (
            filtered_inventory_df[
                filtered_inventory_df["unit"]
                .isin(selected_units)
            ]
        )

    # Filter kondisi stok
    if selected_statuses:

        filtered_inventory_df = (
            filtered_inventory_df[
                filtered_inventory_df["restock_status"]
                .isin(selected_statuses)
            ]
        )

    # Filter kategori pergerakan barang
    if selected_movements:

        filtered_inventory_df = (
            filtered_inventory_df[
                filtered_inventory_df["movement_category"]
                .isin(selected_movements)
            ]
        )

    # Merapikan indeks hasil filter
    filtered_inventory_df = (
        filtered_inventory_df
        .reset_index(drop=True)
    )

    # ==============================================
    # INFORMASI HASIL PENCARIAN
    # ==============================================

    st.divider()

    total_inventory_items = len(
        inventory_explorer_df
    )

    filtered_inventory_count = len(
        filtered_inventory_df
    )

    st.markdown(
        f"**Menampilkan {filtered_inventory_count} "
        f"dari {total_inventory_items} jenis barang.**"
    )

    # Memeriksa apakah terdapat filter aktif
    has_active_filters = bool(
        search_query
        or selected_categories
        or selected_units
        or selected_statuses
        or selected_movements
    )

    if has_active_filters:

        st.caption(
            "Data ditampilkan berdasarkan "
            "pencarian dan filter yang aktif."
        )

    else:

        st.caption(
            "Seluruh jenis barang dalam "
            "persediaan sedang ditampilkan."
        )

    # ==============================================
    # MENENTUKAN KOLOM TABEL
    # ==============================================

    inventory_table_columns = [
        "item_id",
        "item_name",
        "category",
        "current_stock",
        "min_stock_threshold",
        "unit",
        "movement_category",
        "restock_status"
    ]

    # ==============================================
    # MENAMPILKAN TABEL PERSEDIAAN
    # ==============================================

    if filtered_inventory_df.empty:

        st.warning(
            "Tidak ada barang yang sesuai dengan "
            "pencarian atau filter yang dipilih. "
            "Silakan sesuaikan pencarian atau "
            "gunakan tombol Reset Filter."
        )

    else:

        # Tinggi tabel mengikuti jumlah hasil filter.
        # Satu baris tambahan untuk header dan 3 px untuk border.
        inventory_row_height = 35
        inventory_table_height = min(
            420,
            (filtered_inventory_count + 1) * inventory_row_height + 3
        )

        # Styling hanya untuk tampilan kolom kondisi stok.
        inventory_status_styles = {
            "Aman": "color: #166534; background-color: #DCFCE7;",
            "Perlu Dibeli": "color: #B91C1C; background-color: #FEE2E2;"
        }

        styled_inventory_table = (
            filtered_inventory_df[inventory_table_columns]
            .style.map(
                lambda status: inventory_status_styles.get(status, ""),
                subset=["restock_status"]
            )
        )

        st.dataframe(
            styled_inventory_table,
            hide_index=True,
            height=inventory_table_height,
            row_height=inventory_row_height,
            width="stretch",
            column_config={

                "item_id":
                    st.column_config.TextColumn(
                        "ID Barang"
                    ),

                "item_name":
                    st.column_config.TextColumn(
                        "Nama Barang",
                        width="large"
                    ),

                "category":
                    st.column_config.TextColumn(
                        "Kategori"
                    ),

                "current_stock":
                    st.column_config.NumberColumn(
                        "Stok Saat Ini",
                        format="%d"
                    ),

                "min_stock_threshold":
                    st.column_config.NumberColumn(
                        "Batas Minimum",
                        format="%d"
                    ),

                "unit":
                    st.column_config.TextColumn(
                        "Satuan"
                    ),

                "movement_category":
                    st.column_config.TextColumn(
                        "Pergerakan Barang"
                    ),

                "restock_status":
                    st.column_config.TextColumn(
                        "Kondisi Stok"
                    )
            }
        )

    # ==============================================
    # INFORMASI TAMBAHAN
    # ==============================================

    st.caption(
        "Pergerakan Cepat (Fast-Moving) dan "
        "Pergerakan Lambat (Slow-Moving) merupakan "
        "hasil klasifikasi berdasarkan total pengeluaran selama histori. "
        "Pergerakan Cepat: total OUT positif dan mencapai atau melebihi median; "
        "Pergerakan Lambat: selain itu."
    )

    st.caption(
        "Pencarian dan filter pada bagian ini hanya "
        "memengaruhi tabel persediaan, bukan ringkasan "
        "utama maupun rekomendasi pembelian barang."
    )
