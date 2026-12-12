# Hasil Pengujian Bakas Motor Backend

## Ringkasan

- Tanggal pengujian: 10 Desember 2026 (WIB)
- Perintah utama: `npm test`
- Hasil: **22 tes; 21 lulus, 0 gagal, 1 dilewati**

## Hasil tes otomatis

| Area | Hasil |
| --- | --- |
| Fallback rekomendasi AI | Lulus |
| Pengiriman `X-Internal-Key` dari backend ke layanan AI | Lulus |
| Penanganan error dan JSON tidak valid | Lulus |
| Penghapusan barang: bertransaksi, tanpa transaksi, tidak ditemukan, dan ID tidak valid | Lulus |
| Refresh token: penyimpanan hash, rotasi atomik, kedaluwarsa, replay, dan logout | Lulus |
| JWT: masa berlaku, issuer/audience, algoritma, pemisahan jenis token, dan konfigurasi secret | Lulus |
| Otorisasi route pengguna dan validasi role eksplisit | Lulus |
| Pemuatan route aplikasi | Lulus |
| Integrasi skema pada database testing | Dilewati; `TEST_DATABASE_URL` tidak diatur |

Tes integrasi skema yang dilewati (`migrated test database has refresh-token and item-deletion safeguards`) memerlukan `TEST_DATABASE_URL` yang menunjuk ke database khusus testing yang sudah dimigrasikan. Database development atau production tidak boleh digunakan sebagai penggantinya.

## Migrasi dan seeder

- `npm run migrate -- up`: berhasil menerapkan baseline migrasi baru.
- `npm run migrate -- up --dry-run`: tidak menemukan migrasi tertunda.
- Baseline terdiri dari **7 file migrasi untuk 7 tabel**; pemeriksaan memastikan setiap file membuat dan menghapus tepat satu tabel.
- `npm run seed:owner`: berhasil; `owner_bakas` terverifikasi dengan role `owner`.

Password seeder tidak dicantumkan dalam laporan.

## Pemeriksaan Postman

Newman menjalankan koleksi Postman lokal:

- Hasil: **13 request, 13 skrip tes, 23 assertion; 0 kegagalan**.
- Endpoint rekomendasi dan chat AI sama-sama mengembalikan HTTP 200.
- Detail per request: [reports/newman-report-2026-12-10.md](./reports/newman-report-2026-12-10.md).
- Collection membuat barang uji dan dua transaksi dan tidak membersihkannya setelah run. Jalankan hanya pada database lokal.

## Pemeriksaan AI Service

- Health saat verifikasi: HTTP 200 dari `http://localhost:8000/health`
- Endpoint: `GET /health`
- Model: termuat (`model_loaded: true`)
- Model aktif: `Poisson Regression (data latih sampai 2026-11-23)`
- Gemini: terkonfigurasi (`gemini_configured: true`)

## Dataset Synthetic V2

- Impor lokal: 104 barang dan 2.632 transaksi `SYNTHETIC_DUMMY`, dimuat dari `data/synthetic/`.
- Verifikasi stok: semua 104 barang cocok dengan `current_stock` pada ringkasan Dataset V2.
- Data inventaris lokal yang telah ada dipertahankan.
- Endpoint daftar barang backend berhasil merespons HTTP 200 setelah impor.
- Backend menjalankan API dengan ID integer internal; SKU sumber digunakan untuk pemetaan saat impor. Atribut yang tidak tersedia dalam skema backend (termasuk `rack_location` dan sumber transaksi) tidak diimpor.

## Catatan

Tes database khusus tetap dilewati karena `TEST_DATABASE_URL` tidak diatur. Newman merupakan uji end-to-end pada environment lokal; laporan terpisah mencatat hasil dan data uji yang tertinggal.
