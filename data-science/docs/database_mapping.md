# DATABASE MAPPING
## Bakas Motor — Data Science Dataset V2 to PostgreSQL

**Project:** A26-CS209 – Asah 2026  
**Division:** Data Science  
**Dataset:** Bakas Motor Inventory Dataset V2  
**Data Type:** `SYNTHETIC_DUMMY`  
**Database:** PostgreSQL  
**Reference:** ERD final dan Kontrak API Bakas Motor

---

## 1. Tujuan Dokumen

Dokumen ini menjelaskan pemetaan antara Dataset V2 yang digunakan oleh Data Science dan struktur tabel PostgreSQL pada aplikasi Bakas Motor.

Dataset V2 tetap menjadi sumber untuk dokumentasi, analisis, dan pengujian Data Science. Struktur PostgreSQL mengikuti ERD final yang dikelola oleh tim Full Stack. Oleh karena itu, nama kolom pada dataset tidak harus sama persis dengan nama kolom database.

Pemetaan ini digunakan sebagai acuan koordinasi agar data yang disiapkan Data Science dapat dipahami oleh tim Backend, Dashboard, dan Gen AI tanpa mengubah struktur database yang telah disepakati.

## 2. Prinsip Pemetaan

1. Dataset V2 tetap disimpan sebagai data sintetis dan tidak ditimpa hanya untuk menyesuaikan ERD.
2. PostgreSQL mengikuti struktur tabel dan tipe data pada ERD final.
3. Kode `item_id` sintetis perlu dipetakan ke `items.id` melalui tabel referensi saat proses integrasi.
4. Nama kategori pada dataset perlu dicocokkan dengan `categories.id`.
5. Kolom yang tidak tersedia pada ERD tidak boleh dipaksakan masuk ke tabel PostgreSQL.
6. Nilai yang memang tidak berlaku, seperti `order_date` pada transaksi OUT, tidak boleh diisi dengan nilai buatan.
7. Transformasi data dilakukan pada proses integrasi atau layer aplikasi, bukan dengan mengubah dataset sumber secara sembarangan.

---

## 3. Pemetaan Master Barang

Sumber: `data/synthetic/synthetic_sparepart_items.csv`

| Dataset V2 | PostgreSQL `items` | Aturan Pemetaan |
|---|---|---|
| `item_id` | `id` | Kode SKU sintetis dipetakan ke ID integer database melalui tabel referensi. Jangan mengubah kode SKU menjadi angka secara langsung. |
| `item_name` | `name` | Nama barang dipetakan langsung. |
| `category` | `category_id` | Nama kategori dicocokkan dengan `categories.name`, lalu gunakan ID kategori yang sesuai. |
| `unit` | `unit` | Dipetakan langsung setelah memastikan nilai sesuai batas kolom. |
| `opening_stock` | — | Tidak memiliki kolom khusus pada tabel `items`. Digunakan sebagai informasi awal simulasi, bukan kolom database. |
| `normal_stock_capacity` | — | Tidak tersedia pada tabel `items` ERD final. Jangan menambahkan kolom sendiri. |
| `min_stock_threshold` | `min_stock` | Dipetakan sebagai batas minimum stok. |
| `cost_price` | `cost_price` | Dipetakan sebagai harga modal per unit. |
| `selling_price` | `selling_price` | Dipetakan langsung. |
| `rack_location` | — | Tidak digunakan karena tidak tersedia pada tabel `items` ERD final. |
| `data_source_type` | — | Metadata dataset sintetis, tidak termasuk kolom tabel `items`. |

### Catatan ID Barang

Dataset menggunakan kode SKU seperti `SPR-0001` sebagai identitas barang. PostgreSQL menggunakan `items.id` bertipe `SERIAL` sebagai primary key.

Keduanya memiliki fungsi identifikasi yang berbeda. Karena itu, proses integrasi harus menyediakan pemetaan antara kode SKU dataset dan ID barang yang dihasilkan database.

Contoh ilustrasi:

| SKU Dataset | PostgreSQL `items.id` |
|---|---:|
| `SPR-0001` | ID hasil pencatatan database |
| `SPR-0002` | ID hasil pencatatan database |
| `SPR-0003` | ID hasil pencatatan database |

Angka ID tidak ditentukan oleh Data Science dan harus diperoleh dari hasil penyimpanan atau query database. Contoh ini bukan ID aktual.

