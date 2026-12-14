# Kamus Data: Dataset V2 dari Tim Data Science

**PENTING:** semua baris berlabel `SYNTHETIC_DUMMY`. Ini **data simulasi** yang dibuat tim Data Science berdasarkan koordinasi dengan owner Bakas Motor, **bukan data transaksi asli bengkel**. Pihak Bakas Motor tidak mengizinkan akses ke nota asli. Hasil evaluasi model dari data ini tidak boleh diklaim mewakili kondisi asli bengkel.

File sumber ada di `data/ds_dataset/` (disalin apa adanya). Periode transaksi: 25 September sampai 23 November 2026 (60 hari).

## synthetic_sparepart_items.csv (104 baris, master barang)
| Kolom | Keterangan | Dipakai AI |
| --- | --- | --- |
| item_id | ID barang berbentuk SKU, misalnya `SPR-0039` | ya |
| item_name | Nama barang (teks bebas, tanpa kode, sesuai nota owner) | ya |
| category | Oli Mesin, Kampas Rem, Ban, atau Aki (masing-masing 26 SKU) | ya (fitur model) |
| unit | Satuan | tidak |
| cost_price, selling_price | Harga beli dan harga jual | tidak (dipakai backend untuk estimasi biaya) |
| rack_location | Lokasi rak | tidak |
| opening_stock | Stok awal periode | ya (pemeriksaan stok berjalan) |
| normal_stock_capacity | Kapasitas stok normal | pembanding aturan tim DS |
| min_stock_threshold | Batas stok minimum, 50% dari kapasitas normal (aturan owner) | ya (aturan restock, bukan fitur model) |
| data_source_type | Selalu `SYNTHETIC_DUMMY` | pemeriksaan |

## synthetic_sparepart_transactions.csv (2.632 baris)
| Kolom | Keterangan | Dipakai AI |
| --- | --- | --- |
| transaction_id | ID transaksi unik | pemeriksaan |
| tx_date | Tanggal transaksi (YYYY-MM-DD) | ya |
| item_id | SKU, merujuk ke master | ya |
| tx_type | `IN` (barang masuk dari supplier, 324 baris) atau `OUT` (barang keluar, 2.308 baris) | ya |
| tx_source | Asal transaksi (misalnya pembelian supplier, penjualan langsung, pemakaian servis) | digabung menjadi satu aliran OUT |
| quantity | Jumlah (bilangan bulat positif) | ya (target dan fitur dari OUT) |
| order_date | Tanggal pesan. **Kosong untuk semua transaksi OUT** (disengaja tim DS karena tidak relevan untuk penjualan dan servis) | pemeriksaan lead time |
| lead_time_days | Lama barang datang untuk IN (0 atau 1 hari), 0 untuk OUT | tidak dipakai model |
| data_source_type | Selalu `SYNTHETIC_DUMMY` | pemeriksaan |

## File turunan buatan tim DS (pembanding)
| File | Isi |
| --- | --- |
| synthetic_sparepart_summary.csv | Ringkasan per SKU: stok akhir, total masuk dan keluar, kelas perputaran (Fast-Moving atau Slow-Moving berdasarkan median total barang keluar) |
| daily_outflow.csv | Barang keluar harian per SKU (104 x 60 baris). Sudah dicek sama persis dengan agregat transaksi OUT |
| restock_recommendations.csv | Rekomendasi restock aturan tim DS: pesan sampai kapasitas normal bila stok di bawah atau sama dengan batas minimum |

## Hasil olahan notebook 01 (`data/processed/`, dibuat ulang dengan menjalankan notebook)
| File | Isi |
| --- | --- |
| daily_outflow.csv | `item_id`, `date`, `qty_out`: barang keluar harian per SKU, hari tanpa transaksi diisi 0 |
| items_clean.csv | `item_id`, `name`, `category`, `unit`, `rack_location`, `opening_stock`, `normal_capacity`, `min_stock`, `total_qty_out`, `avg_lead_time_days`, `movement_class` |

## Karakter data (hasil notebook 01)
Rata-rata barang keluar 0,42 per SKU per hari, 66,9% hari tanpa barang keluar, rasio varians terhadap rata-rata sekitar 1,01 (mendekati Poisson), autokorelasi harian sekitar 0,08. Artinya permintaan harian bersifat hitungan kecil dan hampir acak, dengan laju per SKU yang cukup tetap. Ini yang membuat model hitung (Poisson) cocok dan membatasi seberapa akurat prediksi bisa dibuat.
