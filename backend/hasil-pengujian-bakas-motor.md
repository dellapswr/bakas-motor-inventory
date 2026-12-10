# Hasil Pengujian Bakas Motor Backend

## Ringkasan

- Tanggal pengujian: 8 Desember 2026 (WIB)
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
- `npm run seed:test-user`: berhasil; `test_staff` terverifikasi dengan role `staff`.

Password seeder tidak dicantumkan dalam laporan.

## Pemeriksaan Postman

Collection dan environment berhasil diparse sebagai JSON. Ini hanya memvalidasi format file; Collection Runner Postman tidak dijalankan sebagai bagian dari pengujian ini.

## Catatan

Pengujian ini tidak mencakup tes integrasi terhadap database khusus testing maupun eksekusi seluruh request Postman secara end-to-end.