### Catatan Kategori

Dataset menyimpan kategori dalam bentuk teks, misalnya `Oli Mesin`, `Kampas Rem`, `Ban`, dan `Aki`. Database menyimpan kategori pada tabel `categories` dengan kolom `id` dan `name`.

Saat integrasi, nama kategori dicocokkan dengan `categories.name`. Kontrak API juga menjelaskan bahwa kategori dapat dibuat otomatis ketika barang dibuat atau diperbarui menggunakan `category_name`.

---

## 4. Pemetaan Riwayat Transaksi

Sumber: `data/synthetic/synthetic_sparepart_transactions.csv`

| Dataset V2 | PostgreSQL `transactions` | Aturan Pemetaan |
|---|---|---|
| `transaction_id` | `id` | ID transaksi database dibuat oleh PostgreSQL; ID sintetis hanya untuk identifikasi pada dataset. |
| `item_id` | `item_id` | Kode SKU harus dicocokkan ke `items.id` integer melalui tabel referensi. |
| `tx_date` | `transaction_date` | Dipetakan sebagai tanggal transaksi. |
| `tx_type` | `type` | Nilai `IN` atau `OUT` dipertahankan. |
| `quantity` | `quantity` | Dipetakan langsung sebagai integer positif. |
| `tx_source` | — | Tidak memiliki kolom tersendiri pada tabel `transactions` ERD final. Informasi sumber transaksi hanya dipertahankan pada dataset atau layer analisis jika diperlukan. |
| `order_date` | — | Tidak tersedia pada tabel `transactions` ERD final. |
| `lead_time_days` | — | Tidak tersedia pada tabel `transactions` ERD final. |
| — | `user_id` | Diisi oleh konteks pengguna yang melakukan transaksi melalui aplikasi; bukan berasal dari dataset sintetis. |
| — | `total_cost` | Mengikuti aturan perhitungan Backend dan kontrak API. |
| — | `created_at` | Dibuat otomatis oleh database. |
| — | `updated_at` | Dikelola oleh database atau mekanisme aplikasi. |

### 4.1 Penyesuaian Tipe Transaksi

Nilai `tx_type` pada dataset dipetakan langsung ke kolom `type`:

- `IN`: barang masuk dari pembelian supplier.
- `OUT`: barang keluar karena penjualan langsung atau pemakaian servis.

Dataset membedakan sumber barang keluar melalui `tx_source`, sedangkan tabel `transactions` pada ERD final tidak memiliki kolom khusus untuk membedakan kedua sumber tersebut.

Jangan membuat kolom baru pada PostgreSQL tanpa persetujuan tim Backend.

### 4.2 Penyesuaian Total Cost

Kolom `total_cost` pada PostgreSQL mengikuti aturan kontrak API:

**Transaksi IN**

`total_cost` merupakan total biaya pembelian untuk item yang diproses. Jika menggunakan data sintetis, nilai awal dapat dihitung dari:

`total_cost = quantity × cost_price`

Perlu dipastikan bahwa `cost_price` yang digunakan merupakan harga modal per unit yang sesuai dengan transaksi simulasi. Backend kemudian memperbarui harga modal menggunakan metode weighted average costing sesuai kontrak API.

**Transaksi OUT**

Backend menghitung `total_cost` berdasarkan:

`total_cost = quantity × cost_price`

Pada transaksi OUT, nilai dihitung menggunakan harga modal saat ini yang tersimpan pada database. Nilai `total_cost` tidak perlu dibuat sebagai input dari dataset untuk menggantikan perhitungan Backend.

### 4.3 Penanganan `order_date` dan `lead_time_days`

Kedua kolom tersebut merupakan informasi tambahan pada dataset sintetis untuk analisis lead time supplier.

Keduanya tidak memiliki kolom langsung pada tabel `transactions` ERD final. Nilai tersebut tetap dapat digunakan dalam analisis Data Science dan dokumentasi simulasi, tetapi tidak boleh dianggap sebagai atribut database yang sudah tersedia.

---

## 5. Pemetaan Output Hasil Pengolahan

File pada `data/processed/` merupakan output analisis, bukan tabel PostgreSQL yang otomatis harus dibuat satu per satu.

