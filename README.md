# 🏍️ Bakas Motor Inventory Management System

![Project](https://img.shields.io/badge/Project-Asah%202026-blue)
![Team](https://img.shields.io/badge/Team-A26--CS209-orange)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow)

> Pengembangan Aplikasi Manajemen Persediaan Berbasis Web untuk Meningkatkan Efisiensi Operasional Bengkel Bakas Motor.

Capstone Project Asah 2026 — led by Dicoding, supported by GoTo.

---

## 📖 Tentang Proyek

Bakas Motor merupakan UMKM yang bergerak dalam bidang jasa servis dan penjualan suku cadang sepeda motor di Denpasar, Bali, sejak tahun 1998.

Proyek ini bertujuan membantu pemilik bengkel dalam mendigitalisasi pengelolaan persediaan sparepart melalui aplikasi berbasis web yang dilengkapi dengan dashboard analitik bisnis dan sistem rekomendasi restock berbasis AI.

## 🎯 Latar Belakang Permasalahan

Berdasarkan hasil wawancara dengan pihak UMKM, terdapat beberapa kendala dalam pengelolaan persediaan:

- Pencatatan stok barang masih dilakukan secara manual.
- Risiko ketidaksesuaian antara stok fisik dan catatan inventaris.
- Kesulitan memantau ketersediaan sparepart.
- Keterlambatan pengisian kembali stok barang.
- Kesulitan mengidentifikasi barang dengan perputaran cepat dan lambat.

## 💡 Solusi yang Dikembangkan

Aplikasi manajemen persediaan berbasis web yang mengintegrasikan pencatatan inventaris digital, analisis perputaran barang, visualisasi data, serta rekomendasi restock untuk mendukung pengambilan keputusan pemilik bengkel.

## ✨ Fitur dan Ruang Lingkup MVP

### Inventory Management
- Pengelolaan master data sparepart.
- Pencatatan stok masuk dan keluar.
- Pemantauan ketersediaan stok.
- Identifikasi stok menipis dan stok habis.

### Business Analytics Dashboard
- Visualisasi KPI persediaan, meliputi jumlah jenis barang, total stok, barang yang membutuhkan restock, dan barang dengan stok aman.
- Analisis fast-moving dan slow-moving product berdasarkan histori transaksi keluar (OUT).
- Rekomendasi restock berbasis aturan dengan mempertimbangkan stok saat ini, batas minimum, dan estimasi kebutuhan tujuh hari berdasarkan histori OUT.
- Prioritas restock, estimasi sisa hari persediaan, jumlah pembelian, dan estimasi biaya restock.
- Analitik finansial berupa nilai modal persediaan, potensi nilai jual, dan potensi laba kotor persediaan (bukan laba terealisasi).
- Inventory Explorer dengan pencarian nama atau ID barang serta filter kategori, satuan, kondisi stok, dan perputaran barang.
- Integrasi PostgreSQL dengan akses read-only, verifikasi TLS, caching data, dan pembaruan data secara manual.

### AI-Powered Restock Recommendation
- Rekomendasi pengisian kembali stok sparepart.
- Analisis berdasarkan data persediaan dan riwayat mutasi.
- Integrasi Google Gemini API.
- Guardrail untuk pertanyaan di luar konteks bisnis.

### Web Application
- Autentikasi pengguna.
- Antarmuka responsif.
- Integrasi database PostgreSQL.
- Integrasi dashboard analitik dan layanan AI sebagai bagian dari ruang lingkup MVP.

Business Analytics Dashboard menggunakan rekomendasi berbasis aturan yang terpisah dari model Machine Learning pada AI Service. Dashboard telah diuji secara lokal; integrasi akses dashboard melalui frontend dan pengujian deployment masih perlu diselesaikan.

## 🛠️ Technology Stack

| Komponen | Teknologi |
| --- | --- |
| Frontend | React.js, Vite |
| Backend | Node.js, Express.js |
| Database | PostgreSQL (Neon) |
| Data Science | Python, Pandas, NumPy |
| Data Visualization | Streamlit |
| Dashboard Database Integration | Psycopg, libpq, certifi, python-dotenv |
| AI Service | FastAPI |
| Generative AI | Google Gemini API |
| Version Control | Git, GitHub |
| Authentication | JWT |
| API Validation | Joi |

## 🏗️ Rancangan Arsitektur Sistem

```mermaid
flowchart TD
    A[Owner Bakas Motor] --> B[Frontend React + Vite]
    B --> C[Backend Express.js]
    C <--> D[(PostgreSQL Database)]
    B -.->|Integrasi akses dashboard direncanakan| E[Streamlit Analytics Dashboard]
    D -->|Read-only, TLS| E
    C --> F[FastAPI AI Service]
    F <--> G[Google Gemini API]
```

Diagram menggambarkan rancangan arsitektur MVP. Dashboard membaca data persediaan langsung dari PostgreSQL menggunakan akun read-only, tanpa melakukan perubahan data. Garis putus-putus menunjukkan integrasi akses dashboard melalui frontend yang belum selesai. Autentikasi frontend tidak secara otomatis melindungi akses langsung ke Streamlit; kontrol akses dashboard harus diterapkan dan diuji sebelum layanan dipublikasikan.

## 📁 Struktur Repository

Proyek ini menggunakan pendekatan monorepository untuk mempermudah kolaborasi dan pengelolaan kode sumber antaranggota tim. Struktur berikut menampilkan direktori utama dan berkas komponen dashboard.

```text
bakas-motor-inventory/
├── frontend/
├── backend/
├── data-science/
│   ├── .streamlit/
│   │   └── config.toml
│   ├── dashboard/
│   │   ├── app.py
│   │   ├── data_loader.py
│   │   ├── database_loader.py
│   │   └── analytics_transformer.py
│   ├── scripts/
│   │   ├── check_db_connection.py
│   │   ├── validate_database.py
│   │   └── validate_analytics.py
│   ├── .env.example
│   ├── environment.yml
│   ├── requirements.txt
│   └── README.md
├── ai-service/
├── docs/
├── .gitignore
└── README.md
```

| Direktori | Deskripsi |
| --- | --- |
| frontend/ | Antarmuka aplikasi berbasis React |
| backend/ | REST API dan pengelolaan database |
| data-science/ | Pengolahan data, analisis, dan dashboard |
| ai-service/ | Layanan rekomendasi restock berbasis AI |
| docs/ | Dokumentasi proyek |

## 📊 Data Science

Komponen Data Science berfokus pada pengolahan data persediaan dan penyajian informasi bisnis yang mendukung pengambilan keputusan.

Tahapan pengembangan meliputi:

1. Business Understanding
2. Data Understanding
3. Data Preparation
4. Exploratory Data Analysis (EDA)
5. Inventory Movement Analysis
6. Dashboard Development
7. Evaluation and Integration

Dataset sintetis V2 digunakan untuk pengembangan dan pengujian prototipe dengan tetap memperhatikan karakteristik bisnis UMKM. Pada baseline pengujian dashboard, dataset mencakup 104 jenis barang, 4 kategori, dan 2.632 transaksi dalam periode histori 60 hari (25 September–23 November 2026). Angka tersebut merupakan snapshot pengujian, bukan nilai tetap yang harus selalu ditampilkan dashboard.

Dashboard membaca tiga tabel PostgreSQL:

- `categories`: master kategori barang.
- `items`: master barang, satuan, stok saat ini, batas minimum stok, harga modal, dan harga jual.
- `transactions`: riwayat mutasi persediaan masuk (IN) dan keluar (OUT).

Ringkasan analitik dan rekomendasi restock berbasis aturan dihitung dari snapshot database. Stok saat ini menggunakan nilai pada tabel `items`. Data transaksi keluar digunakan untuk analisis perputaran dan estimasi kebutuhan, bukan sebagai sumber pendapatan penjualan dari kolom `total_cost`.

### Menjalankan Business Analytics Dashboard

Dari direktori utama repository, siapkan environment Conda:

```bash
cd data-science
conda env create -f environment.yml
conda activate bakas-dashboard
```

Jika environment sudah tersedia, gunakan environment tersebut dengan dependensi yang sesuai. Buat file lokal `.env` berdasarkan `.env.example` jika belum tersedia, lalu konfigurasikan `DASHBOARD_DATABASE_URL` menggunakan koneksi PostgreSQL dengan akun read-only yang diberikan oleh pengelola database. Jangan menyimpan nilai kredensial di repository.

Periksa koneksi dan jalankan dashboard secara lokal:

```bash
python scripts/check_db_connection.py
python -m streamlit run dashboard/app.py --server.address 127.0.0.1
```

Buka `http://127.0.0.1:8501` pada browser. Pengaturan loopback ini ditujukan untuk penggunaan lokal, bukan deployment publik.

Panduan lengkap instalasi, konfigurasi, metode analisis, pengujian, dan batasan dashboard tersedia pada [dokumentasi Data Science](data-science/README.md).

Dokumentasi komponen lainnya: [Frontend](frontend/README.md), [Backend](backend/README.md), dan [AI Service](ai-service/README.md).

## 👥 Tim Pengembang

**Capstone Team: A26-CS209**

| Anggota | Learning Path | Tanggung Jawab |
| --- | --- | --- |
| Della | Data Science Specialist | Team Leader, Business Analytics Dashboard |
| Adelia | Data Science Specialist | Data Wrangling and Inventory Analysis |
| Rio | AI Full-Stack Developer | Backend Development and Authentication |
| Gozali | AI Full-Stack Developer | Inventory and Transaction Management |
| Fiden | AI Full-Stack Developer | Frontend Development and UI/UX |
| Dayu Ratih | Next-Gen AI Engineer | AI Restock Recommendation and Guardrail |

## 🤝 Collaboration Workflow

- Branch `main` digunakan sebagai branch utama proyek.
- Pengembangan fitur dilakukan melalui branch terpisah.
- Setiap perubahan menggunakan commit message yang jelas.
- Penggabungan kode dilakukan melalui Pull Request.
- Anggota tim melakukan review sebelum perubahan digabungkan.
- API key, password, dan kredensial tidak boleh disimpan di repository.

## 🔒 Data Privacy and Security

Repository ini tidak diperuntukkan sebagai tempat penyimpanan data rahasia UMKM.

Data sintetis yang digunakan dalam pengembangan tidak merepresentasikan riwayat transaksi aktual Bakas Motor.

Publikasi data harus memperoleh persetujuan yang sesuai. Seluruh kredensial dan konfigurasi sensitif harus disimpan menggunakan environment variables atau secret management.

Khusus dashboard, file `.env`, `.streamlit/secrets.toml`, dan direktori `data-science/data/private/` tidak boleh dipublikasikan. Akses database dashboard menggunakan akun read-only dan koneksi TLS dengan verifikasi sertifikat. Akses HTTP dan WebSocket ke dashboard harus dilindungi sebelum deployment publik.

## 🚀 Project Status

**In Development**

Proyek ini dikembangkan sebagai Minimum Viable Product (MVP) untuk kebutuhan demonstrasi, pengujian, dan validasi solusi bersama pihak UMKM.

Business Analytics Dashboard telah terintegrasi dengan PostgreSQL dan lulus pengujian lokal pada baseline dataset sintetis. Integrasi akses dashboard melalui frontend, pengujian aplikasi secara menyeluruh, dan deployment masih memerlukan penyelesaian serta verifikasi bersama tim.

Penggunaan dalam lingkungan produksi memerlukan evaluasi dan pengembangan lebih lanjut.

## 🙏 Acknowledgements

- Asah 2026
- Dicoding Indonesia
- GoTo
- Bakas Motor
- Seluruh anggota Capstone Team A26-CS209

---

Developed by Team A26-CS209 | Asah 2026
