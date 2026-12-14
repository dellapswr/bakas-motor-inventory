"""
Generator Dataset Sintetis Bakas Motor
Capstone Asah 2026 - Tim A26-CS209

Catatan:
- Seluruh data yang dihasilkan adalah data SINTETIS/DUMMY.
- Data bukan catatan transaksi aktual Bakas Motor.
- Jumlah katalog: 104 SKU (52 nama produk dasar awal + 52 tambahan).
- Empat kategori utama mengikuti informasi wawancara owner.
- Harga, kapasitas stok, rak, dan frekuensi transaksi adalah asumsi simulasi.
"""

import os
import random
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd


# ============================================================
# 1. PENGATURAN DASAR
# ============================================================

SEED = 42
START_DATE = date(2026, 9, 25)
SIMULATION_DAYS = 60

random.seed(SEED)
np.random.seed(SEED)

OUTPUT_DIR = "data/synthetic"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# 2. KONFIGURASI KATALOG BARANG
# ============================================================
# Rentang harga dan kapasitas stok merupakan asumsi sintetis.
# Demand profile hanya dipakai untuk membangkitkan data transaksi.
# Klasifikasi fast/medium/slow akan dihitung dari hasil transaksi,
# bukan diambil langsung dari demand_profile.

categories_config = {
    "Oli Mesin": {
        "racks": ["Rak A1", "Rak A2"],
        "unit": "Botol",
        "price_range": (35000, 115000),
        "normal_cap_range": (16, 28),
        "demand_profile": "high",
        "items": [
            "Oli Mesin Matic 10W-30 0.8L",
            "Oli Mesin Matic 10W-40 0.8L",
            "Oli Mesin Sport 10W-40 1L",
            "Oli Mesin Sport 20W-50 1L",
            "Oli Mesin Full Synthetic 1L",
            "Oli Mesin Semi Synthetic 0.8L",
            "Oli Mesin MPX1 0.8L",
            "Oli Mesin MPX2 0.8L",
            "Oli Mesin Yamalube Matic 0.8L",
            "Oli Mesin Yamalube Sport 1L",
            "Oli Mesin Ecstar 0.8L",
            "Oli Mesin Gardan Matic 120ml",
            "Oli Mesin Gardan Matic 140ml",
            "Oli Mesin Matic 10W-30 1L",
            "Oli Mesin Matic 10W-40 1L",
            "Oli Mesin Matic 20W-40 0.8L",
            "Oli Mesin Matic 20W-50 0.8L",
            "Oli Mesin Bebek 10W-30 0.8L",
            "Oli Mesin Bebek 20W-40 0.8L",
            "Oli Mesin Sport 10W-30 1L",
            "Oli Mesin Sport 15W-50 1L",
            "Oli Mesin Synthetic 5W-30 1L",
            "Oli Mesin Synthetic 10W-40 1L",
            "Oli Mesin Mineral 20W-50 1L",
            "Oli Mesin Premium Matic 0.8L",
            "Oli Mesin Premium Sport 1L",
        ],
    },

    "Kampas Rem": {
        "racks": ["Rak B1", "Rak B2"],
        "unit": "Set",
        "price_range": (25000, 140000),
        "normal_cap_range": (14, 24),
        "demand_profile": "high",
        "items": [
            "Kampas Rem Depan Cakram Matic",
            "Kampas Rem Belakang Tromol Matic",
            "Kampas Rem Depan Cakram Bebek",
            "Kampas Rem Belakang Tromol Bebek",
            "Kampas Rem Depan Cakram Sport",
            "Kampas Rem Belakang Cakram Sport",
            "Kampas Rem Cakram Keramik",
            "Kampas Rem Cakram Racing",
            "Kampas Rem Tromol Standar",
            "Kampas Rem Depan Vario",
            "Kampas Rem Belakang Vario",
            "Kampas Rem Depan Beat",
            "Kampas Rem Belakang Beat",
            "Kampas Rem Depan Vario 125",
            "Kampas Rem Depan Vario 150",
            "Kampas Rem Depan Vario 160",
            "Kampas Rem Belakang Vario 125",
            "Kampas Rem Depan Scoopy",
            "Kampas Rem Belakang Scoopy",
            "Kampas Rem Depan PCX",
            "Kampas Rem Belakang PCX",
            "Kampas Rem Depan NMAX",
            "Kampas Rem Belakang NMAX",
            "Kampas Rem Depan Aerox",
            "Kampas Rem Depan Mio",
            "Kampas Rem Depan Supra X",
        ],
    },

    "Ban": {
        "racks": ["Rak C1", "Rak C2"],
        "unit": "Pcs",
        "price_range": (32000, 260000),
        "normal_cap_range": (10, 18),
        "demand_profile": "medium",
        "items": [
            "Ban Tubeless 70/90-14",
            "Ban Tubeless 80/90-14",
            "Ban Tubeless 90/90-14",
            "Ban Tubeless 100/80-14",
            "Ban Tubeless 80/90-17",
            "Ban Tubeless 90/80-17",
            "Ban Tubeless 70/90-17",
            "Ban Tubeless 80/100-17",
            "Ban Tubeless 90/80-17 Sport",
            "Ban Dalam Ring 14",
            "Ban Dalam Ring 17",
            "Ban Luar Motif Sport 80/90-14",
            "Ban Luar Motif Sport 90/90-14",
            "Ban Tubeless 60/90-14",
            "Ban Tubeless 100/90-14",
            "Ban Tubeless 110/80-14",
            "Ban Tubeless 120/70-14",
            "Ban Tubeless 70/80-17",
            "Ban Tubeless 90/90-17",
            "Ban Tubeless 100/80-17",
            "Ban Tubeless 100/70-17",
            "Ban Tubeless 110/70-17",
            "Ban Tubeless 120/70-17",
            "Ban Tubeless 130/70-17",
            "Ban Tubeless 80/80-17",
            "Ban Dalam Ring 16",
        ],
    },

    "Aki": {
        "racks": ["Rak D1", "Rak D2"],
        "unit": "Pcs",
        "price_range": (145000, 320000),
        "normal_cap_range": (8, 16),
        "demand_profile": "medium",
        "items": [
            "Aki Kering 12V 3.5Ah",
            "Aki Kering 12V 4Ah",
            "Aki Kering 12V 5Ah",
            "Aki Kering 12V 6Ah",
            "Aki Kering 12V 7Ah",
            "Aki Basah 12V 5Ah",
            "Aki Basah 12V 6Ah",
            "Aki Basah 12V 7Ah",
            "Aki MF 12V 3.5Ah",
            "Aki MF 12V 5Ah",
            "Aki MF 12V 6Ah",
            "Aki Motor Matic 12V",
            "Aki Motor Sport 12V",
            "Aki Kering 12V 2.5Ah",
            "Aki Kering 12V 3Ah",
            "Aki Kering 12V 4.2Ah",
            "Aki Kering 12V 4.5Ah",
            "Aki Kering 12V 5.5Ah",
            "Aki Kering 12V 6.5Ah",
            "Aki Kering 12V 7.5Ah",
            "Aki Kering 12V 9Ah",
            "Aki MF 12V 4Ah",
            "Aki MF 12V 5.5Ah",
            "Aki MF 12V 7Ah",
            "Aki Basah 12V 4Ah",
            "Aki Basah 12V 9Ah",
        ],
    },
}


