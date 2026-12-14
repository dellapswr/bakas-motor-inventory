# DATA DICTIONARY
## Bakas Motor Inventory Dataset — V2

**Project:** A26-CS209 – Asah 2026  
**Project Title:** Pengembangan Aplikasi Manajemen Persediaan Berbasis Web untuk Meningkatkan Efisiensi Operasional Bengkel Bakas Motor  
**Division:** Data Science  
**Dataset Version:** V2  
**Data Type:** `SYNTHETIC_DUMMY`

---

## 1. Gambaran Umum Dataset

Dataset Bakas Motor V2 merupakan data sintetis yang dikembangkan untuk mendukung pengembangan sistem manajemen persediaan dan rekomendasi restock suku cadang. Parameter simulasi disusun dengan mempertimbangkan hasil koordinasi dan wawancara dengan pemilik bengkel, khususnya mengenai jenis barang, kategori utama, sumber barang keluar, kebiasaan pemeriksaan stok, batas pemesanan ulang, dan estimasi waktu kedatangan barang dari supplier.

Data nota dan transaksi aktual tidak dibagikan oleh pemilik bengkel. Oleh karena itu, nilai harga, stok, transaksi, dan tanggal pada dataset merupakan simulasi, bukan catatan pembukuan aktual.

### 1.1 Ringkasan Dataset

| Komponen | Jumlah/Keterangan |
|---|---:|
| Master barang | 104 SKU |
| Total transaksi | 2.632 transaksi |
| Kategori barang | 4 kategori |
| Periode simulasi | 25 September–23 November 2026 |
| Total barang masuk (IN) | 2.949 unit |
| Total barang keluar (OUT) | 2.629 unit |
| Fast-Moving | 53 SKU |
| Slow-Moving | 51 SKU |
| SKU perlu restock | 11 SKU |
| Data source | `SYNTHETIC_DUMMY` |

### 1.2 Kategori Barang

| Kategori | Jumlah SKU |
|---|---:|
| Oli Mesin | 26 |
| Kampas Rem | 26 |
| Ban | 26 |
| Aki | 26 |
| **Total** | **104** |

### 1.3 Dasar Kalibrasi Simulasi

Informasi operasional yang menjadi pertimbangan dalam penyusunan simulasi meliputi:

- Jenis barang yang tersedia diperkirakan lebih dari 50 SKU.
- Kategori utama meliputi oli mesin, kampas rem, ban, dan aki.
- Barang keluar berasal dari penjualan langsung maupun pemakaian untuk servis.
- Pemesanan ulang umumnya dilakukan ketika stok tersisa sekitar setengah dari kapasitas normal.
- Pemeriksaan stok dilakukan kurang lebih setiap minggu.
- Barang dari supplier umumnya tiba pada hari pemesanan (H+0) atau keesokan hari (H+1).

Informasi tersebut menjadi dasar kalibrasi simulasi dan tidak berarti seluruh nilai dalam dataset merupakan data aktual pemilik bengkel.

---

## 2. Tabel Master Barang

**File:** `data/synthetic/synthetic_sparepart_items.csv`

Tabel master menyimpan identitas, kategori, informasi harga, dan parameter persediaan setiap SKU. Kolom `rack_location` tetap tersedia pada dataset sintetis untuk kebutuhan analisis lokasi penyimpanan, tetapi bukan atribut wajib pada ERD database aplikasi yang disepakati tim.

| Nama Kolom | Tipe Data | Keterangan |
|---|---|---|
| `item_id` | String | Identitas unik SKU, misalnya `SPR-0001` |
| `item_name` | String | Nama suku cadang |
| `category` | String | Kategori barang: Oli Mesin, Kampas Rem, Ban, atau Aki |
| `rack_location` | String | Lokasi penyimpanan pada simulasi, misalnya Rak A1 |
| `unit` | String | Satuan barang, seperti Botol, Pcs, atau Set |
| `cost_price` | Integer | Harga modal per unit dalam Rupiah |
| `selling_price` | Integer | Harga jual per unit dalam Rupiah |
| `opening_stock` | Integer | Jumlah stok awal periode simulasi |
| `normal_stock_capacity` | Integer | Kapasitas stok normal sebagai acuan pengisian |
| `min_stock_threshold` | Integer | Batas minimum stok pemicu rekomendasi restock |
| `data_source_type` | String | Penanda sumber data, yaitu `SYNTHETIC_DUMMY` |

