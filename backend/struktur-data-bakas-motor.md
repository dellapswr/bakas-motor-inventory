# Struktur Data Bakas Motor

Dokumen ini menjelaskan skema PostgreSQL yang didefinisikan di folder `migrations/`. Skema pada database hanya akan sesuai setelah seluruh migrasi diterapkan dengan `npm run migrate up`.

## Diagram relasi

```mermaid
erDiagram
  users ||--o{ refresh_tokens : user_id
  users o|--o{ transactions : user_id
  users o|--o{ ai_recommendation_logs : user_id
  users o|--o{ ai_chat_logs : user_id
  categories o|--o{ items : category_id
  items o|--o{ transactions : item_id

  users {
    integer id PK
    varchar name
    varchar username UK
    varchar password_hash
    varchar role
    timestamp created_at
    timestamp updated_at
  }
  refresh_tokens {
    bigint id PK
    integer user_id FK
    char token_hash UK
    timestamptz expires_at
    timestamptz created_at
    timestamptz revoked_at
    text family_id
  }
  categories {
    integer id PK
    varchar name UK
    timestamp created_at
    timestamp updated_at
  }
  items {
    integer id PK
    varchar name
    integer category_id FK
    varchar unit
    integer stock
    integer min_stock
    numeric cost_price
    numeric selling_price
    timestamp created_at
    timestamp updated_at
  }
  transactions {
    integer id PK
    integer user_id FK
    integer item_id FK
    varchar type
    integer quantity
    numeric total_cost
    date transaction_date
    timestamp created_at
    timestamp updated_at
  }
  ai_recommendation_logs {
    integer id PK
    integer user_id FK
    date as_of_date
    jsonb recommendations
    varchar model_version
    boolean fallback_used
    timestamp created_at
    timestamp updated_at
  }
  ai_chat_logs {
    integer id PK
    integer user_id FK
    text user_message
    text ai_reply
    boolean in_scope
    timestamp created_at
    timestamp updated_at
  }
```

`o|` pada sisi relasi menunjukkan foreign key yang boleh bernilai `NULL` pada skema database. Beberapa endpoint membatasi nilai tersebut melalui validasi aplikasi.

## Tabel

### `users`

| Kolom | Tipe | Null | Default / batasan |
| --- | --- | --- | --- |
| `id` | `SERIAL` | Tidak | Primary key |
| `name` | `VARCHAR(100)` | Tidak | |
| `username` | `VARCHAR(100)` | Tidak | Unik; API membatasi 3–50 karakter |
| `password_hash` | `VARCHAR(255)` | Tidak | Menyimpan hash password |
| `role` | `VARCHAR(20)` | Tidak | Wajib diisi; API pembuatan pengguna mewajibkan `owner` atau `staff` secara eksplisit |
| `created_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |
| `updated_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |

### `refresh_tokens`

| Kolom | Tipe | Null | Default / batasan |
| --- | --- | --- | --- |
| `id` | `BIGSERIAL` | Tidak | Primary key |
| `user_id` | `INTEGER` | Tidak | Foreign key ke `users.id`, `ON DELETE CASCADE` |
| `token_hash` | `CHAR(64)` | Tidak | Unik; SHA-256 dari refresh token |
| `expires_at` | `TIMESTAMPTZ` | Tidak | Waktu kedaluwarsa token |
| `created_at` | `TIMESTAMPTZ` | Tidak | `CURRENT_TIMESTAMP` |
| `revoked_at` | `TIMESTAMPTZ` | Ya | `NULL` selama token belum dicabut |
| `family_id` | `TEXT` | Tidak | Mengelompokkan token rotasi dalam satu sesi |

Ada indeks pada `user_id` dan `family_id`. Token mentah tidak disimpan di database. Refresh token yang digunakan akan dicabut dan diganti dengan token baru; penggunaan ulang token yang sudah dicabut mencabut token aktif lain dalam sesi yang sama.

### `categories`

| Kolom | Tipe | Null | Default / batasan |
| --- | --- | --- | --- |
| `id` | `SERIAL` | Tidak | Primary key |
| `name` | `VARCHAR(100)` | Tidak | Unik |
| `created_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |
| `updated_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |

### `items`

| Kolom | Tipe | Null | Default / batasan |
| --- | --- | --- | --- |
| `id` | `SERIAL` | Tidak | Primary key |
| `name` | `VARCHAR(150)` | Tidak | |
| `category_id` | `INTEGER` | Ya | Foreign key ke `categories.id`, `ON DELETE RESTRICT` |
| `unit` | `VARCHAR(20)` | Tidak | Default `Pcs` |
| `stock` | `INTEGER` | Tidak | Default `0`; harus `>= 0` |
| `min_stock` | `INTEGER` | Tidak | Default `5`; harus `>= 0` |
| `cost_price` | `NUMERIC(12,2)` | Tidak | Default `0`; harus `>= 0` |
| `selling_price` | `NUMERIC(12,2)` | Tidak | Default `0`; harus `>= 0` |
| `created_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |
| `updated_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |

API membuat kategori berdasarkan nama saat barang dibuat atau diperbarui.

### `transactions`

