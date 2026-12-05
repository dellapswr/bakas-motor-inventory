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

## ✨ Rencana Fitur

### Inventory Management
- Pengelolaan master data sparepart.
- Pencatatan stok masuk dan keluar.
- Pemantauan ketersediaan stok.
- Identifikasi stok menipis dan stok habis.

### Business Analytics Dashboard
- Visualisasi KPI persediaan.
- Analisis tren barang masuk dan keluar.
- Analisis fast-moving dan slow-moving product.
- Visualisasi distribusi kategori barang.
- Filter kategori dan lokasi rak.
- Identifikasi barang yang membutuhkan restock.

### AI-Powered Restock Recommendation
- Rekomendasi pengisian kembali stok sparepart.
- Analisis berdasarkan data persediaan dan riwayat mutasi.
- Integrasi Google Gemini API.
- Guardrail untuk pertanyaan di luar konteks bisnis.

### Web Application
- Autentikasi pengguna.
- Antarmuka responsif.
- Integrasi database PostgreSQL.
- Integrasi dashboard analitik dan layanan AI.

## 🛠️ Technology Stack

| Komponen | Teknologi |
| --- | --- |
| Frontend | React.js, Vite |
| Backend | Node.js, Express.js |
| Database | PostgreSQL |
| Data Science | Python, Pandas |
| Data Visualization | Streamlit, Plotly |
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
    B --> E[Streamlit Analytics Dashboard]
    D --> E
    C --> F[FastAPI AI Service]
    F <--> G[Google Gemini API]
```

## 📁 Rencana Struktur Repository

Proyek ini menggunakan pendekatan monorepository untuk mempermudah kolaborasi dan pengelolaan kode sumber antaranggota tim.

```text
bakas-motor-inventory/
├── frontend/
├── backend/
├── data-science/
│   ├── data/
│   ├── notebooks/
│   ├── dashboard/
│   └── requirements.txt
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

Dataset yang direncanakan terdiri dari:

- Master data sparepart (items).
- Riwayat mutasi persediaan (transactions).
- Ringkasan hasil analisis (summary).

Data sintetis digunakan untuk pengembangan dan pengujian prototipe dengan tetap memperhatikan karakteristik bisnis UMKM.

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

## 🚀 Project Status

**In Development**

Proyek ini dikembangkan sebagai Minimum Viable Product (MVP) untuk kebutuhan demonstrasi, pengujian, dan validasi solusi bersama pihak UMKM.

Penggunaan dalam lingkungan produksi memerlukan evaluasi dan pengembangan lebih lanjut.

## 🙏 Acknowledgements

- Asah 2026
- Dicoding Indonesia
- GoTo
- Bakas Motor
- Seluruh anggota Capstone Team A26-CS209

---

Developed by Team A26-CS209 | Asah 2026