**Catatan:**

- `item_id` merupakan identitas unik yang digunakan untuk menghubungkan master barang dengan transaksi pada dataset.
- `item_id` adalah kode internal simulasi dan tidak menyatakan bahwa bengkel menggunakan kode yang sama pada nota aktual.
- `min_stock_threshold` dikalibrasi mendekati 50% dari `normal_stock_capacity`.
- Stok awal, kapasitas normal, dan harga merupakan parameter simulasi.

---

## 3. Tabel Riwayat Transaksi

**File:** `data/synthetic/synthetic_sparepart_transactions.csv`

Tabel transaksi mencatat mutasi barang masuk dan barang keluar selama periode simulasi.

| Nama Kolom | Tipe Data | Keterangan |
|---|---|---|
| `transaction_id` | String | Identitas unik transaksi |
| `item_id` | String | Identitas barang yang berelasi dengan master barang |
| `tx_date` | Date | Tanggal transaksi dengan format `YYYY-MM-DD` |
| `tx_type` | String | Jenis mutasi: `IN` atau `OUT` |
| `tx_source` | String | Sumber transaksi |
| `quantity` | Integer | Jumlah barang dalam satuan terkait |
| `order_date` | Date / Nullable | Tanggal pemesanan supplier; kosong untuk transaksi OUT |
| `lead_time_days` | Integer | Estimasi waktu kedatangan supplier dalam hari |
| `data_source_type` | String | Penanda sumber data, yaitu `SYNTHETIC_DUMMY` |

### 3.1 Jenis Transaksi

| `tx_type` | `tx_source` | Keterangan |
|---|---|---|
| IN | Pembelian Supplier | Barang masuk dari supplier |
| OUT | Penjualan Langsung | Barang keluar karena penjualan kepada pelanggan |
| OUT | Pemakaian Servis | Barang keluar karena digunakan dalam kegiatan servis |

### 3.2 Penanganan `order_date`

Kolom `order_date` digunakan untuk mencatat tanggal pemesanan supplier pada transaksi pembelian. Kolom ini tidak berlaku untuk transaksi penjualan langsung dan pemakaian servis.

Hasil validasi Dataset V2:

| Sumber Transaksi | Total Transaksi | Missing `order_date` |
|---|---:|---:|
| Penjualan Langsung | 1.245 | 1.245 |
| Pemakaian Servis | 1.063 | 1.063 |
| Pembelian Supplier | 324 | 0 |
| **Total** | **2.632** | **2.308** |

Nilai kosong pada 2.308 transaksi OUT dipertahankan karena transaksi tersebut tidak melalui proses pemesanan supplier. Nilai tersebut bukan missing value yang perlu diimputasi. Mengisinya dengan tanggal buatan justru dapat menghasilkan informasi yang tidak sesuai dengan karakteristik transaksi.

Untuk integrasi sistem, kolom `order_date` perlu mendukung nilai `NULL` pada transaksi OUT.

### 3.3 Lead Time Supplier

Lead time merupakan estimasi selisih antara tanggal pemesanan dan tanggal kedatangan barang supplier.

| Nilai | Keterangan |
|---|---|
| 0 hari | Barang tiba pada hari pemesanan (H+0) |
| 1 hari | Barang tiba keesokan hari (H+1) |

Distribusi lead time pada 324 transaksi pembelian supplier:

| Lead Time | Jumlah Transaksi |
|---|---:|
| 0 hari | 156 |
| 1 hari | 168 |
| **Total** | **324** |

Rata-rata lead time supplier adalah 0,52 hari dan maksimum lead time adalah 1 hari. Nilai tersebut merupakan hasil simulasi yang dikalibrasi berdasarkan informasi operasional pemilik bengkel.

---

## 4. Dataset Hasil Pengolahan

Seluruh hasil pengolahan disimpan pada direktori `data/processed/`.

### 4.1 `inventory_analytics.csv`

Merupakan hasil penggabungan master barang dan agregasi transaksi untuk menghasilkan informasi persediaan.

