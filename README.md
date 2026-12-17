# 🏍️ Bakas Motor Inventory Management System

![Capstone Asah 2026](https://img.shields.io/badge/Capstone-Asah%202026-173B56?style=flat-square)
[![Tim A26-CS209](https://img.shields.io/badge/Tim-A26--CS209-C45219?style=flat-square)](#tim-a26-cs209)
![Tahap MVP](https://img.shields.io/badge/Tahap-MVP-08776D?style=flat-square)

**Pengembangan Aplikasi Manajemen Persediaan Berbasis Web untuk Meningkatkan Efisiensi Operasional Bengkel Bakas Motor**

Capstone Project Asah 2026 · Tim A26-CS209 · Dipimpin oleh Dicoding dan didukung oleh GoTo

[**Buka aplikasi web**](https://bakas-motor-frontend.vercel.app/login) · [**Lihat dashboard tanpa login**](https://bakas-motor-dashboard.streamlit.app/) · [**Panduan penggunaan**](#mencoba-aplikasi)

[Fitur](#fitur-utama) · [Arsitektur](#arsitektur-sistem) · [Data dan hasil](#data-dan-hasil) · [Model](#model-prediksi) · [Instalasi](#instalasi-lokal) · [Pengujian](#pengujian) · [Deployment](#deployment-dan-akses-demo) · [Dokumentasi](#dokumentasi) · [Tim](#tim-a26-cs209)

## Tentang proyek

Petugas Bakas Motor di Denpasar, Bali, mencatat persediaan suku cadang secara manual. Untuk menyusun daftar belanja, pemilik bengkel perlu mencocokkan sisa stok dengan riwayat barang keluar. Dua jenis kampas rem bisa sama-sama tersisa empat set, tetapi salah satunya mungkin habis jauh lebih cepat.

Aplikasi ini membantu petugas mencatat barang masuk dan keluar. Dari catatan itu, pemilik bengkel dapat menentukan **barang mana yang perlu dibeli lebih dulu, berapa banyak, dan berapa biayanya**. Dashboard merangkum kondisi stok, sementara model memprediksi kebutuhan tujuh hari ke depan.

> **Demo menggunakan data sintetis.** Data awal memuat 104 jenis suku cadang dan 2.632 transaksi simulasi selama 60 hari. Angka dapat berubah setelah ada transaksi baru.
>
> Dashboard bisa dibuka langsung. Untuk mencoba aplikasi web, minta akun demo kepada tim melalui kanal pribadi.

## Fitur utama

### Mencatat persediaan dan transaksi · Full-stack

Setelah masuk, petugas dapat mencari suku cadang berdasarkan nama, menyaring daftar menurut kategori, serta menambah atau memperbarui data barang di **Inventaris**. Label **Menipis** muncul ketika stok mencapai atau berada di bawah batas minimum.

Di **Transaksi**, petugas dapat mencatat beberapa barang sekaligus. Setiap kali petugas menyimpan transaksi, aplikasi memperbarui stok di PostgreSQL. Saat barang masuk, aplikasi menghitung ulang harga modal rata-rata tertimbang. Saat barang keluar, aplikasi menolak jumlah yang melebihi stok tersedia.

### Menentukan prioritas pembelian · Data Science

**Dashboard Persediaan** menampilkan kondisi stok dan daftar prioritas pembelian. Pemilik dapat menyaring barang berdasarkan kategori, satuan, kondisi stok, dan kecepatan perputaran. Filter **Pergerakan Barang** menampilkan dua kelompok, **Pergerakan Cepat** dan **Pergerakan Lambat**. Barang masuk kelompok cepat jika jumlah unit yang keluar lebih dari nol dan mencapai atau melebihi median seluruh barang selama periode pengamatan.

Saat stok mencapai batas minimum atau lebih rendah, dashboard menggunakan rata-rata barang keluar per hari untuk memperkirakan kebutuhan tujuh hari ke depan. Pemilik dapat meninjau perkiraan sisa hari persediaan, jumlah yang perlu dibeli, dan estimasi modal pembelian. Ringkasan finansial menampilkan nilai modal, potensi nilai jual, dan potensi laba kotor jika seluruh stok terjual pada harga yang tercatat.

### Meninjau rekomendasi dan bertanya · Gen AI

Di **Rekomendasi AI** atau **Restock AI** pada ponsel, pemilik memilih tanggal acuan. Model Poisson Regression memperkirakan kebutuhan tujuh hari berdasarkan kategori dan riwayat barang keluar selama 28 hari. Aplikasi menggunakan prediksi tersebut bersama stok saat ini dan batas minimum untuk menyarankan jumlah pembelian serta menentukan prioritas.

Gemini membantu menjelaskan rekomendasi terpilih. Melalui **Asisten Stok**, pengguna dapat bertanya, misalnya, “Apa arti stok minimum dan kapan saya perlu memesan lagi?” Untuk melihat jumlah barang yang tersedia saat ini, buka **Inventaris**. Asisten tidak membaca stok langsung dari database.

## Mencoba aplikasi

**Tanpa akun.** Buka [Dashboard Persediaan](https://bakas-motor-dashboard.streamlit.app/). Gulir ke **Eksplorasi Data Persediaan**, lalu pilih **Perlu Dibeli** pada filter **Kondisi Stok**. Ketik nama barang di **Cari barang**. Filter hanya mengubah tabel eksplorasi. Untuk melihat saran pembelian, pilih barang dari **Detail Rekomendasi Pembelian** di atasnya.

**Dengan akun.** Coba alur berikut pada database uji yang baru diisi dengan Dataset V2. Untuk menjalankannya di komputer sendiri, ikuti [instalasi lokal](#instalasi-lokal). Periksa rekomendasi sebelum mencatat transaksi agar hasilnya sesuai dengan [contoh perhitungan](#contoh-perhitungan).

| Langkah | Tindakan | Hasil yang diperiksa |
| --- | --- | --- |
| 1. Inventaris | Masuk dan cari **Kampas Rem Belakang Beat**. | Stok awal 4 set, batas minimum 8 set, dan status **Menipis**. |
| 2. Dashboard | Klik **Perbarui Data**. Pilih barang yang sama di **Detail Rekomendasi Pembelian**. | Prioritas tinggi dengan saran pembelian 10 set dan estimasi biaya Rp890.000. |
| 3. Rekomendasi AI | Pilih **23 November 2026** lalu tekan **Buat Rekomendasi**. | Dengan model bawaan aktif, saran untuk barang ini adalah 10 set dengan prioritas tinggi. |
| 4. Asisten Stok | Jika Gemini aktif, buka ikon asisten di halaman rekomendasi dan tanyakan arti stok minimum. | Asisten menjawab sesuai konteks persediaan. |
| 5. Barang masuk | Di **Transaksi**, pilih **Barang Masuk**. Isi 1 set dengan total biaya Rp89.000, lalu simpan. | Stok bertambah dari 4 menjadi 5 set. Harga modal rata-rata tetap Rp89.000 per set. |
| 6. Barang keluar | Pilih **Barang Keluar**. Catat 1 set, simpan, lalu muat ulang **Inventaris**. | Stok kembali menjadi 4 set dan tetap terlihat setelah halaman dimuat ulang. |

Tanggal acuan mengatur periode riwayat barang keluar yang dianalisis. Stok dan harga mengikuti data barang terkini. Dashboard menyimpan data dalam cache selama lima menit. Gunakan **Perbarui Data** untuk membaca ulang database.

## Arsitektur sistem

Aplikasi React mengirim transaksi dan permintaan AI ke backend Express. Halaman **Dashboard** menyematkan Streamlit melalui `iframe`. Express dan Streamlit mengakses database PostgreSQL yang sama dengan hak akses berbeda.

```mermaid
flowchart TD
    WEB["Aplikasi React"] -->|REST API| API["Backend Express"]
    WEB -->|iframe| DASH["Dashboard Streamlit"]
    API -->|Rekomendasi dan chat| AI["Layanan FastAPI"]
    API -->|Baca dan tulis| DB[("PostgreSQL")]
    DASH -->|Hanya baca| DB
    AI -->|Prediksi| MODEL["Poisson Regression"]
    AI -->|Penjelasan dan chat| GEM["Gemini"]
```

### Dari transaksi ke rekomendasi

1. **Petugas mencatat barang keluar.** Express memeriksa ketersediaan stok, memperbarui jumlah barang, dan menyimpan riwayatnya dalam [satu transaksi database](backend/src/services/transactions/repositories/transaction-repositories.js). Jika satu barang dalam daftar gagal diproses, seluruh perubahan pada transaksi itu dibatalkan.
2. **Pemilik memeriksa dashboard.** Dengan akun khusus baca, Streamlit [mengambil data](data-science/dashboard/database_loader.py) dari tabel `categories`, `items`, dan `transactions`. Tombol **Perbarui Data** memuat ulang data tanpa menunggu cache lima menit berakhir.
3. **Pemilik meminta rekomendasi.** [Express](backend/src/services/ai/controller/ai-controller.js) menyusun riwayat barang keluar selama 28 hari hingga tanggal acuan, lalu mengirimkannya ke [FastAPI](ai-service/app/main.py). Model memprediksi kebutuhan tujuh hari. Aturan persediaan menentukan jumlah dan prioritas pembelian. Express menghitung estimasi biaya dan menyimpan hasilnya.

Saat pengguna membuka **Asisten Stok** dan mengirim pertanyaan, Express hanya meneruskan isi pesan ke FastAPI. Gemini menjawab pertanyaan dan juga dapat menjelaskan rekomendasi terpilih. Jika Gemini tidak tersedia, aplikasi tetap dapat menampilkan angka rekomendasi.

## Teknologi yang digunakan

| Komponen | Teknologi utama | Peran |
| --- | --- | --- |
| [Antarmuka web](frontend/package.json) | React, Vite, React Router, CSS, Fetch API | Menampilkan halaman aplikasi dan mengirim permintaan ke Express. |
| [Backend](backend/package.json) | Node.js, Express, JWT, Joi | Mengelola sesi, memvalidasi masukan, dan menghubungkan aplikasi dengan layanan AI. |
| [Penyimpanan](backend/migrations/) | PostgreSQL, `pg`, node-pg-migrate | Menyimpan data pengguna, barang, transaksi, dan riwayat AI serta mengelola perubahan skema. |
| [Analisis data](data-science/environment.yml) | Python, Jupyter, pandas, NumPy, Matplotlib, Seaborn | Memeriksa Dataset V2, menganalisis perputaran barang, dan membuat visualisasi eksploratif. |
| [Dashboard](data-science/dashboard/requirements.txt) | Streamlit, pandas, NumPy, Psycopg | Membaca data PostgreSQL dan menghitung indikator stok, prioritas pembelian, dan nilai persediaan. |
| [Prediksi dan Gen AI](ai-service/requirements.txt) | FastAPI, Uvicorn, scikit-learn, joblib, Google Gen AI SDK | Memuat model, melayani prediksi, serta menyediakan penjelasan dan percakapan melalui Gemini. |

## Struktur repositori

| Folder | Kode dan dokumentasi |
| --- | --- |
| [frontend/](frontend/) | [Rute halaman](frontend/src/App.jsx) · [Klien API](frontend/src/api/client.js) · [Integrasi Streamlit](frontend/src/pages/dashboard-page.jsx) |
| [backend/](backend/) | [Server](backend/src/server.js) · [Rute API](backend/src/routes/index.js) · [Data demo](backend/data/synthetic/) · [Koleksi Postman](backend/postman/) |
| [data-science/](data-science/) | [Dataset](data-science/data/) · [Notebook analisis](data-science/notebooks/) · [Dashboard](data-science/dashboard/app.py) · [Validasi analitik](data-science/scripts/validate_analytics.py) |
| [ai-service/](ai-service/) | [Pelatihan model](ai-service/notebooks/02_modeling.ipynb) · [Layanan prediksi](ai-service/app/model_service.py) · [Aturan pembelian](ai-service/app/restock_rules.py) · [Evaluasi](ai-service/reports/) |
| [docs/](docs/) | [Rancangan antarmuka](docs/Bakas-Motor-UI-%20Mock-up%20Design.pdf) · [Diagram relasi entitas](docs/dokumentasi-erd-bakas-motor.docx) |

## Data dan hasil

Tim Data Science menyusun [Dataset V2](data-science/data/synthetic/) berdasarkan wawancara dengan pemilik Bakas Motor. Tim menggunakan data sintetis berlabel `SYNTHETIC_DUMMY` untuk menjaga kerahasiaan transaksi bengkel. Pola pemesanan dan waktu kedatangan barang mengacu pada [keterangan pemilik](ai-service/README.md#2-data-dan-sumber). Angka berikut menggambarkan simulasi.

Satu **SKU** (*Stock Keeping Unit*) mewakili satu jenis atau varian barang. Dalam Dataset V2, `SPR-0039` adalah kode untuk Kampas Rem Belakang Beat. Stok 4 set tetap dihitung sebagai satu SKU. Di aplikasi, gunakan nama barang untuk mencocokkannya dengan data simulasi karena PostgreSQL memakai ID numerik.

Simulasi mencakup **104 SKU** selama 60 hari, dari 25 September hingga 23 November 2026. Kategori oli mesin, kampas rem, ban, dan aki masing-masing mencakup 26 SKU. Dari **2.632 transaksi**, tim mencatat 324 transaksi barang masuk dan 2.308 transaksi barang keluar. Barang keluar mencakup penjualan langsung dan pemakaian saat servis.

### Temuan persediaan

**Barang apa yang perlu dibeli lebih dulu?** Pemilik bisa mulai dengan memeriksa kampas rem. Enam dari sebelas jenis barang yang perlu dibeli pada akhir simulasi termasuk kategori ini.

- **11 SKU perlu dibeli kembali.** Stok 6 SKU berada di bawah batas minimum dan 5 SKU tepat di batas minimum. Stok 93 SKU lainnya masih aman.
- **53 SKU bergerak cepat dan 51 bergerak lambat.** Median jumlah barang keluar per SKU selama 60 hari adalah 24. Tim mengelompokkan SKU dengan jumlah keluar minimal 24 sebagai *Fast-Moving* dan sisanya sebagai *Slow-Moving*.
- **Tiga dari 11 SKU yang perlu dibeli tergolong lambat bergerak.** Agar ketiganya ikut diperiksa, pemilik dapat memilih **Perlu Dibeli** pada filter **Kondisi Stok** dan membiarkan filter **Pergerakan Barang** mencakup semua barang.

**Berapa anggaran pembeliannya?** Berdasarkan harga modal dan aturan dashboard, pembelian 5 botol, 13 pcs, dan 38 set membutuhkan sekitar **Rp6.794.000**. Lihat [ringkasan hasil perhitungan dashboard](data-science/README.md#83-ringkasan-baseline-dashboard).

![Hasil simulasi per kategori. Kampas rem mencatat 939 unit keluar dan 6 SKU yang perlu dibeli kembali.](data-science/reports/figures/02_category_out_and_restock.png)

Grafik kiri menunjukkan jumlah barang keluar selama 60 hari dalam satuan masing-masing kategori. Grafik kanan menghitung jenis barang yang perlu dibeli pada akhir periode.

[Kamus data](data-science/docs/data_dictionary.md) · [Analisis per SKU](data-science/data/processed/inventory_analytics.csv) · [Ringkasan kategori](data-science/data/processed/category_summary.csv) · [Daftar 11 SKU](data-science/data/processed/critical_restock_items.csv)

### Contoh perhitungan

Dalam simulasi Dataset V2 per 23 November 2026, stok **Kampas Rem Belakang Beat** (`SPR-0039`) tersisa **4 set** dengan batas minimum **8 set**. Untuk menentukan jumlah pembelian, tim membandingkan tiga cara menetapkan target stok.

| Sumber | Dasar perhitungan | Saran pembelian |
| --- | --- | ---: |
| [Analisis awal Dataset V2](data-science/data/processed/restock_recommendations.csv) | Kapasitas normal 16 set dikurangi 4 set yang tersedia. | **12 set** |
| [Dashboard Persediaan](data-science/dashboard/analytics_transformer.py) | Selama 60 hari, 45 set keluar. Perkiraan tujuh hari sebesar 5,25 set dibulatkan ke atas menjadi 6 set. Target stok 8 + 6 = 14 set. Setelah dikurangi stok saat ini, tersisa 10 set yang perlu dibeli. | **10 set** |
| [Rekomendasi AI](ai-service/reports/restock_ai_vs_aturan_ds.csv) | Prediksi model sebesar 5,04 set ditambah batas minimum 8 set, lalu dikurangi stok 4 set. [Aturan pembelian](ai-service/app/restock_rules.py) membulatkan 9,04 set ke atas. | **10 set** |

Pada harga modal Rp89.000 per set, pembelian 10 set diperkirakan membutuhkan **Rp890.000**. Dashboard dan model menghasilkan jumlah yang sama untuk contoh ini meskipun perkiraan kebutuhannya berbeda. Pemilik dapat menyesuaikan jumlah akhir dengan anggaran dan pesanan yang sedang dalam perjalanan.

### Model prediksi

Tim melatih model untuk memperkirakan **jumlah barang keluar per SKU selama tujuh hari ke depan**. Data barang dan transaksi pada [salinan untuk pelatihan](ai-service/data/ds_dataset/) sama dengan [data sumber](data-science/data/synthetic/).

[Berkas model di repositori](ai-service/models/restock_model.joblib) · [Buka model di Google Drive](https://drive.google.com/file/d/1dWAjXfYkOSPRYYScbK0tSt7ZZQa6UWOb/view?usp=drive_link) · [Folder model tim](https://drive.google.com/drive/folders/1Kf43CuF8BbO-5rPEXC6gsJeY-B96IHNF?usp=drive_link)

#### Persiapan data

Tim memeriksa ID ganda, tanggal, kuantitas, dan kecocokan kode barang. Seluruh baris transaksi dipertahankan. Hasil hitung ulang `stok awal + barang masuk − barang keluar` sesuai dengan stok akhir Dataset V2 untuk **104 dari 104 SKU**.

Untuk setiap SKU, tim menjumlahkan penjualan langsung dan pemakaian servis per hari. Dari 6.240 pasangan SKU dan tanggal, 4.172 tidak mencatat barang keluar. Tim mengisi nilai tersebut dengan nol agar riwayat tetap mencakup seluruh hari.

[Notebook persiapan data](ai-service/notebooks/01_preprocessing.ipynb) · [Pemeriksaan kualitas](ai-service/reports/assessing_data.csv) · [Catatan pembersihan](ai-service/reports/cleaning_log.csv) · [Riwayat harian](data-science/data/processed/daily_outflow.csv)

#### Evaluasi model

Tim membandingkan delapan konfigurasi dalam tiga putaran validasi berbasis waktu (*rolling origin*). Pada setiap putaran, tim melatih model dengan data terdahulu lalu menguji prediksinya pada periode berikutnya. Setiap putaran mencakup 832 prediksi untuk 104 SKU pada delapan tanggal acuan.

| Model atau acuan | MAE | RMSE | WAPE |
| --- | ---: | ---: | ---: |
| **Poisson Regression, laju 28 hari dan kategori** | **1,479** | **1,894** | **49,4%** |
| Poisson Regression, fitur lengkap | 1,487 | 1,903 | 49,6% |
| Gradient Boosting, *Poisson loss* | 1,506 | 1,925 | 50,3% |
| Gradient Boosting, *squared loss* | 1,510 | 1,930 | 50,4% |
| Random Forest | 1,521 | 1,940 | 50,8% |
| Rata-rata 28 hari | 1,539 | 1,985 | 51,4% |
| Rata-rata 14 hari | 1,699 | 2,207 | 56,7% |
| Jumlah barang keluar tujuh hari terakhir | 1,923 | 2,554 | 64,2% |

Ketiga metrik mengukur kesalahan prediksi. Nilai yang lebih kecil menunjukkan hasil yang lebih baik. **MAE** mengukur rata-rata selisih absolut per prediksi. **RMSE** memberi bobot lebih besar pada kesalahan besar. **WAPE** membagi total selisih absolut dengan total barang keluar aktual pada data uji.

Tim memilih **Poisson Regression** dengan fitur rata-rata barang keluar selama 28 hari dan kategori barang. Konfigurasi ini mencatat kesalahan terendah pada ketiga metrik di antara delapan konfigurasi utama. MAE sebesar 1,479 berarti prediksi tujuh hari rata-rata meleset sekitar 1,48 unit per SKU. Dibandingkan dengan acuan rata-rata 28 hari, MAE turun **3,9%**. Saat tim mengubah parameter `alpha` dari 0,1 ke 0,003, MAE model ini turun dari 1,482 ke 1,479.

Pada kelompok *Slow-Moving*, WAPE model mencapai 68,3%, sedikit lebih tinggi daripada acuan 28 hari sebesar 67,9%. Pemilik perlu meninjau saran untuk barang yang jarang keluar sebelum memesan.

> Tim menggunakan tiga putaran yang sama untuk menyetel parameter dan melaporkan hasil. Kinerja pada transaksi riil dan dampak terhadap biaya bengkel masih perlu diuji.

[Notebook pemodelan](ai-service/notebooks/02_modeling.ipynb) · [Perbandingan model](ai-service/reports/model_comparison.csv) · [MAE per putaran](ai-service/reports/cv_per_fold.csv) · [Penyetelan parameter](ai-service/reports/tuning_results.csv) · [Evaluasi per kelompok](ai-service/reports/evaluasi_per_kelompok.csv)

### Pengujian Asisten Stok

Tim menguji batas topik chatbot Gemini secara terpisah dari model prediksi. Asisten menolak **10 dari 10 pertanyaan di luar konteks** dan menjawab **3 dari 3 pertanyaan kontrol**. Saat ditanya jumlah stok terkini, asisten mengarahkan pengguna ke dashboard karena tidak memiliki akses langsung ke database. Dua pertanyaan tambahan mengenai diagnosis motor dan cara mengganti oli dicatat untuk penilaian manual.

[Skrip pengujian](ai-service/scripts/test_guardrail.py) · [Pertanyaan dan jawaban lengkap](ai-service/reports/guardrail_results.csv)

## Instalasi lokal

Unduh repositori melalui **Code → Download ZIP**, lalu ekstrak arsipnya. Buka PowerShell di folder yang berisi `backend/`, `ai-service/`, `data-science/`, dan `frontend/`.

Siapkan Node.js 24 dengan npm, Conda, dan pgAdmin. Gunakan **database PostgreSQL kosong khusus pengujian**. Aplikasi dapat berjalan di komputer sendiri dengan database uji lokal atau daring.

> **Sebelum mulai**, siapkan akun untuk migrasi dan penulisan data. Dashboard memerlukan akun khusus baca `readonly_user1` pada database yang sama. Izin aksesnya dijelaskan pada langkah 2. [Kode koneksi dashboard](data-science/dashboard/database_loader.py) memeriksa nama akun, sertifikat dan nama host TLS (`verify-full`), serta `channel_binding=require`. PostgreSQL lokal tanpa TLS tidak memenuhi persyaratan dashboard.

### 1. Siapkan empat file konfigurasi

Dari folder utama proyek, jalankan perintah ini satu kali. File `.env` yang sudah ada akan dipertahankan.

```powershell
foreach ($folder in 'backend', 'ai-service', 'data-science', 'frontend') {
    if (-not (Test-Path "$folder/.env")) {
        Copy-Item "$folder/.env.example" "$folder/.env"
    }
}
```

Isi keempat file `.env` hasil salinan. Tautan di kolom kiri membuka templat di repositori. Gunakan URL koneksi lengkap dari pengelola database, termasuk parameter TLS yang diperlukan.

| File lokal | Pengaturan |
| --- | --- |
| [backend/.env](backend/.env.example) | Isi `DATABASE_URL` dengan koneksi akun yang dapat membuat tabel dan menulis data. Tentukan `OWNER_PASSWORD` khusus uji. Gunakan `HOST=127.0.0.1`, `PORT=3000` dan `AI_SERVICE_URL=http://127.0.0.1:8000`. |
| [ai-service/.env](ai-service/.env.example) | Untuk chatbot dan penjelasan, isi `GEMINI_API_KEY` dan `GEMINI_MODEL`. Untuk mencoba prediksi saja, kosongkan kedua nilai tersebut. |
| [data-science/.env](data-science/.env.example) | Isi `DASHBOARD_DATABASE_URL` dengan URL koneksi `readonly_user1` ke database uji yang sama. Jika variabel ini sudah diatur di sistem, nilainya didahulukan. |
| [frontend/.env](frontend/.env.example) | Gunakan `VITE_API_BASE_URL=http://127.0.0.1:3000` tanpa akhiran `/api/v1` dan `VITE_STREAMLIT_URL=http://127.0.0.1:8501`. |

Jalankan perintah berikut **tiga kali** di terminal pribadi untuk membuat tiga kunci acak.

```powershell
node -e "console.log(require('node:crypto').randomBytes(32).toString('base64url'))"
```

1. Isi `ACCESS_TOKEN_KEY` di backend dengan hasil pertama.
2. Isi `REFRESH_TOKEN_KEY` di backend dengan hasil kedua. [Backend](backend/src/security/token-manager.js) memerlukan dua kunci berbeda, masing-masing minimal 32 byte.
3. Gunakan hasil ketiga untuk `AI_INTERNAL_KEY` di backend dan `INTERNAL_API_KEY` di layanan AI. Gunakan nilai yang sama agar Express dapat mengakses FastAPI.

Simpan rahasia di file `.env` lokal. Jangan menyertakannya dalam commit, tangkapan layar, atau variabel `VITE_` yang dapat dibaca di browser. Pertahankan pengaturan waktu tunggu dari templat, yaitu 40.000 milidetik di Express dan 30 detik untuk Gemini.

### 2. Terminal 1 — PostgreSQL dan Express

Gunakan empat terminal PowerShell. Mulai setiap terminal dari folder utama proyek dan biarkan layanan yang sudah berjalan tetap aktif.

Pastikan `DATABASE_URL` mengarah ke database uji kosong. Perintah `seed:owner` membuat akun pemilik lokal dan dapat mengganti kata sandi akun dengan nama pengguna yang sama.

```powershell
cd backend
npm ci
npm run migrate -- up
npm run seed:owner
```

Di pgAdmin, pilih database uji tersebut. Buka **Query Tool**, muat [seed-synthetic.sql](backend/data/synthetic/seed-synthetic.sql), lalu jalankan seluruh skrip **satu kali**. Skrip ini sudah memuat data simulasi. Jangan menjalankan `npm run seed:synthetic` setelahnya. Jalur impor lewat npm memerlukan CSV ringkasan yang tidak disertakan di folder backend pada ZIP ini.

Periksa hasil impor sebelum mencatat transaksi tambahan.

```sql
SELECT
  (SELECT COUNT(*) FROM categories) AS kategori,
  (SELECT COUNT(*) FROM items) AS barang,
  (SELECT COUNT(*) FROM transactions) AS transaksi;
```

Hasil yang diharapkan adalah **4 kategori, 104 barang, dan 2.632 transaksi**.

Jika akun baca untuk database uji baru belum tersedia, buat peran login `readonly_user1` di pgAdmin dengan kata sandi tersendiri dan tanpa hak administrator. Pastikan akun tersebut dapat terhubung ke database uji. Setelah migrasi, pemilik tabel dapat memberikan izin berikut jika belum tersedia.

```sql
GRANT USAGE ON SCHEMA public TO readonly_user1;
GRANT SELECT ON public.categories, public.items, public.transactions TO readonly_user1;
```

Kembali ke terminal 1 di folder `backend/` dan jalankan Express.

```powershell
npm run start:dev
```

### 3. Terminal 2 — FastAPI dan model prediksi

Jika lingkungan Conda sudah ada, lewati perintah pembuatannya dan langsung aktifkan lingkungan yang sesuai.

FastAPI memuat [model bawaan](ai-service/models/restock_model.joblib) saat layanan dimulai. Jika berkas belum tersedia, buka [model di Google Drive](https://drive.google.com/file/d/1dWAjXfYkOSPRYYScbK0tSt7ZZQa6UWOb/view?usp=drive_link), pilih **Download**, lalu simpan sebagai `ai-service/models/restock_model.joblib`. Gunakan berkas tepercaya dan scikit-learn 1.9.1 sesuai [requirements.txt](ai-service/requirements.txt). Biarkan `MODEL_PATH` dikomentari untuk memakai lokasi bawaan.

```powershell
cd ai-service
conda create -n bakas-ai python=3.11
conda activate bakas-ai
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Buka [pemeriksaan layanan AI](http://127.0.0.1:8000/health) dan pastikan `model_loaded` bernilai `true`. Tanpa konfigurasi Gemini, `gemini_configured` bernilai `false`. Prediksi tetap tersedia, penjelasan bisa kosong, dan chat mengembalikan HTTP 503. Dokumentasi endpoint tersedia di [Swagger](http://127.0.0.1:8000/docs).

Untuk pengujian Python atau pelatihan ulang, pasang dependensi tambahan dengan `python -m pip install -r requirements-dev.txt` di folder `ai-service/` pada lingkungan `bakas-ai`. Jalankan [01 Preprocessing](ai-service/notebooks/01_preprocessing.ipynb) sebelum [02 Modeling](ai-service/notebooks/02_modeling.ipynb). Notebook kedua menulis ulang model dan laporan evaluasi. Gunakan salinan kerja terpisah jika ingin mempertahankan hasil awal.

### 4. Terminal 3 — Dashboard Streamlit

Lingkungan [bakas-dashboard](data-science/environment.yml) menyertakan pustaka PostgreSQL `libpq`.

```powershell
cd data-science
conda env create -f environment.yml
conda activate bakas-dashboard
python scripts/check_db_connection.py
```

Jika pemeriksaan berhasil, jalankan perintah berikut di terminal yang sama. Jika gagal, periksa nama akun, URL database, sertifikat TLS dan dukungan *channel binding*.

```powershell
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Buka [dashboard lokal](http://127.0.0.1:8501) dan pastikan ringkasan persediaan muncul. Dashboard demo daring memakai database terpisah dari instalasi lokal ini.

### 5. Terminal 4 — Antarmuka React

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --strictPort
```

Buka [halaman masuk lokal](http://127.0.0.1:5173/login). Gunakan nama pengguna yang dicetak oleh `npm run seed:owner` dan kata sandi yang ditetapkan pada `OWNER_PASSWORD`. Jika mengubah file `.env`, mulai ulang layanan terkait.

### 6. Periksa integrasi

1. Buka **Inventaris** dan cari Kampas Rem Belakang Beat. Pastikan **Dashboard** juga memuat data.
2. Di **Rekomendasi AI**, pilih **23 November 2026** dan klik **Buat Rekomendasi** sebelum menambahkan transaksi. Pada data awal, saran untuk barang tersebut adalah 10 set.
3. Untuk memeriksa penggunaan model, buka tab **Network** di alat pengembang browser sebelum membuat rekomendasi. Pada respons `POST /api/v1/ai/recommendations`, pastikan `data.fallback_used` bernilai `false`. Jika bernilai `true`, aplikasi menggunakan perhitungan cadangan untuk sebagian atau seluruh barang.

Lanjutkan ke [skenario penggunaan](#mencoba-aplikasi) untuk memeriksa perubahan stok.

## Pengujian

### Pengujian lokal pada 17 Desember 2026

Pengujian ulang menggunakan commit `7bc25ae`, Dataset V2, dan PostgreSQL khusus uji. Lingkungan uji menggunakan Linux, Node.js 24, Python 3.12 untuk FastAPI, dan Python 3.13 untuk dashboard. Panduan instalasi di atas mengikuti konfigurasi Windows tim. Setelah [instalasi lokal](#instalasi-lokal), jalankan perintah dari folder masing-masing sebelum mencatat transaksi baru.

| Folder | Cara menguji | Hasil |
| --- | --- | --- |
| `frontend/` | Jalankan `npm run build`, lalu uji aplikasi lokal di Chromium. | Build berhasil. Pengguna dapat masuk, mencari barang, dan membuka dashboard dalam `iframe`. |
| `backend/` | Atur `TEST_DATABASE_URL` ke database uji yang sudah dimigrasikan, misalnya `bakas_test`. Jalankan `npm test`. | **24/24 lulus**. Tanpa variabel tersebut, skrip melewati [uji skema](backend/test/refresh-token-schema.integration.test.js). |
| `data-science/` | Jalankan `python scripts/validate_database.py` lalu `python scripts/validate_analytics.py`. | **17/17** pemeriksaan kualitas data, **104/104** validasi per barang, **4/4** perhitungan finansial, dan **14/14** kasus batas lulus. |
| `ai-service/` | Pasang [dependensi pengujian](ai-service/requirements-dev.txt), jalankan [notebook 01](ai-service/notebooks/01_preprocessing.ipynb), lalu `python -m pytest -q`. | **71/71 lulus**. Sebelum pemrosesan data, 70 tes lulus dan satu [uji model bawaan](ai-service/tests/test_api.py) dilewati. Tes Gemini memakai simulasi. |

**Perbandingan CSV opsional.** Seluruh 104 barang cocok pada 10 atribut. Untuk mengulanginya, salin [inventory_analytics.csv](data-science/data/processed/inventory_analytics.csv) ke `data-science/data/private/v2/processed/` lalu jalankan kembali validasi analitik. Tanpa salinan ini, skrip menampilkan `SKIP` untuk perbandingan CSV.

### Integrasi aplikasi dan API

Dengan [tanggal acuan 23 November 2026](#mencoba-aplikasi), aplikasi menerima rekomendasi untuk **104 SKU** dengan `fallback_used=false`. Aplikasi menyarankan pembelian Kampas Rem Belakang Beat sebanyak **10 set** dengan estimasi biaya **Rp890.000**.

Untuk memeriksa API, impor [koleksi Postman](backend/postman/Bakas-Motor-API.postman_collection.json) dan [konfigurasi lokal](backend/postman/Bakas-Motor-Local.postman_environment.json). Isi akun uji di lingkungan lokal Postman. Pastikan Express terhubung ke database uji. Jalankan koleksi paling akhir karena pengujian ini menyimpan satu barang dan dua transaksi.

Newman menjalankan **13 permintaan** dan **23/23 pemeriksaan lulus**. Dengan Gemini nonaktif, chat mengembalikan HTTP 503 dan aplikasi menampilkan “Asisten sedang tidak tersedia.” Pemeriksaan ini lulus karena aplikasi menangani gangguan sesuai kontrak API. Untuk menguji jawaban langsung, aktifkan Gemini, mulai ulang FastAPI, lalu tanyakan arti stok minimum melalui **Asisten Stok**. Periksa respons HTTP 200 dan isi jawabannya.

Pada 10 Desember 2026, [laporan backend tim](backend/hasil-pengujian-bakas-motor.md) mencatat 21 dari 22 tes lulus dan satu uji skema dilewati. [Laporan Newman](backend/reports/newman-report-2026-12-10.md) pada tanggal yang sama mencatat respons chat HTTP 200.

> **Tinjau kembali saran untuk produk oli.** [Backend](backend/src/services/ai/repositories/ai-repositories.js) mengirim kategori `Oli`. [Kode pembentuk fitur](ai-service/app/features.py) mencari kategori `Oli Mesin` yang digunakan saat pelatihan. Perbedaan nama ini dapat mengubah prediksi di aplikasi meskipun `fallback_used=false`. Cocokkan saran dengan stok dan riwayat pengeluaran sebelum memesan.

## Deployment dan akses demo

| Layanan | Platform | Cara mengakses |
| --- | --- | --- |
| [Aplikasi web](https://bakas-motor-frontend.vercel.app/login) | Vercel | Masuk dengan akun demo dari tim. Pilih **Inventaris**, **Transaksi**, **Dashboard**, atau **Rekomendasi AI** (**Restock AI** di ponsel). |
| [Dashboard Persediaan](https://bakas-motor-dashboard.streamlit.app/) | Streamlit Community Cloud | Buka tanpa login. Klik **Perbarui Data** untuk memuat ulang data sintetis dari PostgreSQL di Neon. |
| FastAPI | Vercel, menurut Project Brief | Gunakan menu rekomendasi atau **Asisten Stok**. Aplikasi mengirim permintaan melalui Express. |

### Hasil pemeriksaan akses

Pada 17 Desember 2026, halaman masuk Vercel dan dashboard publik dapat dibuka. Pengujian masuk dengan akun dan pemuatan dashboard di dalam aplikasi dilakukan secara lokal.

| Sumber | Jenis barang | Total stok lintas satuan | Perlu dibeli | Stok aman |
| --- | ---: | ---: | ---: | ---: |
| [Dataset V2](data-science/data/processed/inventory_analytics.csv) per 23 November 2026 | 104 | 1.280 | 11 | 93 |
| Dashboard publik saat diperiksa pada 17 Desember 2026 | 104 | 1.283 | 11 | 93 |

Total stok menjumlahkan botol, pcs, dan set. Selisih tiga unit antara kedua sumber belum ditelusuri hingga tingkat transaksi. Untuk mengulang contoh perhitungan, gunakan data awal dari Dataset V2.

**Pengujian tim.** Pada 13 Desember 2026, dashboard lulus [9/9 skenario daring](data-science/README.md#82-hasil-pengujian-pascadeployment) pada URL langsung dan URL sematan, serta [6/6 skenario lokal](data-science/README.md#81-hasil-pengujian-lokal). Untuk FastAPI, tim mencatat respons HTTP 200 dari `GET /health` dengan `model_loaded=true` dan `gemini_configured=true` di Project Brief.

## Dokumentasi

Untuk menjalankan keempat layanan bersama, ikuti [instalasi lokal](#instalasi-lokal) di atas. Sejumlah catatan di modul AI dan Data Science menggambarkan tahap sebelum integrasi. [Hasil pemeriksaan akses](#hasil-pemeriksaan-akses) mencantumkan cakupan dan tanggal pengujian.

| Komponen | Referensi |
| --- | --- |
| Frontend | [Rute, konfigurasi, dan antarmuka](frontend/README.md) · [Halaman Dashboard](frontend/src/pages/dashboard-page.jsx) |
| Backend | [README](backend/README.md) · [Kontrak API](backend/kontrak-api-bakas-motor.md) · [Struktur data](backend/struktur-data-bakas-motor.md) · [Catatan uji tim](backend/hasil-pengujian-bakas-motor.md) |
| Data Science | [README](data-science/README.md) · [Pertanyaan bisnis dan hasil](data-science/README.md#business-questions-hasil-dan-rekomendasi) · [Kamus data](data-science/docs/data_dictionary.md) · [EDA](data-science/notebooks/01_eda_calibrated_inventory.ipynb) · [Data wrangling](data-science/notebooks/02_data_wrangling.ipynb) |
| Gen AI | [README](ai-service/README.md) · [Kontrak FastAPI](ai-service/docs/api-contract.md) · [Fitur model](ai-service/app/features.py) |
| Desain | [Mockup](docs/Bakas-Motor-UI-%20Mock-up%20Design.pdf) · [Dokumentasi ERD](docs/dokumentasi-erd-bakas-motor.docx) |

## Tim A26-CS209

| Anggota | Learning path | Kontribusi utama |
| --- | --- | --- |
| **Della** | Data Science Specialist | Memimpin tim, membangun [dashboard persediaan](data-science/dashboard/app.py), mengatur akses baca ke PostgreSQL, memvalidasi hasil, dan menerbitkan dashboard di Streamlit Community Cloud. |
| **Adelia** | Data Science Specialist | Menyusun Dataset V2, mengolah data, melakukan [analisis eksploratif](data-science/notebooks/01_eda_calibrated_inventory.ipynb), serta menyusun visualisasi dan rekomendasi awal pembelian. |
| **Rio** | AI Full-Stack Developer | Mengembangkan backend Express, [autentikasi dan pengelolaan sesi](backend/src/services/auth/), serta kontrak API. |
| **Gozali** | AI Full-Stack Developer | Merancang struktur data dan mengembangkan pengelolaan [inventaris](backend/src/services/items/) serta [transaksi barang](backend/src/services/transactions/). |
| **Fiden** | AI Full-Stack Developer | Merancang antarmuka dan membangun [halaman aplikasi React](frontend/src/pages/) untuk desktop dan ponsel, termasuk tampilan dashboard. |
| **Dayu Ratih** | Next-Gen AI Engineer | Melatih dan mengevaluasi model prediksi, membangun [layanan FastAPI](ai-service/app/main.py), serta mengintegrasikan Gemini dan menguji batas topik percakapan. |

Tim mengembangkan fitur di branch terpisah dan meninjau perubahan melalui pull request.

### Sebelum digunakan di bengkel

Aplikasi ini masih berupa MVP untuk demonstrasi. Sebelum memakai data operasional, tim dan pemilik bengkel perlu menyepakati hak akses, membatasi akses langsung ke Streamlit, dan memeriksa saran pembelian terhadap transaksi yang diizinkan. Pengunjung yang membuka tautan Streamlit secara langsung dapat melihat data demo tanpa melewati halaman masuk aplikasi.

Terima kasih kepada pemilik dan petugas Bengkel Bakas Motor atas waktu dan masukan selama pengembangan.
