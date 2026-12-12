# Newman API Test Report

- Tanggal: 10 Desember 2026
- Koleksi: Bakas Motor API
- Environment: Bakas Motor Local (password/token tidak dicantumkan)
- Iterasi: 1
- Request: 13 (request gagal: 0)
- Skrip tes: 13 (skrip gagal: 0)
- Assertion: 23 (gagal: 0)
- Status Newman: LULUS

## Hasil per request

| Request | HTTP | Assertion gagal |
| --- | ---: | ---: |
| 1. Login | 200 | 0 |
| 2. Daftar Barang | 200 | 0 |
| 2a. Cari Barang | 200 | 0 |
| 3. Tambah Barang Uji | 201 | 0 |
| 4. Perbarui Barang Uji | 200 | 0 |
| 5. Transaksi Barang Masuk (IN) | 201 | 0 |
| 6. Transaksi Barang Keluar (OUT) | 201 | 0 |
| 7. Riwayat Transaksi | 200 | 0 |
| 7a. Hapus Barang dengan Riwayat (409) | 409 | 0 |
| 8. Rekomendasi Restock AI | 200 | 0 |
| 9. Chat AI | 200 | 0 |
| 10. Refresh Token | 200 | 0 |
| 11. Logout | 200 | 0 |

Catatan: laporan tidak menyertakan kredensial, header token, atau isi respons. Collection membuat satu barang uji serta dua transaksi dan membiarkannya di database untuk uji penolakan penghapusan.
