# Data Science — Bakas Motor Inventory Management System

**Capstone Project Asah 2026 | Team A26-CS209 | Data Science Specialist**

## Ringkasan divisi dan navigasi

Bakas Motor menghadapi kendala pencatatan persediaan manual, risiko selisih stok, keterlambatan restock barang fast-moving, dan penumpukan barang slow-moving. Divisi Data Science mendukung digitalisasi persediaan melalui dataset sintetis, analisis bisnis, serta dashboard interaktif. Data transaksi aktual tidak digunakan karena keterbatasan akses dan kerahasiaan data mitra. Dataset V2 berlabel `SYNTHETIC_DUMMY` dikembangkan untuk demonstrasi dan validasi teknis, dengan asumsi yang mengacu pada informasi operasional dari owner (antara lain batas minimum mendekati 50% kapasitas stok normal). Hasil tidak membuktikan dampak pada operasional aktual bengkel.

| Anggota | Kontribusi |
| --- | --- |
| Ni Made Adelia Wirasanti | Dataset sintetis, data wrangling, EDA, analisis persediaan, visualisasi, rekomendasi restock berbasis aturan, dan penyediaan data analitik. |
| Putu Della Pradnyaswari Cipta Dewi | Business Analytics Dashboard, integrasi PostgreSQL read-only, analitik persediaan dan finansial, validasi, deployment, dan handover ke Frontend. |