| Nama Kolom | Keterangan |
|---|---|
| `item_id` | Identitas barang |
| `item_name` | Nama barang |
| `category` | Kategori barang |
| `rack_location` | Lokasi rak pada dataset sintetis |
| `unit` | Satuan barang |
| `cost_price` | Harga modal |
| `selling_price` | Harga jual |
| `opening_stock` | Stok awal |
| `normal_stock_capacity` | Kapasitas stok normal |
| `min_stock_threshold` | Batas minimum stok |
| `data_source_type` | Sumber data |
| `total_qty_in` | Total jumlah barang masuk |
| `tx_in_count` | Jumlah transaksi barang masuk |
| `total_qty_out` | Total jumlah barang keluar |
| `tx_out_count` | Jumlah transaksi barang keluar |
| `current_stock` | Stok terkini hasil rekonsiliasi |
| `movement_category` | Kategori perputaran barang |
| `avg_daily_out` | Rata-rata barang keluar per hari |
| `estimated_days_left` | Estimasi sisa hari persediaan |
| `restock_status` | Status kebutuhan restock |
| `suggested_restock_qty` | Jumlah restock hasil analisis inventory |

### 4.2 `category_summary.csv`

Menyimpan rekapitulasi persediaan berdasarkan kategori barang.

| Nama Kolom | Keterangan |
|---|---|
| `category` | Kategori barang |
| `total_sku` | Jumlah SKU dalam kategori |
| `total_current_stock` | Total stok terkini |
| `total_qty_out` | Total barang keluar |
| `fast_moving_items` | Jumlah SKU Fast-Moving |
| `slow_moving_items` | Jumlah SKU Slow-Moving |
| `need_restock_items` | Jumlah SKU yang memerlukan restock |

### 4.3 `rack_location_summary.csv`

Menyimpan ringkasan persediaan berdasarkan kombinasi lokasi rak dan kategori barang. Informasi yang tersedia meliputi lokasi rak, kategori, jumlah SKU, total stok terkini, total barang keluar, dan jumlah SKU yang membutuhkan restock.

File ini digunakan untuk analisis tambahan pada dataset sintetis. `rack_location` bukan atribut wajib pada ERD database aplikasi, sehingga file ini tidak boleh dianggap sebagai representasi struktur tabel PostgreSQL final.

### 4.4 `daily_movement_trend.csv`

Menyimpan ringkasan mutasi barang masuk dan keluar berdasarkan tanggal transaksi.

| Nama Kolom | Keterangan |
|---|---|
| `tx_date` | Tanggal transaksi |
| `total_qty_in` | Total jumlah barang masuk |
| `total_qty_out` | Total jumlah barang keluar |

### 4.5 `daily_outflow.csv`

Menyimpan jumlah barang keluar untuk setiap SKU berdasarkan tanggal pengamatan.

| Nama Kolom | Keterangan |
|---|---|
| `item_id` | Identitas barang |
| `tx_date` | Tanggal pengamatan |
| `daily_outflow` | Jumlah barang keluar pada tanggal tersebut |

Berdasarkan hasil pengolahan yang didokumentasikan, file ini memiliki 6.240 baris yang mencakup 104 SKU selama 60 hari, termasuk tanggal tanpa transaksi barang keluar.

### 4.6 `critical_restock_items.csv`

Berisi daftar SKU dengan status `Perlu Restock` berdasarkan hasil analisis inventory. File ini membantu mengidentifikasi barang yang stoknya telah mencapai atau berada di bawah batas minimum.

### 4.7 `restock_recommendations.csv`

Merupakan hasil proses rekomendasi restock yang dijalankan melalui `scripts/restock_recommender.py`.

Kolom tambahan yang dihasilkan meliputi:

| Nama Kolom | Keterangan |
|---|---|
| `avg_lead_time_days` | Rata-rata lead time supplier per SKU atau estimasi pengganti |
| `max_lead_time_days` | Maksimum lead time supplier per SKU atau estimasi pengganti |
| `lead_time_basis` | Dasar nilai lead time yang digunakan |
| `qty_out_direct_sales` | Jumlah barang keluar karena penjualan langsung |
| `qty_out_service_usage` | Jumlah barang keluar karena pemakaian servis |
| `stock_ratio_to_normal` | Rasio stok terkini terhadap kapasitas normal |
| `restock_status` | Status kebutuhan restock |
| `recommended_order_qty` | Jumlah barang yang direkomendasikan untuk dipesan |
| `estimated_restock_cost` | Estimasi biaya pengadaan ulang |
| `urgency_level` | Tingkat urgensi restock |
| `priority_score` | Skor numerik prioritas restock |
| `recommendation_note` | Penjelasan kondisi dan alasan rekomendasi |