| File Output | Informasi Utama | Pemanfaatan |
|---|---|---|
| `inventory_analytics.csv` | Stok terkini, perputaran barang, rata-rata barang keluar, status restock | Validasi hasil analisis dan referensi Data Science |
| `category_summary.csv` | Ringkasan SKU dan stok berdasarkan kategori | Analisis kategori dan referensi dashboard |
| `rack_location_summary.csv` | Ringkasan berdasarkan lokasi rak pada simulasi | Analisis tambahan dataset sintetis; bukan sumber kolom database final |
| `daily_movement_trend.csv` | Total barang masuk dan keluar per tanggal | Analisis tren mutasi |
| `daily_outflow.csv` | Barang keluar per SKU per tanggal | Histori pergerakan dan analisis kebutuhan barang |
| `critical_restock_items.csv` | Daftar barang yang perlu restock | Pemeriksaan hasil analisis |
| `restock_recommendations.csv` | Jumlah rekomendasi, urgensi, skor prioritas, dan estimasi biaya | Dokumentasi dan validasi rekomendasi Data Science |

Output tersebut tidak otomatis menjadi tabel permanen pada PostgreSQL. Data dashboard final direncanakan mengambil data langsung dari database sesuai koordinasi dengan Della, sedangkan hasil pengolahan Data Science tetap digunakan untuk dokumentasi dan validasi.

---

## 6. Hubungan dengan Tabel ERD Final

ERD final terdiri dari tujuh tabel domain:

| Tabel | Fungsi | Keterkaitan dengan Data Science |
|---|---|---|
| `users` | Data pengguna dan peran | `user_id` pada transaksi berasal dari pengguna aplikasi. |
| `refresh_tokens` | Penyimpanan hash refresh token | Tidak menjadi sumber analisis persediaan. |
| `categories` | Master kategori barang | Referensi pemetaan kolom `category`. |
| `items` | Master barang dan kondisi stok | Sumber informasi barang, stok, batas minimum, dan harga. |
| `transactions` | Riwayat mutasi barang IN dan OUT | Sumber utama perhitungan pergerakan barang. |
| `ai_recommendation_logs` | Riwayat rekomendasi AI | Menyimpan hasil rekomendasi sesuai implementasi layanan AI. |
| `ai_chat_logs` | Riwayat percakapan AI | Tidak menjadi sumber analisis persediaan. |

Histori barang keluar harian 28 hari untuk kebutuhan layanan AI dihitung dari tabel `transactions`, bukan disimpan sebagai tabel terpisah pada ERD.

---

## 7. Hal yang Perlu Diperhatikan Saat Integrasi

1. Jangan mengubah `item_id` sintetis menjadi integer secara langsung. Gunakan pemetaan SKU ke ID database.
2. Jangan mengirim `rack_location` sebagai kolom tabel `items` karena tidak terdapat pada ERD final.
3. Jangan menganggap `normal_stock_capacity`, `order_date`, `lead_time_days`, atau `tx_source` sebagai kolom PostgreSQL yang sudah tersedia.
4. Pastikan `category` dicocokkan dengan tabel `categories`.
5. Pastikan transaksi OUT tidak mengurangi stok hingga bernilai negatif.
6. Pastikan transaksi IN dan OUT menggunakan satu tipe mutasi pada setiap request sesuai kontrak API.
7. Untuk transaksi IN, pastikan `total_cost` merupakan total biaya pembelian, bukan sekadar harga modal per unit.
8. Jangan mengubah atau mengunggah data aktual maupun informasi rahasia pemilik bengkel.
9. Koordinasikan perubahan kontrak data dengan Rio dan Gozali sebelum melakukan perubahan pada script integrasi.

---

## 8. Batas Tanggung Jawab Data Science

Bagian Data Science bertanggung jawab menyiapkan dataset sintetis, melakukan data wrangling, analisis perputaran barang, analisis persediaan, serta menghasilkan rekomendasi restock sesuai metode yang telah didokumentasikan.

Pembuatan primary key database, pengelolaan relasi foreign key, penyimpanan transaksi, dan perubahan stok operasional mengikuti implementasi Backend.

Dengan pemisahan tersebut, proses analisis Data Science tetap dapat berjalan tanpa mengubah struktur database atau mengganggu pekerjaan anggota tim lainnya.

---

**Dokumen:** Database Mapping — Bakas Motor Dataset V2  
**Division:** Data Science  
**Program:** Asah 2026  
**Project ID:** A26-CS209