# ============================================================
# 3. VALIDASI KATALOG
# ============================================================

all_item_names = [
    item_name
    for config in categories_config.values()
    for item_name in config["items"]
]

if len(all_item_names) != len(set(all_item_names)):
    duplicated_names = (
        pd.Series(all_item_names)
        [pd.Series(all_item_names).duplicated()]
        .tolist()
    )
    raise ValueError(f"Nama barang duplikat ditemukan: {duplicated_names}")

if len(all_item_names) < 100:
    raise ValueError(
        f"Jumlah produk baru {len(all_item_names)}; "
        "belum memenuhi target minimal 100 SKU."
    )

print("=== VALIDASI KATALOG ===")
print(f"Total SKU/produk dasar: {len(all_item_names)}")
for category, config in categories_config.items():
    print(f"- {category}: {len(config['items'])} SKU")


# ============================================================
# 4. MEMBANGUN MASTER BARANG
# ============================================================

items_rows = []

for item_counter, (category, config, item_name) in enumerate(
    [
        (category, config, item_name)
        for category, config in categories_config.items()
        for item_name in config["items"]
    ],
    start=1,
):
    item_id = f"SPR-{item_counter:04d}"

    # Harga modal sintetis dibulatkan ke kelipatan Rp1.000.
    min_price = config["price_range"][0] // 1000
    max_price = config["price_range"][1] // 1000
    cost_price = int(np.random.randint(min_price, max_price + 1) * 1000)

    # Harga jual simulasi: markup acak 15%-35% dari harga modal.
    markup = random.uniform(1.15, 1.35)
    selling_price = int(round((cost_price * markup) / 1000) * 1000)

    normal_capacity = int(
        np.random.randint(
            config["normal_cap_range"][0],
            config["normal_cap_range"][1] + 1,
        )
    )

    # Owner menyebut pemesanan biasanya mulai dipertimbangkan
    # ketika stok tersisa sekitar setengah. Ini diterapkan
    # sebagai asumsi batas stok minimum pada data sintetis.
    min_stock_threshold = max(int(round(normal_capacity * 0.5)), 1)

    opening_stock = int(
        np.random.randint(1, normal_capacity + 1)
    )

    items_rows.append(
        {
            "item_id": item_id,
            "item_name": item_name,
            "category": category,
            "rack_location": random.choice(config["racks"]),
            "unit": config["unit"],
            "cost_price": cost_price,
            "selling_price": selling_price,
            "opening_stock": opening_stock,
            "normal_stock_capacity": normal_capacity,
            "min_stock_threshold": min_stock_threshold,
            "data_source_type": "SYNTHETIC_DUMMY",
        }
    )