File ini merupakan output analisis Data Science yang dapat digunakan sebagai bahan dokumentasi, validasi, dan koordinasi integrasi dengan komponen lain.

---

## 5. Metode Analisis Data

### 5.1 Data Wrangling

Pengolahan data dilakukan menggunakan Python dengan Pandas dan NumPy. Tahapannya meliputi:

1. Membaca master barang dan transaksi.
2. Memeriksa missing values dan duplikasi.
3. Mengonversi format tanggal.
4. Mengagregasikan transaksi barang masuk dan keluar.
5. Menggabungkan master barang dengan hasil agregasi transaksi.
6. Menghitung stok terkini dan indikator persediaan.
7. Menyimpan hasil pengolahan dalam file CSV.

### 5.2 Perhitungan Stok Terkini

Stok terkini dihitung berdasarkan stok awal ditambah seluruh barang masuk dan dikurangi seluruh barang keluar.

`Current Stock = Opening Stock + Total IN - Total OUT`

Hasil perhitungan digunakan untuk memperoleh kondisi persediaan setiap SKU.

### 5.3 Klasifikasi Perputaran Barang

Dataset V2 menggunakan dua kategori perputaran barang, yaitu Fast-Moving dan Slow-Moving. Batas klasifikasi ditetapkan menggunakan median (Q50) total quantity OUT per SKU, dengan median sebesar 24 unit.

Aturan klasifikasi:

- **Fast-Moving:** total quantity OUT lebih besar atau sama dengan median.
- **Slow-Moving:** total quantity OUT lebih kecil dari median.

Hasil klasifikasi Dataset V2:

| Kategori | Jumlah SKU |
|---|---:|
| Fast-Moving | 53 |
| Slow-Moving | 51 |
| **Total** | **104** |

Label `movement_category` pada Dataset V2 digunakan dalam proses analisis lanjutan. Script analisis tidak boleh didokumentasikan sebagai menghitung ulang label tersebut apabila implementasi yang dijalankan hanya menggunakan label yang sudah tersedia.

### 5.4 Penentuan Status Restock

Status restock ditentukan dengan membandingkan stok terkini terhadap batas minimum persediaan.

- Jika `current_stock <= min_stock_threshold`, statusnya `Perlu Restock`.
- Jika `current_stock > min_stock_threshold`, statusnya `Aman`.

Batas minimum dikalibrasi mendekati 50% dari kapasitas normal berdasarkan informasi operasional pemilik bengkel.

### 5.5 Estimasi Days Left

Estimasi sisa hari persediaan menggunakan rata-rata barang keluar per hari.

`Estimated Days Left = Current Stock / Average Daily Out`

Nilai ini merupakan estimasi berdasarkan pola barang keluar selama periode simulasi, bukan prediksi permintaan aktual. Untuk SKU tanpa barang keluar, interpretasi nilai estimasi mengikuti penanganan khusus yang diterapkan pada script analisis.

---

## 6. Metode Restock Recommendation

Proses rekomendasi restock dijalankan melalui `scripts/restock_recommender.py`.

### 6.1 Analisis Lead Time

Lead time dihitung dari transaksi barang masuk dengan sumber `Pembelian Supplier`. Sistem menghasilkan rata-rata dan maksimum lead time per SKU.

Jika suatu SKU belum memiliki histori pembelian supplier, sistem menggunakan nilai rata-rata dan maksimum lead time dari keseluruhan transaksi supplier sebagai estimasi pengganti. Dasar nilai tersebut dicatat melalui `lead_time_basis`.

### 6.2 Rasio Stok

Rasio stok membandingkan stok terkini dengan kapasitas normal.

`Stock Ratio = Current Stock / Normal Stock Capacity`

Rasio digunakan untuk menggambarkan tingkat ketersediaan stok terhadap kapasitas normal.

### 6.3 Jumlah Pemesanan yang Direkomendasikan

Target pengisian ulang adalah mencapai kapasitas stok normal.

`Recommended Order Qty = Normal Stock Capacity - Current Stock`

