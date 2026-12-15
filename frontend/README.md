# Frontend

Antarmuka aplikasi Bakas Motor Inventory Management System. Dibuat dari desain Figma tim (Login, Inventaris, Transaksi, Rekomendasi AI, dan Chatbot) dengan tampilan desktop dan mobile.

## Technology Stack

- React 19 + Vite
- React Router
- CSS biasa (token warna dan font dari Figma ada di `src/styles/index.css`)
- Font: EB Garamond (judul) dan Inter (isi), dimuat dari Google Fonts

## Menjalankan

1. Pastikan backend Express sudah berjalan (default `http://localhost:3000`).
2. Salin `.env.example` menjadi `.env`, lalu sesuaikan:
   - `VITE_API_BASE_URL` bila alamat backend berbeda.
   - `VITE_STREAMLIT_URL` dengan URL aplikasi Streamlit untuk halaman Dashboard.
     Frontend menyematkan aplikasi tersebut menggunakan mode embed.
3. Pasang dependency dan jalankan:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

   Aplikasi berjalan di `http://localhost:5173`.

Build produksi: `npm run build`, hasilnya ada di `dist/`.

## Halaman

| Rute | Halaman | Endpoint yang dipakai |
| --- | --- | --- |
| `/dashboard` | Dashboard yang disematkan dari Streamlit | URL dari `VITE_STREAMLIT_URL` |
| `/login` | Login | `POST /auth/login`, `POST /auth/logout` |
| `/inventaris` | Daftar, cari, filter kategori, tambah dan ubah barang | `GET/POST /items`, `PUT /items/:id` |
| `/transaksi` | Catat barang masuk (IN) dan keluar (OUT) dalam satu batch | `POST /transactions` |
| `/rekomendasi` | Rekomendasi restock AI dan chatbot | `POST /ai/recommendations`, `POST /ai/chat` |

## Catatan Perilaku

- Access token disimpan di `localStorage` bersama refresh token. Saat respons `401`, klien otomatis memanggil `/auth/refresh` satu kali lalu mengulang request. Jika refresh gagal, pengguna diarahkan ke halaman login dengan pesan "Sesi Anda telah berakhir".
- Barang dianggap **menipis** bila `stock <= min_stock`, sama dengan aturan prioritas tinggi pada layanan AI.
- Backend belum memiliki paginasi, jadi paginasi tabel inventaris (7 baris per halaman) dilakukan di sisi klien.
- Pada transaksi OUT, jumlah dicek terhadap stok sebelum dikirim. Pada transaksi IN, total biaya wajib diisi.
- Bila `fallback_used` bernilai `true`, halaman rekomendasi menampilkan banner "Perkiraan Rata-Rata (Sederhana)" dan menyembunyikan kolom Penjelasan AI.
- Satuan barang pada rekomendasi diambil dari `GET /items`, karena respons rekomendasi tidak memuat satuan.

## Struktur

```text
frontend/
├── index.html
├── vite.config.js
└── src/
    ├── api/          klien HTTP, sesi, dan pemanggil endpoint
    ├── components/   komponen UI bersama (sidebar, modal, chatbot, dll.)
    ├── context/      AuthProvider
    ├── pages/        Login, Inventaris, Transaksi, Rekomendasi AI
    ├── styles/       token desain dan seluruh gaya
    └── utils/        format rupiah, tanggal, dan helper lain
```

## Project Status

In Development.