df_items = pd.DataFrame(items_rows)

if df_items["item_id"].duplicated().any():
    raise ValueError("item_id pada master barang tidak unik.")

if df_items["item_name"].duplicated().any():
    raise ValueError("item_name pada master barang tidak unik.")

print("\n=== MASTER BARANG ===")
print(f"Jumlah SKU: {len(df_items)}")
print(df_items.groupby("category").size())


# ============================================================
# 5. MEMBANGKITKAN TRANSAKSI HARIAN
# ============================================================
# Penjualan langsung dan pemakaian servis menjadi transaksi OUT.
# Pembelian supplier menjadi transaksi IN.
# Jumlah permintaan dibangkitkan berdasarkan profil kategori,
# tetapi label fast/slow tidak ditentukan di tahap generator.
#
# Lead time supplier disimulasikan 0 atau 1 hari sesuai
# informasi owner (hari yang sama atau H+1).
# Ini adalah asumsi simulasi, bukan estimasi historis aktual.

profile_rate = {
    "high": (0.35, 0.85),
    "medium": (0.12, 0.45),
}

transactions_rows = []
final_stock_by_item = {}
transaction_counter = 1

for _, item in df_items.iterrows():
    item_id = item["item_id"]
    category_config = categories_config[item["category"]]

    current_stock = int(item["opening_stock"])
    min_stock = int(item["min_stock_threshold"])
    normal_capacity = int(item["normal_stock_capacity"])
    demand_profile = category_config["demand_profile"]

    daily_min, daily_max = profile_rate[demand_profile]
    daily_demand_rate = random.uniform(daily_min, daily_max)

    # Satu pesanan supplier yang menunggu kedatangan pada satu waktu.
    pending_order = None

    for day_offset in range(SIMULATION_DAYS):
        current_date = START_DATE + timedelta(days=day_offset)

        # 5A. Memproses barang supplier yang tiba pada hari ini.
        if (
            pending_order is not None
            and pending_order["arrival_date"] == current_date
        ):
            arrival_qty = pending_order["quantity"]

            current_stock += arrival_qty

            transactions_rows.append(
                {
                    "transaction_id": f"TX-{transaction_counter:06d}",
                    "item_id": item_id,
                    "tx_date": current_date.isoformat(),
                    "tx_type": "IN",
                    "tx_source": "Pembelian Supplier",
                    "quantity": arrival_qty,
                    "order_date": pending_order["order_date"].isoformat(),
                    "lead_time_days": pending_order["lead_time_days"],
                    "data_source_type": "SYNTHETIC_DUMMY",
                }
            )
            transaction_counter += 1
            pending_order = None

        # 5B. Jika stok mencapai batas minimum dan tidak ada
        # pesanan yang sedang menunggu, buat pesanan supplier.
        if current_stock <= min_stock and pending_order is None:
            lead_time = random.choice([0, 1])
            order_date = current_date
            arrival_date = current_date + timedelta(days=lead_time)

            order_qty = max(normal_capacity - current_stock, 1)

            if lead_time == 0:
                current_stock += order_qty

                transactions_rows.append(
                    {
                        "transaction_id": f"TX-{transaction_counter:06d}",
                        "item_id": item_id,
                        "tx_date": current_date.isoformat(),
                        "tx_type": "IN",
                        "tx_source": "Pembelian Supplier",
                        "quantity": order_qty,
                        "order_date": order_date.isoformat(),
                        "lead_time_days": lead_time,
                        "data_source_type": "SYNTHETIC_DUMMY",
                    }
                )
                transaction_counter += 1
            else:
                pending_order = {
                    "order_date": order_date,
                    "arrival_date": arrival_date,
                    "quantity": order_qty,
                    "lead_time_days": lead_time,
                }

        # 5C. Membangkitkan permintaan barang keluar hari ini.
        # Nilai Poisson digunakan untuk variasi jumlah permintaan.
        requested_qty = int(np.random.poisson(daily_demand_rate))

        if requested_qty > 0 and current_stock > 0:
            actual_out_qty = min(requested_qty, current_stock)

            # Pemisahan sumber OUT:
            # 55% penjualan langsung dan 45% pemakaian servis
            direct_qty = int(
                np.random.binomial(actual_out_qty, 0.55)
            )
            service_qty = actual_out_qty - direct_qty

            if direct_qty > 0:
                transactions_rows.append(
                    {
                        "transaction_id": f"TX-{transaction_counter:06d}",
                        "item_id": item_id,
                        "tx_date": current_date.isoformat(),
                        "tx_type": "OUT",
                        "tx_source": "Penjualan Langsung",
                        "quantity": direct_qty,
                        "order_date": None,
                        "lead_time_days": 0,
                        "data_source_type": "SYNTHETIC_DUMMY",
                    }
                )
                transaction_counter += 1
                current_stock -= direct_qty

            if service_qty > 0:
                transactions_rows.append(
                    {
                        "transaction_id": f"TX-{transaction_counter:06d}",
                        "item_id": item_id,
                        "tx_date": current_date.isoformat(),
                        "tx_type": "OUT",
                        "tx_source": "Pemakaian Servis",
                        "quantity": service_qty,
                        "order_date": None,
                        "lead_time_days": 0,
                        "data_source_type": "SYNTHETIC_DUMMY",
                    }
                )
                transaction_counter += 1
                current_stock -= service_qty

    # Stok akhir dihitung dari stok awal dan seluruh mutasi.
    final_stock_by_item[item_id] = current_stock