Perhitungan diterapkan ketika stok terkini mencapai atau berada di bawah batas minimum. Jika stok masih di atas batas minimum, jumlah pemesanan bernilai nol.

Metode ini tidak menambahkan buffer kuantitas berdasarkan lead time. Lead time digunakan dalam penilaian urgensi dan prioritas.

### 6.4 Estimasi Biaya Restock

Estimasi biaya pembelian ulang dihitung dengan mengalikan jumlah pemesanan yang direkomendasikan dengan harga modal.

`Estimated Restock Cost = Recommended Order Qty × Cost Price`

Nilai tersebut merupakan estimasi berdasarkan harga modal pada dataset sintetis.

### 6.5 Tingkat Urgensi

Tingkat urgensi ditentukan melalui aturan pada fungsi `assign_urgency()`.

| Tingkat Urgensi | Kondisi |
|---|---|
| Normal (Belum Perlu) | Stok masih di atas batas minimum |
| Kritis - Perlu Evaluasi Segera | Estimasi sisa hari stok kurang dari atau sama dengan maksimum lead time, atau Fast-Moving dengan rasio stok maksimal 30% |
| Prioritas Tinggi - Perlu Restock | Membutuhkan restock, termasuk Fast-Moving, dan tidak memenuhi kondisi kritis |
| Pantau - Jadwal Mingguan | Membutuhkan restock, termasuk Slow-Moving, dan tidak memenuhi kondisi kritis |

### 6.6 Skor Prioritas

Skor prioritas digunakan untuk mengurutkan SKU yang membutuhkan restock.

Bobot kategori perputaran:

| Movement Category | Bobot |
|---|---:|
| Fast-Moving | 30 |
| Slow-Moving | 5 |

Komponen perhitungan skor meliputi bobot perputaran barang, rasio stok terhadap kapasitas normal, dan tambahan skor risiko ketika estimasi hari persediaan kurang dari atau sama dengan maksimum lead time.

Secara umum:

`Priority Score = Movement Weight + ((1 - Stock Ratio) × 50) + Lead Time Risk Bonus`

Lead Time Risk Bonus bernilai 20 ketika kondisi risiko tersebut terpenuhi dan 0 jika tidak. Skor diterapkan pada SKU yang membutuhkan restock, sedangkan SKU berstatus Aman memperoleh skor 0.

Hasil rekomendasi diurutkan berdasarkan skor prioritas tertinggi, kemudian total quantity OUT terbesar.

### 6.7 Penjelasan Rekomendasi

Setiap SKU dilengkapi `recommendation_note` yang menjelaskan kondisi stok, persentase kapasitas normal, rata-rata barang keluar, estimasi sisa hari persediaan, dan jumlah barang yang disarankan untuk dipesan.

---

## 7. Struktur Folder Proyek

Struktur direktori Data Science yang digunakan:

```text
bakas-motor-ds/
│
├── data/
│   ├── archive/
│   │   └── processed_v1/
│   │
│   ├── synthetic/
│   │   ├── synthetic_sparepart_items.csv
│   │   ├── synthetic_sparepart_transactions.csv
│   │   └── synthetic_sparepart_summary.csv
│   │
│   └── processed/
│       ├── inventory_analytics.csv
│       ├── category_summary.csv
│       ├── rack_location_summary.csv
│       ├── daily_movement_trend.csv
│       ├── daily_outflow.csv
│       ├── critical_restock_items.csv
│       └── restock_recommendations.csv
│
├── docs/
│   ├── data_dictionary.md
│   └── database_mapping.md
│
├── notebooks/
│   ├── 01_eda_calibrated_inventory.ipynb
│   └── 02_data_wrangling.ipynb
│
├── reports/
│   └── figures/
│
├── scripts/
│   ├── generate_data.py
│   ├── analyze_inventory.py
│   ├── restock_recommender.py
│   ├── visualize_eda.py
│   └── build_eda_notebook.py
│
├── sql/
│   └── analytics_queries.sql
│
├── README.md
└── requirements.txt
```

`rack_category_summary.csv` merupakan output versi sebelumnya dan tidak termasuk dalam daftar file yang digunakan pada pipeline final.

---

## 8. Panduan Menjalankan Pipeline

Instal dependensi dari direktori utama proyek:

```bash
pip install -r requirements.txt
```

