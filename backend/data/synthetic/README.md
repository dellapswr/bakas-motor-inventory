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

## Pemakaian dari backend

Folder ini adalah salinan dataset untuk seeder backend; file CSV sumber tidak diubah. Jalankan `npm run seed:synthetic` dari `backend-service/` setelah migrasi database. Seeder mencocokkan master, transaksi, dan ringkasan, memverifikasi label `SYNTHETIC_DUMMY` serta stok akhir, lalu memetakan SKU sumber ke ID integer backend.

Skema backend tidak menyimpan SKU, `rack_location`, `tx_source`, `order_date`, `lead_time_days`, atau label sumber. `transactions.total_cost` dihitung dari `cost_price` master karena file transaksi tidak menyediakan harga per transaksi. Snapshot `current_stock` berakhir pada 23 November 2026, jadi ini bukan stok real-time. Rincian pemetaan dan keterbatasan ada di [struktur-data-bakas-motor.md](../../struktur-data-bakas-motor.md).

## Impor manual menggunakan SQL

Jika ingin memasukkan data melalui pgAdmin atau klien PostgreSQL lain, buka dan jalankan seluruh file [`seed-synthetic.sql`](./seed-synthetic.sql) pada database backend yang sudah menjalankan semua migrasi. Script menambahkan 4 kategori, 104 barang, dan 2.632 transaksi historis. Script tidak menambahkan data ke `ai_recommendation_logs`. Semua perubahan berada dalam satu transaksi; script membatalkan impor jika nama barang dari dataset sudah ada agar data tidak terduplikasi.

Script hanya mengisi tabel `categories`, `items`, dan `transactions` memakai kolom yang tersedia pada migrasi. Script tidak membuat tabel maupun mengubah struktur tabel. ID dibuat oleh kolom `SERIAL` PostgreSQL sebagai angka; SKU sumber hanya dipakai untuk memetakan transaksi ke barang dan tidak disimpan.

Stok barang mengikuti snapshot `current_stock` per 23 November 2026. Biaya transaksi dihitung dari `cost_price` master. SKU hanya digunakan untuk pemetaan selama impor; kolom yang tidak tersedia pada skema migrasi seperti `rack_location`, `tx_source`, dan `order_date` tidak ditambahkan ke tabel. Data ini sepenuhnya simulasi (`SYNTHETIC_DUMMY`), bukan transaksi asli.