# ============================================================
# 6. MEMBANGUN DATA TRANSAKSI DAN MEMERIKSA KUALITASNYA
# ============================================================

df_tx = pd.DataFrame(transactions_rows)

if df_tx.empty:
    raise ValueError("Dataset transaksi kosong.")

df_tx["tx_date"] = pd.to_datetime(df_tx["tx_date"])
df_tx["order_date"] = pd.to_datetime(df_tx["order_date"])

df_tx = df_tx.sort_values(
    ["tx_date", "item_id", "transaction_id"]
).reset_index(drop=True)

if df_tx["transaction_id"].duplicated().any():
    raise ValueError("transaction_id duplikat ditemukan.")

if (df_tx["quantity"] <= 0).any():
    raise ValueError("Terdapat quantity nol atau negatif.")

if not set(df_tx["tx_type"].unique()).issubset({"IN", "OUT"}):
    raise ValueError("Terdapat tx_type yang tidak dikenal.")

# Pastikan transaksi OUT tidak mengurangi stok di bawah nol.
movement_check = (
    df_tx.assign(
        signed_qty=np.where(
            df_tx["tx_type"] == "IN",
            df_tx["quantity"],
            -df_tx["quantity"],
        )
    )
    .groupby("item_id")["signed_qty"]
    .sum()
)

# Periksa stok akhir berdasarkan rumus rekonsiliasi.
opening_stock_map = df_items.set_index("item_id")["opening_stock"]
calculated_final_stock = opening_stock_map.add(
    movement_check, fill_value=0
)

for item_id, calculated_stock in calculated_final_stock.items():
    if int(calculated_stock) != int(final_stock_by_item[item_id]):
        raise ValueError(
            f"Rekonsiliasi stok gagal untuk {item_id}: "
            f"{calculated_stock} != {final_stock_by_item[item_id]}"
        )