- [Business Questions, hasil, dan rekomendasi](#business-questions-hasil-dan-rekomendasi)
- [Business Analytics Dashboard — Della](#business-analytics-dashboard--bakas-motor)
- [Data Analysis — Adelia](#data-analysis-documentation-adelia)
- [Notebook Data Wrangling](notebooks/02_data_wrangling.ipynb) · [Notebook EDA](notebooks/01_eda_calibrated_inventory.ipynb)
- [Data Dictionary](docs/data_dictionary.md) · [Database Mapping](docs/database_mapping.md)
- [Dashboard online](https://bakas-motor-dashboard.streamlit.app/) · [AI Service](../ai-service/README.md) · [README proyek](../README.md)

## Business Questions, hasil dan rekomendasi

Pertanyaan berikut merangkum fokus analisis yang telah dikerjakan. Pertanyaan disusun secara retrospektif untuk dokumentasi akhir, bukan diklaim sebagai daftar pertanyaan eksplisit yang telah ditulis sebelum analisis.

| ID | Business Question | Hasil dan interpretasi | Bukti |
| --- | --- | --- | --- |
| BQ01 | Bagaimana kondisi dan komposisi persediaan? | Baseline mencakup 104 SKU, 4 kategori, dan total stok 1.280 lintas satuan. Sebanyak 11 SKU berada pada atau di bawah batas minimum, sedangkan 93 SKU di atas batas minimum. Fokus pemantauan awal adalah 11 SKU tersebut. | [Inventory analytics](data/processed/inventory_analytics.csv), dashboard baseline |
| BQ02 | Barang apa yang termasuk fast-moving dan slow-moving? | 53 SKU fast-moving dan 51 SKU slow-moving berdasarkan klasifikasi relatif terhadap median total OUT. Prioritaskan pemantauan ketersediaan fast-moving dan evaluasi pembelian tambahan slow-moving. Klasifikasi relatif tidak membuktikan bahwa barang slow-moving tidak laku. | [Distribusi pergerakan](reports/figures/01_movement_distribution.png) |
| BQ03 | Bagaimana pola mutasi barang masuk dan keluar? | Selama 60 hari simulasi, total kuantitas IN 2.949 dan OUT 2.629. Tren harian tersedia untuk memantau variasi mutasi dan membantu menentukan waktu evaluasi stok. Selisih agregat IN dan OUT adalah +320; angka ini bukan pendapatan atau ukuran efisiensi. | [Tren mutasi](reports/figures/03_daily_movement_trend.png), [data tren](data/processed/daily_movement_trend.csv) |
| BQ04 | Bagaimana distribusi barang keluar menurut kategori dan sumber transaksi? | Dari total kuantitas OUT 2.629, Kampas Rem menyumbang 939 (35,72%), Oli Mesin 841 (31,99%), Ban 440 (16,74%), dan Aki 409 (15,56%). Penjualan langsung menyumbang 1.429 (54,36%) dan pemakaian servis 1.200 (45,64%). Kampas Rem memiliki kuantitas OUT tertinggi sekaligus jumlah SKU perlu restock terbanyak (6 dari 11 SKU), sehingga layak diprioritaskan dalam pemantauan stok. Kedua sumber OUT perlu dipertimbangkan dalam perencanaan pembelian. Angka merupakan agregasi kuantitas lintas satuan pada dataset sintetis V2, bukan omzet atau permintaan aktual. | [Ringkasan kategori](data/processed/category_summary.csv), [transaksi sintetis](data/synthetic/synthetic_sparepart_transactions.csv), [OUT per kategori dan restock](reports/figures/02_category_out_and_restock.png), [OUT per sumber](reports/figures/04_outflow_by_source.png), [EDA](notebooks/01_eda_calibrated_inventory.ipynb) |
| BQ05 | Barang apa yang perlu diprioritaskan untuk restock dan berapa jumlahnya? | 11 SKU memenuhi ambang restock pada baseline. Dashboard menyarankan total 56 lintas satuan (5 Botol, 13 Pcs, 38 Set) berdasarkan stok minimum dan kebutuhan 7 hari. Analisis Adel menggunakan target kapasitas normal. Gunakan detail urgensi dan pertimbangan owner sebelum memesan. | [Restock analysis](data/processed/restock_recommendations.csv), [urgensi](reports/figures/05_restock_urgency.png), dashboard |
| BQ06 | Berapa estimasi nilai persediaan dan biaya pembelian? | Baseline dashboard: modal Rp155.882.000, potensi nilai jual Rp195.542.000, potensi laba kotor Rp39.660.000, dan estimasi biaya restock Rp6.794.000. Angka merupakan estimasi snapshot, bukan omzet atau laba terealisasi. | Dashboard, [metodologi dan hasil pengujian](#8-validasi-dan-pengujian) |
| BQ07 | Apakah data persediaan dan transaksi konsisten? | Notebook mendokumentasikan pemeriksaan identitas, relasi, aturan transaksi, rekonsiliasi stok, dan daily outflow. Pada baseline pengujian dashboard, 17/17 pemeriksaan kualitas data dan 104/104 validasi per barang dilaporkan lulus. Backend juga melaporkan kecocokan stok 104/104 setelah impor. | [Wrangling](notebooks/02_data_wrangling.ipynb), [daily outflow](data/processed/daily_outflow.csv), [laporan backend](../backend/hasil-pengujian-bakas-motor.md) |

### Rekomendasi bisnis

- Pantau barang pada atau di bawah batas minimum secara berkala; dahulukan stok habis dan barang dengan estimasi stok bertahan rendah.
- Gunakan informasi fast-moving/slow-moving bersama kondisi stok, kategori, satuan, dan kebutuhan servis untuk menilai prioritas pembelian. Hindari pembelian berlebih hanya karena target kapasitas normal.
- Bandingkan estimasi biaya restock dengan anggaran dan konfirmasi lead time pemasok serta pesanan yang masih berjalan sebelum pembelian.
- Gunakan indikator modal dan potensi nilai jual sebagai alat perencanaan, bukan pengganti pencatatan penjualan atau akuntansi.
- Validasi asumsi dan aturan dengan owner menggunakan data aktual yang telah diizinkan dan dilindungi sebelum penerapan operasional.

### Perbandingan metode restock

| Komponen | Aturan dan tujuan | Hasil baseline yang terdokumentasi |
| --- | --- | --- |
| Data Analysis (Adelia) | Stok ≤ minimum; isi kembali hingga kapasitas normal. Tidak menambah buffer pemakaian atau lead time pada jumlah pesanan. | 11 SKU; estimasi biaya Rp12.603.000. |
| Dashboard (Della) | Stok ≤ minimum; target = minimum + estimasi kebutuhan 7 hari dari rata-rata OUT historis. | 11 SKU; 56 lintas satuan; estimasi biaya Rp6.794.000. |
| AI Service (Dayu Ratih) | Poisson Regression memprediksi kebutuhan 7 hari; aturan restock mengubah prediksi menjadi rekomendasi. | Lihat [dokumentasi AI Service](../ai-service/README.md). |

Perbedaan hasil dapat muncul karena aturan target stok, metode estimasi, dan snapshot data. Hasil tidak perlu disamakan secara paksa dan selisih biaya bukan penghematan yang telah terealisasi.

### Pemanfaatan dataset dan perubahan dari Project Plan

Dataset sintetis dan hasil pengolahan disediakan untuk analisis, pelatihan/evaluasi model AI, serta seeding database Backend. Lima file CSV yang dibagikan ke AI Service telah dibandingkan berdasarkan Git blob pada pemeriksaan repository; file salinan tersebut identik dengan sumber DS saat diperiksa. Laporan Backend mencatat impor lokal 104 barang dan 2.632 transaksi serta kecocokan stok 104/104. Lihat [dataset AI](../ai-service/data/ds_dataset/), [data Backend](../backend/data/synthetic/), dan [laporan pengujian Backend](../backend/hasil-pengujian-bakas-motor.md).

Rencana awal dashboard mencakup KPI, filter kategori/rak, grafik tren, dan integrasi web. KPI dan filter kategori tersedia; filter rak tidak diterapkan karena atribut tersebut tidak tersedia pada skema PostgreSQL akhir. Grafik tren tersedia sebagai artefak EDA, tetapi tidak ditampilkan pada dashboard MVP. Dashboard menambahkan analisis finansial, estimasi biaya restock, detail prioritas, dan integrasi database read-only. Dashboard telah deployed dan diserahkan ke Frontend; integrasi iframe belum terverifikasi pada `main` saat review. Perubahan ruang lingkup ini perlu dicatat pada Project Brief.

### Indeks bukti untuk penilaian

| Area | Artefak |
| --- | --- |
| Dataset dan dokumentasi sumber | [Synthetic V2](data/synthetic/), [Data Dictionary](docs/data_dictionary.md), [generator](scripts/generate_data.py) |
| Data wrangling dan EDA | [Notebook wrangling](notebooks/02_data_wrangling.ipynb), [Notebook EDA](notebooks/01_eda_calibrated_inventory.ipynb) |
| Analisis dan visualisasi | [Processed CSV](data/processed/), [grafik](reports/figures/), [script analisis](scripts/analyze_inventory.py), [script restock](scripts/restock_recommender.py) |
| Integrasi lintas divisi | [Database Mapping](docs/database_mapping.md), [AI Service](../ai-service/README.md), [Backend](../backend/README.md) |
| Dashboard dan validasi | [Source dashboard](dashboard/), [script validasi](scripts/), bagian dokumentasi dashboard di bawah |

Indeks ini adalah peta bukti internal, bukan checklist resmi Main Quest/Side Quest. Pencocokan akhir dengan rubric resmi dilakukan sebelum submission. Hasil BQ04 dirangkum dari `data/processed/category_summary.csv` dan agregasi kuantitas transaksi OUT menurut `tx_source` pada `data/synthetic/synthetic_sparepart_transactions.csv`.

---

## Business Analytics Dashboard — Bakas Motor

**Capstone Project Asah 2026 | Team A26-CS209 | Data Science**

Dashboard analitik bisnis untuk mendukung pengelolaan persediaan suku cadang Bengkel Bakas Motor. Dashboard menyajikan kondisi stok, pergerakan barang, prioritas pembelian, dan estimasi nilai finansial persediaan berdasarkan data PostgreSQL.

**Status per 15 Desember 2026:** Dashboard terintegrasi dengan PostgreSQL, telah lulus pengujian lokal, dan telah di-deploy pada Streamlit Community Cloud. Pengujian pascadeployment dilaporkan lulus 9/9 oleh pengembang dashboard. URL embed telah diserahkan kepada tim Frontend; integrasi pada aplikasi utama dan autentikasi dashboard belum terverifikasi. Akses publik hanya untuk demonstrasi data sintetis.

### 1. Tujuan dan ruang lingkup

- Memantau jumlah jenis barang, total stok, dan kondisi stok terhadap batas minimum.
- Mengidentifikasi barang dengan pergerakan cepat dan lambat berdasarkan histori transaksi keluar.
- Menyajikan prioritas restock, estimasi kebutuhan tujuh hari, jumlah pembelian, biaya, dan alasan rekomendasi berbasis aturan.
- Menampilkan nilai modal persediaan, potensi nilai jual, potensi laba kotor, dan estimasi biaya restock.
- Mendukung pencarian berdasarkan nama atau ID barang dan filter kategori, satuan, kondisi stok, serta pergerakan barang.

Dashboard bersifat **read-only**: pencatatan transaksi, perubahan master barang, dan perubahan stok dilakukan melalui aplikasi manajemen persediaan, bukan melalui dashboard ini. Rekomendasi dashboard berbasis aturan persediaan, berbeda dari prediksi Machine Learning yang dikembangkan pada komponen `ai-service/`.

### 2. Teknologi

| Komponen | Teknologi |
| --- | --- |
| Bahasa pemrograman | Python 3.13.18 |
| Pengolahan data | Pandas, NumPy |
| Antarmuka dashboard | Streamlit |
| Database | PostgreSQL (Neon) |
| Driver PostgreSQL | Psycopg 3, libpq |
| Konfigurasi | python-dotenv |
| Verifikasi sertifikat TLS | certifi |
| Environment pengembangan | Conda |

Plotly tersedia dalam konfigurasi dependensi proyek, tetapi visualisasi MVP saat ini berfokus pada kartu KPI, indikator progres, dan tabel interaktif Streamlit.

### 3. Arsitektur dan alur data

```mermaid
flowchart TD
    A[(PostgreSQL: categories, items, transactions)] -->|SELECT melalui akun read-only dan TLS| B[database_loader.py]
    B -->|Snapshot konsisten| C[analytics_transformer.py]
    C -->|DataFrame analitik| D[data_loader.py]
    D -->|Cache 5 menit dan metadata| E[app.py - Streamlit]
    E --> F[Ringkasan stok, restock, finansial, dan eksplorasi]
```

1. `database_loader.py` membaca tiga tabel sumber dalam satu transaksi `REPEATABLE READ, READ ONLY` menggunakan koneksi TLS dengan verifikasi sertifikat dan hostname.
2. `analytics_transformer.py` memvalidasi dan mengolah snapshot menjadi `inventory_analytics` serta `restock_recommendations`.
3. `data_loader.py` mengelola pemuatan hasil analitik, cache, dan metadata periode transaksi serta waktu pemuatan data.
4. `app.py` menyajikan hasil analitik melalui antarmuka Streamlit.

PostgreSQL merupakan sumber data operasional dashboard. CSV lokal dipertahankan untuk kebutuhan pengembangan dan perbandingan baseline, bukan sebagai fallback ketika koneksi database gagal.

### 4. Struktur direktori

Struktur berikut berfokus pada file yang digunakan untuk menjalankan dan memvalidasi dashboard.

```text
data-science/
├── .streamlit/
│   └── config.toml
├── dashboard/
│   ├── app.py
│   ├── data_loader.py
│   ├── database_loader.py
│   ├── analytics_transformer.py
│   ├── requirements.txt
│   └── .streamlit/
│       └── config.toml
├── scripts/
│   ├── check_db_connection.py
│   ├── validate_database.py
│   └── validate_analytics.py
├── data/
│   └── private/              # Data lokal opsional, tidak dilacak Git
├── .env.example
├── environment.yml
├── requirements.txt
└── README.md
```

| File | Fungsi |
| --- | --- |
| `dashboard/app.py` | Antarmuka dashboard, KPI, rekomendasi pembelian, dan filter persediaan. |
| `dashboard/data_loader.py` | Pemuatan data analitik, caching, dan metadata. |
| `dashboard/database_loader.py` | Koneksi PostgreSQL dan pengambilan snapshot data secara read-only. |
| `dashboard/analytics_transformer.py` | Validasi input, agregasi transaksi, klasifikasi pergerakan, dan perhitungan restock. |
| `scripts/check_db_connection.py` | Pemeriksaan koneksi, identitas akun, dan transaksi read-only. |
| `scripts/validate_database.py` | Pemeriksaan hak akses, skema, kualitas data, dan konsistensi finansial. |
| `scripts/validate_analytics.py` | Pemeriksaan hasil analitik per barang, aturan bisnis, finansial, baseline CSV, dan edge case. |
| `.env.example` | Template konfigurasi tanpa kredensial asli. |
| `environment.yml` | Konfigurasi environment Conda, termasuk libpq. |
| `requirements.txt` | Daftar dependensi Python. |

### 5. Instalasi dan konfigurasi

#### 5.1 Prasyarat

- Git dan Conda (Anaconda atau Miniconda).
- Akses ke database PostgreSQL proyek dengan akun read-only yang disetujui pengelola database.
- Database telah memiliki skema dan data yang diperlukan. Dashboard tidak membuat tabel atau melakukan seeding.

Jalankan perintah berikut dari root repository. Environment Conda merupakan metode instalasi utama yang digunakan dalam pengembangan lokal Windows.

```bash
cd data-science
conda env create -f environment.yml
conda activate bakas-dashboard
python -m pip check
```

Jika environment `bakas-dashboard` sudah tersedia, cukup aktifkan environment tersebut. Jika perlu menyelaraskan dependensi dengan konfigurasi terbaru, gunakan `conda env update -f environment.yml` dari direktori `data-science/`.

Alternatif instalasi menggunakan `requirements.txt` memerlukan Python dan libpq yang kompatibel serta sudah tersedia pada sistem:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Psycopg yang digunakan adalah paket `psycopg`, dengan libpq dipasang terpisah. Instalasi pada platform selain environment Windows yang telah diuji perlu diverifikasi kembali.

#### 5.2 Konfigurasi database

Salin `.env.example` menjadi `.env` di direktori `data-science/`.

Windows (Anaconda Prompt/CMD):

```bat
copy .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Jika `.env` sudah ada, jangan menimpanya. Isi variabel berikut menggunakan connection string read-only yang diberikan melalui kanal aman oleh pengelola database:

```dotenv
DASHBOARD_DATABASE_URL=
```

Pada implementasi konfigurasi hasil refinement, `DASHBOARD_DATABASE_URL` juga dapat disediakan melalui environment variable proses. Environment variable memiliki prioritas atas `.env`; fallback ke `.env` hanya dilakukan jika variabel tersebut tidak tersedia. Nilai kosong yang diberikan secara eksplisit dianggap konfigurasi tidak valid. Untuk deployment, gunakan secret management pada platform target.

Gunakan akun read-only yang sesuai dengan konfigurasi loader. Jangan menggunakan akun owner atau administrator. Koneksi dashboard menggunakan verifikasi TLS `verify-full`, sertifikat CA dari certifi, dan channel binding. Jangan menonaktifkan pemeriksaan keamanan untuk mengatasi kegagalan koneksi.

File `.env` dan `.streamlit/secrets.toml` tidak boleh di-commit. Jangan memasukkan connection string asli ke dokumentasi, tangkapan layar, atau log publik.

#### 5.3 Pemeriksaan koneksi

```bash
python scripts/check_db_connection.py
```

Pemeriksaan harus berhasil sebelum dashboard dijalankan. Jika gagal, periksa environment, konfigurasi akun, konektivitas, libpq, dan pengaturan TLS tanpa menampilkan kredensial. Hubungi pengelola database jika akun atau izin akses tidak sesuai.

### 6. Menjalankan dashboard

Dari direktori `data-science/` dengan environment aktif:

```bash
python -m streamlit run dashboard/app.py --server.address 127.0.0.1
```

Buka <http://127.0.0.1:8501> pada browser. Gunakan `Ctrl+C` pada terminal untuk menghentikan aplikasi.

Alamat loopback digunakan untuk pengujian lokal. Untuk demonstrasi online, gunakan URL Streamlit Community Cloud di bawah ini. Integrasi dan kontrol akses dari frontend perlu diuji secara terpisah.

#### 6.1 Deployment Streamlit Community Cloud

- [Dashboard online](https://bakas-motor-dashboard.streamlit.app/)
- [URL embed untuk Frontend](https://bakas-motor-dashboard.streamlit.app/?embed=true)
- Repository: `dellapswr/bakas-motor-inventory`, branch `main`.
- Entrypoint: `data-science/dashboard/app.py`; runtime Python 3.13.
- Dependensi cloud: `dashboard/requirements.txt`, konfigurasi tema `dashboard/.streamlit/config.toml`, dan [`packages.txt`](../packages.txt) pada root repository untuk libpq.
- `DASHBOARD_DATABASE_URL` dikonfigurasi melalui secret management platform menggunakan akun read-only. Nilai rahasia tidak disimpan dalam repository.
- Mode embed menyederhanakan tampilan; bukan mekanisme autentikasi. URL langsung tetap dapat diakses publik. Jangan gunakan data operasional aktual atau rahasia pada deployment demonstrasi ini.

Handover URL embed telah dilakukan. Integrasi iframe dan pengujian aplikasi utama secara online masih menunggu konfirmasi tim Full-Stack.

#### Cache dan pembaruan data

- Hasil analitik menggunakan cache Streamlit dengan TTL 300 detik (5 menit).
- Cache diperiksa saat interaksi atau rerun; TTL bukan mekanisme polling otomatis.
- Tombol **Perbarui Data** menghapus cache pemuatan dashboard dan memicu pemuatan snapshot baru.
- Waktu terakhir data berhasil dimuat ditampilkan dalam WITA (UTC+8).
- Apabila pemuatan gagal, dashboard menampilkan pesan kesalahan dan menghentikan proses tampilan, tanpa beralih diam-diam ke CSV.

### 7. Sumber data dan metodologi analitik

#### 7.1 Sumber data

| Tabel | Kolom yang digunakan |
| --- | --- |
| `categories` | `id`, `name` |
| `items` | `id`, `name`, `category_id`, `unit`, `stock`, `min_stock`, `cost_price`, `selling_price` |
| `transactions` | `id`, `item_id`, `type`, `quantity`, `total_cost`, `transaction_date` |

Stok saat ini berasal dari `items.stock`. Histori transaksi digunakan untuk analisis pergerakan dan estimasi kebutuhan, bukan untuk menghitung ulang stok saat ini. Nilai `transactions.total_cost` tidak diperlakukan sebagai pendapatan penjualan.

Dataset demonstrasi V2 merupakan data sintetis yang disusun berdasarkan karakteristik bisnis mitra. Snapshot pengujian mencakup 104 jenis barang, 4 kategori, dan 2.632 transaksi selama 60 hari kalender (25 September–23 November 2026). Angka ini merupakan baseline pengujian, bukan nilai tetap dalam aplikasi dan bukan data transaksi aktual bengkel.

#### 7.2 Indikator persediaan dan pergerakan

| Indikator | Definisi |
| --- | --- |
| Jenis barang | Jumlah ID barang unik. |
| Total stok | Jumlah stok saat ini seluruh barang. |
| Perlu restock | Jumlah jenis barang dengan stok saat ini ≤ batas minimum. |
| Stok aman | Jumlah jenis barang dengan stok saat ini > batas minimum. |
| Total IN / OUT | Jumlah kuantitas transaksi masuk / keluar per barang. |
| Fast-Moving | Total OUT positif dan lebih besar atau sama dengan median total OUT seluruh barang. |
| Slow-Moving | Barang yang tidak memenuhi kriteria Fast-Moving. |
| Hari histori | Selisih tanggal transaksi terakhir dan pertama, ditambah satu hari. |
| Rata-rata OUT harian | Total OUT per barang dibagi jumlah hari histori kalender. |
| Estimasi stok bertahan | Stok saat ini dibagi rata-rata OUT harian yang positif. |

Hari tanpa transaksi tetap termasuk dalam rentang histori kalender. Jika tidak ada histori transaksi, rata-rata OUT harian dan estimasi kebutuhan ditampilkan sebagai tidak tersedia. Jika rata-rata OUT tidak positif, estimasi stok bertahan juga tidak tersedia.

#### 7.3 Rekomendasi restock berbasis aturan

Perencanaan pembelian menggunakan horizon tujuh hari berdasarkan histori OUT yang tersedia.

```text
Kekurangan stok minimum = max(batas minimum - stok saat ini, 0)
Estimasi kebutuhan 7 hari = ceil(total OUT × 7 / hari histori)
Target stok = batas minimum + estimasi kebutuhan 7 hari
Jumlah beli = max(target stok - stok saat ini, 0), jika stok ≤ batas minimum
Jumlah beli = 0, jika stok > batas minimum
Estimasi biaya restock = jumlah beli × harga modal per satuan
```

Jika histori transaksi kosong, komponen kebutuhan dalam target stok dianggap nol sehingga target hanya menggunakan batas minimum. Jika stok habis tetapi jumlah beli hasil aturan nol, barang tetap diberi prioritas kritis untuk evaluasi manual. Barang yang stoknya tepat pada batas minimum tanpa kebutuhan positif juga memerlukan evaluasi manual.

| Rank | Tingkat urgensi | Kondisi |
| --- | --- | --- |
| 1 | Kritis - Perlu Evaluasi Segera | Stok = 0 |
| 2 | Prioritas Tinggi - Perlu Restock | Stok positif dan di bawah batas minimum |
| 3 | Perlu Restock - Batas Minimum | Stok positif dan sama dengan batas minimum |
| 4 | Normal (Belum Perlu) | Stok di atas batas minimum |

Urutan rekomendasi: rank urgensi menaik, estimasi stok bertahan menaik (nilai tidak tersedia di akhir pada kriteria ini), kekurangan stok minimum menurun, kemudian ID barang secara numerik menaik.

Contoh baseline: Kampas Rem Belakang Beat (ID 365) memiliki stok 4 Set, batas minimum 8 Set, estimasi kebutuhan tujuh hari 6 Set, target 14 Set, dan rekomendasi pembelian 10 Set. Dengan harga modal Rp89.000 per Set, estimasi biaya pembelian adalah Rp890.000.

Metode ini bukan prediksi Machine Learning, bukan pesanan pembelian otomatis, dan tidak menggantikan pertimbangan pemilik bengkel.

#### 7.4 Indikator finansial

| Indikator | Rumus |
| --- | --- |
| Nilai modal persediaan | Σ (stok saat ini × harga modal) |
| Potensi nilai jual | Σ (stok saat ini × harga jual) |
| Potensi laba kotor | Potensi nilai jual − nilai modal persediaan |
| Estimasi biaya restock | Σ (jumlah beli yang direkomendasikan × harga modal) |

Nilai finansial adalah estimasi berdasarkan snapshot persediaan, bukan omzet, laba bersih, atau laba terealisasi. Harga desimal dipertahankan dalam tampilan finansial. Nilai analitik bukan pengganti sistem akuntansi.

### 8. Validasi dan pengujian

Jalankan dari direktori `data-science/` dengan environment dan koneksi database yang telah dikonfigurasi:

```bash
python scripts/check_db_connection.py
python scripts/validate_database.py
python scripts/validate_analytics.py
```

- `check_db_connection.py`: koneksi aman, akun yang diharapkan, dan transaksi read-only.
- `validate_database.py`: hak akses terhadap tabel yang diperlukan, keberadaan kolom, kualitas data, dan konsistensi finansial. Tipe kolom, nullability, dan constraint tetap memerlukan pemeriksaan manual.
- `validate_analytics.py`: integritas DataFrame, konsistensi per barang, label urgensi, alasan rekomendasi, sorting, finansial, serta synthetic dan extended edge cases.

Perbandingan CSV menggunakan file lokal opsional `data/private/v2/processed/inventory_analytics.csv`. Status `PASS` berarti seluruh barang dan atribut yang dibandingkan cocok, `REVIEW` berarti terdapat perbedaan atau kondisi yang perlu ditinjau, dan `SKIP` berarti baseline lokal tidak tersedia. Perubahan data PostgreSQL yang sah dapat menyebabkan perbedaan baseline. Status CSV bersifat informatif dan bukan satu-satunya penentu kelulusan validasi analitik.

#### 8.1 Hasil pengujian lokal

Hasil final regression testing pada 13 Desember 2026:

| Pemeriksaan | Hasil |
| --- | --- |
| Dependensi Python | `pip check` tanpa konflik |
| Syntax validation | 7/7 file Python berhasil |
| Validasi kualitas data otomatis | 17/17 pemeriksaan lulus |
| `inventory_analytics` | 104 baris × 23 kolom |
| `restock_recommendations` | 104 baris × 28 kolom |
| Validasi logika per barang | 104/104 lulus |
| Konsistensi finansial | 4/4 lulus |
| Perbandingan CSV | 104/104 barang cocok, 0 perbedaan pada 10 atribut yang diuji |
| Synthetic dan extended edge cases | 14/14 lulus |
| Dashboard smoke testing | 6/6 lulus |

Smoke testing mencakup initial loading, konsistensi KPI, rekomendasi restock, pencarian, filter/reset, dan refresh manual. Hasil tersebut merupakan pengujian lokal, bukan hasil pengujian deployment atau integrasi autentikasi frontend.

#### 8.2 Hasil pengujian pascadeployment

Pengujian manual pada 13 Desember 2026 dilaporkan oleh pengembang dashboard sebagai berikut:

| Pemeriksaan | Hasil |
| --- | --- |
| Akses URL dashboard online | Lulus |
| Pemuatan data PostgreSQL | Lulus |
| Akses URL embed | Lulus |
| Profil/toolbar utama Streamlit tersembunyi pada mode embed | Lulus |
| Tampilan KPI persediaan | Lulus |
| Rekomendasi restock dan detail barang | Lulus |
| Indikator finansial | Lulus |
| Pencarian, filter, dan reset | Lulus |
| Refresh manual | Lulus |

**Ringkasan: 9/9 lulus berdasarkan pengujian manual pengembang.** Pengujian ini bukan pengujian independen oleh reviewer dan tidak mencakup iframe pada aplikasi utama atau autentikasi dashboard.

#### 8.3 Ringkasan baseline dashboard

| Indikator | Nilai |
| --- | ---: |
| Jenis barang | 104 |
| Total stok | 1.280 |
| Perlu restock | 11 |
| Stok aman | 93 |
| Jumlah pembelian yang direkomendasikan | 56 (5 Botol, 13 Pcs, 38 Set) |
| Estimasi biaya restock | Rp6.794.000 |
| Nilai modal persediaan | Rp155.882.000 |
| Potensi nilai jual | Rp195.542.000 |
| Potensi laba kotor | Rp39.660.000 |

Total kuantitas lintas satuan merupakan agregasi jumlah barang, bukan satuan fisik yang seragam. Gunakan rincian per satuan ketika merencanakan pembelian.

### 9. Keamanan dan keterbatasan

- Gunakan akun database read-only dengan hak minimum. Pemeriksaan izin pada tabel yang diperlukan bukan audit seluruh database.
- Simpan kredensial di konfigurasi lokal yang diabaikan Git atau secret management pada deployment. Rotasi kredensial jika terpapar.
- Cache Streamlit dapat digunakan bersama antarsesi. Deployment publik saat ini khusus demonstrasi dengan data sintetis. Autentikasi frontend dan mode embed tidak otomatis melindungi URL Streamlit langsung.
- Sebelum penggunaan data aktual, pisahkan lingkungan demonstrasi dari lingkungan operasional dan terapkan kontrol akses yang sesuai. Integrasi frontend serta kontrol akses HTTP dan WebSocket belum terverifikasi. Jangan mengekspos data rahasia melalui URL publik.
- Analisis menggunakan seluruh rentang histori yang tersedia, bukan rolling window, dan belum memodelkan lead time pemasok, musim, atau variasi permintaan.
- Klasifikasi Fast/Slow-Moving merupakan ukuran relatif terhadap median kuantitas OUT seluruh katalog, termasuk barang dengan satuan berbeda.
- Rekomendasi pembelian bersifat reaktif terhadap batas minimum. Barang di atas batas minimum tidak otomatis direkomendasikan meskipun histori menunjukkan permintaan tinggi.
- Dataset sintetis digunakan untuk demonstrasi dan validasi teknis; hasil tidak dapat dianggap sebagai pengukuran kinerja aktual bengkel.
- Grafik tren transaksi, visualisasi distribusi kategori, dan filter lokasi rak tidak termasuk ruang lingkup dashboard MVP saat ini.

### 10. Tim dan dokumentasi terkait

Komponen Data Science dikembangkan oleh anggota Data Science Specialist Team A26-CS209, mencakup persiapan data, analisis pergerakan persediaan, pengembangan Business Analytics Dashboard, dan integrasi database.

Lihat [README utama proyek](../README.md) untuk konteks proyek dan pembagian tanggung jawab tim, serta [AI Service](../ai-service/README.md) untuk dokumentasi layanan rekomendasi berbasis Machine Learning.

---

## Data Analysis Documentation (Adelia)

**Capstone Project Asah 2026 | Team A26-CS209**

The Data Science division supports the development of an inventory management and business analytics system for Bakas Motor. The work focuses on inventory data preparation, exploratory analysis, stock movement analysis, restock recommendations, and dashboard development.

### 1. Project Overview

The Data Science division consists of two main work areas:

- **Data Analysis — Adelia:** Synthetic dataset preparation, data wrangling, exploratory data analysis, inventory analytics, and rule-based restock recommendations.
- **Dashboard — Della:** Business analytics dashboard development using Streamlit, PostgreSQL integration, and inventory monitoring.

Both components support inventory management while maintaining separate data processing and application responsibilities.

### 2. Dataset Overview

Data Analysis uses Synthetic Dataset V2, prepared for development, analysis, and demonstration purposes.

| Description | Total |
|---|---:|
| Sparepart items (SKU) | 104 |
| Transactions | 2,632 |
| Product categories | 4 |
| Observation period | 60 days |
| Observation dates | 25 September–23 November 2026 |
| Total quantity IN | 2,949 |
| Total quantity OUT | 2,629 |

The dataset covers four product categories:

- Engine Oil
- Brake Pads
- Tires
- Batteries

The dataset is synthetic and does not represent actual confidential transaction records from the business partner.

### 3. Data Analysis Workflow

The Data Analysis process includes:

1. **Data Generation:** Preparing synthetic master item, inventory summary, and transaction datasets.
2. **Data Validation and Wrangling:** Checking missing values, duplicate records, and data consistency.
3. **Exploratory Data Analysis:** Exploring inventory distribution and transaction movements.
4. **Inventory Analytics:** Analyzing current stock, daily outflow, and inventory conditions.
5. **Movement Classification:** Categorizing spareparts into Fast-Moving and Slow-Moving.
6. **Restock Recommendation:** Calculating recommended order quantities, estimated costs, and urgency levels.
7. **Data Visualization:** Producing charts to support inventory analysis.

### 4. Data Analysis Results

Based on Synthetic Dataset V2:

| Indicator | Result |
|---|---:|
| Fast-Moving items | 53 SKU |
| Slow-Moving items | 51 SKU |
| Items requiring restock | 11 SKU |
| Safe stock items | 93 SKU |
| Average supplier lead time | 0.52 days |
| Estimated restock cost | Rp12,603,000 |

The movement classification uses the median (Q50) of total outgoing quantities during the observation period.

The restock recommendation selects items whose current stock is at or below the minimum threshold. Recommended order quantity is `normal_stock_capacity - current_stock`. Movement and supplier lead time provide supporting information; no usage buffer or lead-time quantity is added to the order quantity in Dataset V2. See [EDA notebook](notebooks/01_eda_calibrated_inventory.ipynb), section 9.

The recommendation is rule-based and does not represent an automated purchase order or machine learning demand forecast.

### 5. Dashboard Analytics

The Dashboard component provides business analytics and inventory monitoring through Streamlit.

**Technology:**
- Python
- Streamlit
- Pandas
- NumPy
- PostgreSQL (Neon)
- Psycopg 3

The dashboard retrieves operational inventory data directly from PostgreSQL using a read-only connection.

Its main features include:

- Inventory overview and stock monitoring.
- Fast-Moving and Slow-Moving classification.
- Restock recommendations.
- Inventory financial indicators.
- Item search and filtering.
- Data refresh and loading metadata.

The dashboard uses PostgreSQL as its operational data source. Synthetic CSV datasets are retained for development, demonstration, analysis, and validation.

### 6. Project Structure

```text
data-science/
│
├── dashboard/                 # Streamlit dashboard (Della)
│
├── data/
│   ├── synthetic/             # Synthetic Dataset V2
│   └── processed/             # Processed analytical datasets
│
├── notebooks/
│   ├── 01_eda_calibrated_inventory.ipynb
│   └── 02_data_wrangling.ipynb
│
├── scripts/
│   ├── generate_data.py
│   ├── analyze_inventory.py
│   ├── restock_recommender.py
│   └── visualize_eda.py
│
├── docs/
│   ├── data_dictionary.md
│   └── database_mapping.md
│
├── reports/
│   └── figures/               # EDA visualizations
│
└── README.md
```

### 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and application development |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Jupyter Notebook | Exploratory data analysis |
| Matplotlib | Data visualization |
| Streamlit | Dashboard development |
| PostgreSQL | Operational database |
| Psycopg 3 | PostgreSQL connectivity |

### 8. Installation and Usage

Run commands from the `data-science/` directory.

#### Data Analysis

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Run inventory analysis:

```bash
python scripts/analyze_inventory.py
```

Generate restock recommendations:

```bash
python scripts/restock_recommender.py
```

Generate EDA visualizations:

```bash
python scripts/visualize_eda.py
```

The resulting analytical CSV files are stored in `data/processed/`, while visualizations are stored in `reports/figures/`.

The committed synthetic CSV files can be used directly. `scripts/generate_data.py` is the dataset generation artifact; do not regenerate or overwrite the shared baseline merely to review the results. The [data wrangling notebook](notebooks/02_data_wrangling.ipynb) documents stock reconciliation and daily outflow construction. The [EDA notebook](notebooks/01_eda_calibrated_inventory.ipynb) documents the exploratory analysis. Jupyter and Matplotlib are used by the analysis component; ensure they are available in the analysis environment. A fresh installation of all analysis dependencies has not been independently verified.

#### Dashboard

Dashboard setup uses the Conda environment and database configuration documented in the dashboard documentation.

The database connection must be configured using an approved read-only credential. Never upload `.env` files or actual database credentials to GitHub.

### 9. Documentation

Additional documentation is available in the `docs/` directory:

- `data_dictionary.md` — Dataset fields and descriptions.
- `database_mapping.md` — Mapping between analytical datasets and the PostgreSQL database structure.

The `notebooks/` directory contains the data analysis process, while `reports/figures/` contains the generated visualizations.

### 10. Limitations

- The synthetic dataset is intended for development and demonstration.
- The observation period covers 60 simulated days.
- Movement classification is based on historical outgoing quantities.
- Restock recommendations use predefined inventory rules.
- Actual operational results may differ from synthetic analysis.
- The dashboard and Data Analysis components may produce different restock estimates because their target-stock rules and data sources differ. See the shared comparison above; the difference is not evidence of realized savings.

---

**Bakas Motor — Data Science Division**
**Team A26-CS209 | Asah 2026**
