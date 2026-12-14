# Dataset V2 dari Tim Data Science (A26-CS209)

File di folder ini disalin **apa adanya** dari `Dataset V2.zip` yang dibuat tim Data Science. Jangan diubah. Semua baris berlabel `SYNTHETIC_DUMMY`:
ini **data simulasi** yang disusun berdasarkan koordinasi dengan owner Bakas Motor, **bukan data transaksi asli bengkel**.

| File | Asal folder di zip | Dipakai AI Service untuk |
| --- | --- | --- |
| `synthetic_sparepart_items.csv` | Keperluan Backend | Master barang (104 SKU, 4 kategori) |
| `synthetic_sparepart_transactions.csv` | Keperluan Backend | **Data utama**: 2.632 transaksi IN dan OUT, 60 hari (25 Sep sampai 23 Nov 2026) |
| `synthetic_sparepart_summary.csv` | Keperluan Backend | Pemeriksaan silang stok akhir dan kelas perputaran |
| `daily_outflow.csv` | Keperluan Streamlit | Pemeriksaan silang deret barang keluar harian |
| `restock_recommendations.csv` | Keperluan GenAi | Pembanding: aturan restock buatan tim DS |

Kamus kolom ada di `docs/data-dictionary.md`.