if (calculated_final_stock < 0).any():
    raise ValueError("Ditemukan stok akhir negatif.")


# ============================================================
# 7. MEMBANGUN RINGKASAN BARANG
# ============================================================

in_summary = (
    df_tx[df_tx["tx_type"] == "IN"]
    .groupby("item_id")["quantity"]
    .agg(total_qty_in="sum", tx_in_count="count")
)

out_summary = (
    df_tx[df_tx["tx_type"] == "OUT"]
    .groupby("item_id")["quantity"]
    .agg(total_qty_out="sum", tx_out_count="count")
)

df_summary = (
    df_items
    .set_index("item_id")
    .join(in_summary)
    .join(out_summary)
    .reset_index()
)

summary_count_cols = [
    "total_qty_in",
    "tx_in_count",
    "total_qty_out",
    "tx_out_count",
]

df_summary[summary_count_cols] = (
    df_summary[summary_count_cols].fillna(0).astype(int)
)

df_summary["current_stock"] = (
    df_summary["opening_stock"]
    + df_summary["total_qty_in"]
    - df_summary["total_qty_out"]
)

# Validasi stok akhir hasil ringkasan dengan stok simulasi.
for _, row in df_summary.iterrows():
    if int(row["current_stock"]) != int(final_stock_by_item[row["item_id"]]):
        raise ValueError(
            f"Stok akhir summary tidak cocok untuk {row['item_id']}."
        )



# =====================================================
# KLASIFIKASI PERPUTARAN BARANG
# METODE MEDIAN (Q50)
# =====================================================

# Menentukan batas klasifikasi berdasarkan median
q_median = df_summary["total_qty_out"].median()

# Fungsi klasifikasi dua kategori
def classify_movement(total_qty_out):
    if total_qty_out >= q_median:
        return "Fast-Moving"
    else:
        return "Slow-Moving"

# Menerapkan klasifikasi
df_summary["movement_category"] = (
    df_summary["total_qty_out"].apply(classify_movement)
)

# Memberikan label sumber data
df_summary["data_source_type"] = "SYNTHETIC_DUMMY"

print("\n=== DISTRIBUSI PERPUTARAN BARANG ===")
print(df_summary["movement_category"].value_counts())

print("\nBatas klasifikasi (Median/Q50):", q_median)


# ============================================================
# 9. VALIDASI AKHIR DAN MENYIMPAN CSV
# ============================================================

items_path = os.path.join(
    OUTPUT_DIR, "synthetic_sparepart_items.csv"
)
transactions_path = os.path.join(
    OUTPUT_DIR, "synthetic_sparepart_transactions.csv"
)
summary_path = os.path.join(
    OUTPUT_DIR, "synthetic_sparepart_summary.csv"
)

df_items.to_csv(items_path, index=False)
df_tx.to_csv(transactions_path, index=False, date_format="%Y-%m-%d")
df_summary.to_csv(summary_path, index=False)

print("\n=== HASIL GENERATOR DATASET BAKAS MOTOR ===")
print(f"Total SKU                 : {len(df_items)}")
print(f"Total transaksi           : {len(df_tx)}")
print(f"Periode simulasi          : {START_DATE} s.d. "
      f"{START_DATE + timedelta(days=SIMULATION_DAYS - 1)}")
print(f"Total barang masuk (IN)   : "
      f"{int(df_tx.loc[df_tx['tx_type'] == 'IN', 'quantity'].sum())}")
print(f"Total barang keluar (OUT) : "
      f"{int(df_tx.loc[df_tx['tx_type'] == 'OUT', 'quantity'].sum())}")

print("\nDistribusi kategori barang:")
print(df_items["category"].value_counts().to_string())

print("\nDistribusi perputaran barang:")
print(df_summary["movement_category"].value_counts().to_string())

print("\nStatus stok:")
print(
    (
        df_summary["current_stock"]
        <= df_summary["min_stock_threshold"]
    )
    .map({True: "Perlu Restock", False: "Aman"})
    .value_counts()
    .to_string()
)

print("\nPemeriksaan rekonsiliasi stok: LULUS")
print("Seluruh file berhasil disimpan:")
print(f"- {items_path}")
print(f"- {transactions_path}")
print(f"- {summary_path}")
print("\nPERHATIAN: Seluruh data adalah SYNTHETIC_DUMMY.")