| Kolom | Tipe | Null | Default / batasan |
| --- | --- | --- | --- |
| `id` | `SERIAL` | Tidak | Primary key |
| `user_id` | `INTEGER` | Ya | Foreign key ke `users.id`, `ON DELETE SET NULL` |
| `item_id` | `INTEGER` | Ya | Foreign key ke `items.id`, `ON DELETE RESTRICT` |
| `type` | `VARCHAR(10)` | Tidak | Hanya `IN` atau `OUT` |
| `quantity` | `INTEGER` | Tidak | Harus `> 0` |
| `total_cost` | `NUMERIC(12,2)` | Tidak | Harus `>= 0` |
| `transaction_date` | `DATE` | Tidak | Default tanggal saat ini |
| `created_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |
| `updated_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |

Validasi API mewajibkan `item_id` pada setiap item transaksi. Untuk transaksi `IN`, `total_cost` adalah total biaya pembelian; backend memperbarui harga modal rata-rata tertimbang. Untuk `OUT`, backend menghitung biaya berdasarkan harga modal saat ini.

Barang yang memiliki riwayat transaksi tidak dapat dihapus. Aturan `ON DELETE RESTRICT` di database melindungi histori meskipun penghapusan tidak berasal dari endpoint aplikasi.

### `ai_recommendation_logs`

| Kolom | Tipe | Null | Default / batasan |
| --- | --- | --- | --- |
| `id` | `SERIAL` | Tidak | Primary key |
| `user_id` | `INTEGER` | Ya | Foreign key ke `users.id`, `ON DELETE SET NULL` |
| `as_of_date` | `DATE` | Tidak | Tanggal acuan rekomendasi |
| `recommendations` | `JSONB` | Tidak | Daftar hasil rekomendasi |
| `model_version` | `VARCHAR(100)` | Tidak | Versi model atau penanda fallback |
| `fallback_used` | `BOOLEAN` | Tidak | Default `false` |
| `created_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |
| `updated_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |

Riwayat arus barang keluar harian 28 hari dihitung dari `transactions`; data harian tersebut tidak disimpan sebagai tabel terpisah.

### `ai_chat_logs`

| Kolom | Tipe | Null | Default / batasan |
| --- | --- | --- | --- |
| `id` | `SERIAL` | Tidak | Primary key |
| `user_id` | `INTEGER` | Ya | Foreign key ke `users.id`, `ON DELETE SET NULL` |
| `user_message` | `TEXT` | Tidak | Pesan pengguna |
| `ai_reply` | `TEXT` | Tidak | Respons layanan AI |
| `in_scope` | `BOOLEAN` | Tidak | Default `true` |
| `created_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |
| `updated_at` | `TIMESTAMP` | Tidak | `CURRENT_TIMESTAMP` |

## Autentikasi layanan AI

Komunikasi backend dengan layanan AI dapat memakai kunci internal melalui header
`X-Internal-Key`. Nilai `AI_INTERNAL_KEY` di environment backend harus sama dengan
`INTERNAL_API_KEY` di environment layanan AI. Kunci ini hanya digunakan untuk
autentikasi antar layanan dan tidak disimpan di PostgreSQL, sehingga tidak menambah
tabel atau kolom pada skema aplikasi.

## Pemetaan Dataset Synthetic V2

Dataset yang dapat diimpor dari `data/synthetic/` adalah simulasi dengan label sumber `SYNTHETIC_DUMMY`, bukan data operasional. Jalankan `npm run seed:synthetic` setelah migrasi untuk memuat master, histori transaksi, dan stok akhir. Seeder mencocokkan file sumber dengan SKU teks, lalu memakai ID `SERIAL` backend untuk relasi `items`–`transactions`.

| Kolom sumber | Penyimpanan atau pemetaan backend |
| --- | --- |
| `item_id` (SKU), `item_name`, `category`, `unit` | SKU hanya dipakai untuk mencocokkan file selama impor; nama, kategori, dan unit disimpan. SKU tidak menjadi kolom pada tabel `items` |
| `current_stock` pada ringkasan | Menjadi `items.stock` saat impor |
| `min_stock_threshold`, `cost_price`, `selling_price` | Menjadi `items.min_stock`, `items.cost_price`, dan `items.selling_price` |
| `tx_date`, `tx_type`, `quantity` | Menjadi `transactions.transaction_date`, `type`, dan `quantity` |
| `transaction_id`, `tx_source`, `order_date`, `lead_time_days`, `data_source_type`, `rack_location` | Tidak disimpan pada skema backend saat ini |
| `transactions.total_cost` | Dihitung oleh seeder dari `quantity × cost_price` master karena CSV sumber tidak menyediakan harga transaksi |

Setelah impor, stok awal item adalah snapshot `current_stock` periode dataset yang berakhir 23 November 2026. Riwayat transaksi impor mencakup 25 September–23 November 2026. Dataset tidak diperbarui otomatis dan tidak menyatakan stok terkini setelah tanggal snapshot. Kolom harian AI dihitung dari transaksi `OUT`; Express saat ini memakai lead time satu hari.

## Metadata migrasi

### `pgmigrations`

`node-pg-migrate` mengelola tabel `pgmigrations` untuk mencatat migrasi yang sudah dijalankan. Tabel ini merupakan metadata migrasi, bukan tabel domain aplikasi.

## Sumber skema

Skema di atas berasal dari migrasi berikut:

- `migrations/1796218837000_create-users.js`
- `migrations/1796218837002_create-categories.js`
- `migrations/1796218837003_create-items.js`
- `migrations/1796218837004_create-transactions.js`
- `migrations/1796218837005_create-ai-recommendation-logs.js`
- `migrations/1796218837006_create-ai-chat-logs.js`
- `migrations/1796218837007_create-refresh-tokens.js`