Jalankan proses sesuai kebutuhan:

**1. Generate Dataset**

```bash
python scripts/generate_data.py
```

Membuat ulang dataset sintetis master barang, transaksi, dan ringkasan persediaan.

**2. Analisis Persediaan**

```bash
python scripts/analyze_inventory.py
```

Menghasilkan analisis persediaan dan ringkasan mutasi barang.

**3. Rekomendasi Restock**

```bash
python scripts/restock_recommender.py
```

Menghasilkan rekomendasi jumlah pemesanan, estimasi biaya, dan prioritas restock.

**4. Visualisasi EDA**

```bash
python scripts/visualize_eda.py
```

Menghasilkan visualisasi eksplorasi data dan menyimpannya pada `reports/figures/`.

**5. Membuat Notebook EDA**

```bash
python scripts/build_eda_notebook.py
```

Membuat notebook eksplorasi data berdasarkan script pembangun notebook.

**Catatan:** Jalankan `generate_data.py` hanya apabila memang ingin membangun ulang dataset sintetis. Untuk memperbarui analisis tanpa mengganti Dataset V2 yang sudah disepakati, jalankan script analisis dan rekomendasi tanpa mengulang generator.

---

## 9. Integrasi dengan Komponen Tim

Output Data Science disiapkan untuk mendukung pengembangan komponen lain dalam proyek capstone.

| Komponen | Data/Kebutuhan | Pemanfaatan |
|---|---|---|
| Full Stack / Backend | Master barang, transaksi, serta pemetaan struktur data | Penyesuaian database dan API berdasarkan ERD |
| Streamlit Dashboard | Data persediaan dan ringkasan analitik | KPI, tabel, filter, dan visualisasi |
| Gen AI | Data historis barang keluar dan informasi persediaan | Preprocessing, validasi, dan konteks rekomendasi AI |

Dataset sintetis digunakan untuk analisis, dokumentasi, dan demonstrasi. PostgreSQL direncanakan menjadi sumber data operasional aplikasi. Penyesuaian nama kolom dan identitas dilakukan melalui pemetaan berdasarkan ERD final, bukan dengan mengubah struktur dataset sumber secara sembarangan.

Kolom `order_date` perlu mendukung nilai `NULL` untuk transaksi OUT. Nilai kosong tersebut tidak boleh diisi dengan tanggal buatan.

`rack_location` tetap dapat digunakan untuk analisis tambahan pada dataset sintetis, tetapi tidak boleh diasumsikan sebagai kolom pada tabel item PostgreSQL karena tidak termasuk dalam ERD final yang disepakati.

---

## 10. Keterbatasan dan Asumsi Dataset

1. Seluruh data merupakan data sintetis, bukan transaksi aktual Bengkel Bakas Motor.
2. Jumlah 104 SKU merupakan hasil pengembangan simulasi, sedangkan informasi pemilik menyebutkan jenis barang yang tersedia diperkirakan lebih dari 50.
3. Periode simulasi berlangsung selama 60 hari.
4. Klasifikasi Fast-Moving dan Slow-Moving menggunakan median total barang keluar pada Dataset V2.
5. Batas stok minimum merupakan parameter simulasi yang dikalibrasi mendekati 50% kapasitas normal.
6. Lead time supplier merupakan estimasi simulasi berdasarkan informasi kedatangan barang H+0 dan H+1.
7. Rekomendasi restock menggunakan aturan berbasis threshold dan kapasitas normal, bukan model prediksi machine learning pada komponen Data Science ini.
8. Estimasi biaya pengadaan menggunakan harga modal sintetis.
9. Estimasi days left didasarkan pada rata-rata barang keluar selama periode simulasi sehingga belum tentu menggambarkan pola permintaan aktual.
10. Ringkasan lokasi rak hanya berlaku untuk analisis dataset sintetis dan bukan representasi struktur database operasional final.

Hasil analisis dan rekomendasi ditujukan untuk mendukung demonstrasi serta pengujian prototipe aplikasi. Penggunaan operasional memerlukan validasi lebih lanjut menggunakan data aktual dan evaluasi pengguna.

---

**Dokumen:** Data Dictionary Bakas Motor V2  
**Divisi:** Data Science  
**Program:** Asah 2026  
**Project ID:** A26-CS209
