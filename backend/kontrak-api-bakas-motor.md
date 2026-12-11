# Kontrak API Bakas Motor

Dokumen ini menjelaskan kontrak HTTP untuk backend Express Bakas Motor. Kontrak mengikuti route, validasi, dan format respons yang saat ini diterapkan.

## Informasi umum

- Base URL lokal: `http://localhost:3000`
- Prefix API: `/api/v1`
- Format request dan response: JSON
- Header untuk request JSON: `Content-Type: application/json`
- Endpoint barang, transaksi, AI, dan pengelolaan pengguna memerlukan `Authorization: Bearer <access_token>`.
- Endpoint login, refresh, dan logout tidak menggunakan access-token bearer; refresh dan logout menerima refresh token di body.
- Access token berlaku selama `ACCESS_TOKEN_TTL` (default `15m`).
- Refresh token berlaku selama `REFRESH_TOKEN_TTL` (default `7d`), disimpan dalam bentuk hash, dan hanya dapat digunakan sekali. Jika token yang sudah dicabut digunakan ulang, semua refresh token dalam sesi yang sama dicabut.
- JWT memakai HS256 dengan issuer `bakas-motor-backend`, audience `bakas-motor-api` untuk access token dan `bakas-motor-refresh` untuk refresh token, serta klaim `token_use` yang diverifikasi. Subject (`sub`) berisi ID pengguna. Access token lama yang tidak memiliki klaim tersebut memerlukan login ulang setelah pembaruan ini.

### Format response

Respons sukses menggunakan format berikut:

```json
{
  "status": "success",
  "message": "Pesan sukses, jika tersedia",
  "data": {}
}
```

`message` tidak selalu disertakan. Endpoint daftar mengembalikan array pada `data`.

Respons error:

```json
{
  "status": "fail",
  "message": "Pesan error",
  "data": null
}
```

Field request yang tidak dikenal dihapus saat validasi. Nilai yang gagal validasi mengembalikan HTTP 400.

## Autentikasi dan izin

Login tidak memerlukan token. Refresh dan logout memerlukan refresh token pada body. Endpoint barang, transaksi, AI, dan pengelolaan pengguna memerlukan access token.

- `owner`: dapat mengakses seluruh endpoint terlindungi.
- `staff`: dapat mengakses endpoint barang, transaksi, dan AI. Endpoint pengelolaan pengguna hanya untuk `owner`.

Token dikirim pada header:

```http
Authorization: Bearer <access_token>
```

## Endpoint

Ringkasan endpoint:

| Metode | Path | Autentikasi | Izin |
| --- | --- | --- | --- |
| `POST` | `/api/v1/auth/login` | Tidak | Publik |
| `POST` | `/api/v1/auth/refresh` | Tidak | Publik; memerlukan refresh token |
| `POST` | `/api/v1/auth/logout` | Tidak | Publik; memerlukan refresh token |
| `POST` | `/api/v1/users` | Access token | `owner` |
| `GET` | `/api/v1/users/:id` | Access token | `owner` |
| `GET` | `/api/v1/items` | Access token | `owner` atau `staff` |
| `POST` | `/api/v1/items` | Access token | `owner` atau `staff` |
| `PUT` | `/api/v1/items/:id` | Access token | `owner` atau `staff` |
| `DELETE` | `/api/v1/items/:id` | Access token | `owner` atau `staff` |
| `POST` | `/api/v1/transactions` | Access token | `owner` atau `staff` |
| `GET` | `/api/v1/transactions` | Access token | `owner` atau `staff` |
| `POST` | `/api/v1/ai/recommendations` | Access token | `owner` atau `staff` |
| `POST` | `/api/v1/ai/chat` | Access token | `owner` atau `staff` |

### Login

`POST /api/v1/auth/login`

Request:

```json
{
  "username": "owner_bakas",
  "password": "OWNER_PASSWORD-yang-di-set-dalam-.env"
}
```

Kedua field wajib berupa string.

Respons `200`:

```json
{
  "status": "success",
  "message": "Autentikasi berhasil",
  "data": {
    "token": "<access_token>",
    "refresh_token": "<refresh_token>",
    "user": {
      "id": 1,
      "name": "Pemilik Bakas Motor",
      "username": "owner_bakas",
      "role": "owner"
    }
  }
}
```

Kredensial tidak valid menghasilkan `401`.

### Memperbarui token

`POST /api/v1/auth/refresh`

Request:

```json
{
  "refresh_token": "<refresh_token>"
}
```

Field `refresh_token` wajib berupa string JWT. Refresh token yang valid akan dicabut dan diganti dengan token baru; token lama tidak dapat digunakan kembali.

Panjang maksimum refresh token pada body adalah 2048 karakter.

Respons `200`:

```json
{
  "status": "success",
  "message": "Token berhasil diperbarui",
  "data": {
    "token": "<new_access_token>",
    "refresh_token": "<new_refresh_token>",
    "user": {
      "id": 1,
      "username": "owner_bakas",
      "role": "owner"
    }
  }
}
```

Token kedaluwarsa, tidak dikenal, telah dicabut, atau telah digunakan menghasilkan `401`.

### Logout

`POST /api/v1/auth/logout`

Request:

```json
{
  "refresh_token": "<refresh_token>"
}
```

Endpoint ini mencabut refresh token dan token lain dalam sesi yang sama. Respons `200` tidak mengungkapkan apakah token sebelumnya masih aktif:

```json
{
  "status": "success",
  "message": "Logout berhasil",
  "data": null
}
```

Logout mencabut refresh token dalam sesi tersebut; access token yang sudah diterbitkan tetap berlaku sampai kedaluwarsa.

### Membuat pengguna

`POST /api/v1/users` — khusus `owner`.

Request:

```json
{
  "name": "Staff Bengkel",
  "username": "staff_bengkel",
  "password": "password-minimal-6-karakter",
  "role": "staff"
}
```

| Field | Tipe | Aturan |
| --- | --- | --- |
| `name` | string | Wajib, 1–100 karakter |
| `username` | string | Wajib, 3–50 karakter dan harus unik |
| `password` | string | Wajib, minimal 6 karakter |
| `role` | string | Wajib; `owner` atau `staff` |

Respons `201` berisi data pengguna tanpa password:

```json
{
  "status": "success",
  "message": "User berhasil ditambahkan",
  "data": {
    "id": 2,
    "name": "Staff Bengkel",
    "username": "staff_bengkel",
    "role": "staff",
    "created_at": "2026-12-02T05:00:00.000Z",
    "updated_at": "2026-12-02T05:00:00.000Z"
  }
}
```

Username yang sudah dipakai menghasilkan `400`; token tanpa izin owner menghasilkan `403`.

### Mendapatkan pengguna berdasarkan ID

`GET /api/v1/users/:id` — khusus `owner`.

Contoh: `GET /api/v1/users/2`

Respons `200`:

```json
{
  "status": "success",
  "message": "User berhasil ditampilkan",
  "data": {
    "user": {
      "id": 2,
      "name": "Staff Bengkel",
      "username": "staff_bengkel",
      "role": "staff",
      "created_at": "2026-12-02T05:00:00.000Z",
      "updated_at": "2026-12-02T05:00:00.000Z"
    }
  }
}
```

Pengguna yang tidak ditemukan menghasilkan `404`.

### Daftar barang

`GET /api/v1/items`

Query opsional:

| Parameter | Tipe | Aturan |
| --- | --- | --- |
| `search` | string | Maksimal 150 karakter; mencari nama barang tanpa membedakan huruf besar/kecil |
| `category_id` | integer | Minimal 1 |

Contoh: `GET /api/v1/items?search=oli&category_id=1`

Respons `200`:

```json
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "name": "Oli Mesin",
      "category_id": 1,
      "category_name": "Oli",
      "unit": "Pcs",
      "stock": 12,
      "min_stock": 5,
      "cost_price": 40000,
      "selling_price": 50000,
      "updated_at": "2026-12-02T05:00:00.000Z"
    }
  ]
}
```

Daftar saat ini tidak dipaginasi.

### Membuat barang

`POST /api/v1/items`

Request:

```json
{
  "name": "Oli Mesin",
  "category_name": "Oli",
  "unit": "Botol",
  "stock": 12,
  "min_stock": 5,
  "cost_price": 40000,
  "selling_price": 50000
}
```

| Field | Tipe | Aturan |
| --- | --- | --- |
| `name` | string | Wajib, 1–150 karakter |
| `category_name` | string | Wajib, 1–100 karakter; kategori dibuat bila belum ada |
| `unit` | string | Opsional, maksimal 20 karakter; default `Pcs` |
| `stock` | integer | Opsional, minimal 0; default `0` |
| `min_stock` | integer | Opsional, minimal 0; default `5` |
| `cost_price` | number | Opsional, minimal 0; default `0` |
| `selling_price` | number | Opsional, minimal 0; default `0` |

Respons `201`:

```json
{
  "status": "success",
  "message": "Barang berhasil ditambahkan",
  "data": {
    "id": 1,
    "name": "Oli Mesin",
    "category_id": 1,
    "category_name": "Oli",
    "unit": "Botol",
    "stock": 12,
    "min_stock": 5,
    "cost_price": 40000,
    "selling_price": 50000,
    "created_at": "2026-12-02T05:00:00.000Z"
  }
}
```

### Memperbarui barang

`PUT /api/v1/items/:id`

Request menerima satu atau lebih field yang sama dengan pembuatan barang; semua field opsional, tetapi body tidak boleh kosong. Jika `category_name` diberikan, kategori akan dibuat bila belum ada. `stock` dapat diperbarui langsung melalui endpoint ini.

Respons `200`:

```json
{
  "status": "success",
  "message": "Barang berhasil diperbarui",
  "data": {
    "id": 1,
    "name": "Oli Mesin Premium",
    "category_id": 1,
    "category_name": "Oli",
    "unit": "Botol",
    "stock": 15,
    "min_stock": 5,
    "cost_price": 41000,
    "selling_price": 52000,
    "created_at": "2026-12-02T05:00:00.000Z",
    "updated_at": "2026-12-02T06:00:00.000Z"
  }
}
```

Barang tidak ditemukan menghasilkan `404`. Field yang tidak dikenali dihapus; setidaknya satu field yang dikenali dan valid tetap diperlukan agar body tidak kosong.

### Menghapus barang

`DELETE /api/v1/items/:id`

Endpoint ini memerlukan access token. Barang hanya dapat dihapus jika belum memiliki transaksi. Jika barang memiliki riwayat transaksi, backend mengembalikan `409 Conflict` dan mempertahankan barang beserta riwayatnya.

Respons `200`:

```json
{
  "status": "success",
  "message": "Barang berhasil dihapus",
  "data": {
    "id": 1
  }
}
```

ID yang bukan integer positif menghasilkan `400`; barang yang tidak ditemukan menghasilkan `404`.

### Membuat transaksi

`POST /api/v1/transactions`

Request:

```json
{
  "transaction_date": "2026-12-02",
  "type": "IN",
  "items": [
    {
      "item_id": 1,
      "quantity": 10,
      "total_cost": 420000
    }
  ]
}
```

| Field | Tipe | Aturan |
| --- | --- | --- |
| `transaction_date` | string | Wajib, tanggal ISO; disimpan sebagai tanggal `YYYY-MM-DD` |
| `type` | string | Wajib, `IN` atau `OUT` |
| `items` | array | Wajib, minimal satu item |
| `items[].item_id` | integer | Wajib, minimal 1 dan harus merujuk barang yang ada |
| `items[].quantity` | integer | Wajib, minimal 1 |
| `items[].total_cost` | number | Wajib untuk `IN`, minimal 0; untuk `OUT` nilainya dihitung server dan input diabaikan |

Transaksi `IN` menambah stok dan menghitung harga modal rata-rata tertimbang. Transaksi `OUT` mengurangi stok dan menghitung `total_cost` dari jumlah dikali harga modal saat ini. Stok tidak boleh menjadi negatif. Seluruh item dalam satu request diproses secara atomik: jika salah satu gagal, seluruh batch dibatalkan.

Respons `201`:

```json
{
  "status": "success",
  "message": "Berhasil memproses 1 transaksi barang masuk (IN)",
  "data": {
    "type": "IN",
    "transaction_date": "2026-12-02",
    "total_processed": 1,
    "transactions": [
      {
        "id": 10,
        "item_id": 1,
        "item_name": "Oli Mesin",
        "quantity": 10,
        "total_cost": 420000,
        "updated_stock": 22,
        "updated_cost_price": 40000
      }
    ]
  }
}
```

`updated_cost_price` hanya disertakan pada transaksi `IN`. Barang yang tidak ditemukan menghasilkan `404`; stok yang tidak mencukupi menghasilkan `400`.

### Riwayat transaksi

`GET /api/v1/transactions`

Respons `200` adalah array seluruh transaksi, tanpa paginasi, diurutkan dari yang terbaru:

```json
{
  "status": "success",
  "data": [
    {
      "id": 10,
      "item_id": 1,
      "item_name": "Oli Mesin",
      "type": "IN",
      "quantity": 10,
      "total_cost": 420000,
      "transaction_date": "2026-12-02",
      "created_at": "2026-12-02T05:00:00.000Z"
    }
  ]
}
```

### Rekomendasi restock

`POST /api/v1/ai/recommendations`

Request:

```json
{
  "as_of_date": "2026-12-02"
}
```

Backend menyusun riwayat barang keluar harian selama 28 hari untuk setiap barang dan mengirimkannya ke layanan FastAPI melalui `AI_SERVICE_URL`:

`POST /api/v1/ai/restock-recommendation`

Payload internal berisi `as_of_date` dan daftar batch barang maksimal 200 item. Setiap item memuat `item_id`, `name`, `category`, `current_stock`, `min_stock`, `lead_time_days`, serta `daily_outflow_history` berisi riwayat harian (backend menyusun jendela 28 hari). Express menormalkan kategori master yang dikenal ke label model seperti `Oli`, `Ban`, `Aki`, dan `Kampas Rem`; kategori lainnya menjadi `Lainnya`, sedangkan kategori asli tetap dikembalikan pada hasil Express. Harga dan stok pada rekomendasi diambil dari master barang backend. `lead_time_days` saat ini dikirim sebagai 1 karena skema backend belum menyimpan lead time per barang.

Request menggunakan `AI_SERVICE_TIMEOUT_MS` (default kode 40000 ms; konfigurasi lokal 150000 ms). Konfigurasi lokal AI memberi Gemini batas 120 detik, jadi timeout backend lebih panjang agar respons AI dapat diterima.

Jika FastAPI tidak tersedia, timeout, atau responsnya tidak valid atau tidak lengkap, backend menghitung fallback memakai rata-rata mingguan 28 hari, menyetel `fallback_used: true`, menyetel `model_version: "local-average-28d"`, dan mengisi `explanation: null`. Layanan yang berhasil juga dapat mengembalikan `fallback_used: true`; nilai tersebut dikembalikan apa adanya oleh backend.

Respons `200`:

```json
{
  "status": "success",
  "message": "Rekomendasi restock berhasil dihasilkan",
  "data": {
    "log_id": 88,
    "as_of_date": "2026-12-02",
    "model_version": "Poisson Regression (data latih sampai 2026-11-23)",
    "fallback_used": false,
    "summary": {
      "total_items_analyzed": 1,
      "high_priority_count": 1,
      "medium_priority_count": 0,
      "estimated_total_budget": 2640000
    },
    "recommendations": [
      {
        "item_id": 1,
        "name": "Oli Mesin",
        "predicted_demand_7d": 43.24,
        "recommended_qty": 66,
        "priority": "tinggi",
        "explanation": "Stok perlu segera diisi kembali.",
        "category_name": "Oli",
        "current_stock": 12,
        "cost_price": 40000,
        "estimated_cost": 2640000
      }
    ]
  }
}
```

Jika belum ada barang, endpoint menghasilkan `400`. Rekomendasi dan `fallback_used` dicatat ke database.

Dataset V2 sintetis tersedia di `data/synthetic/` dan dapat dimuat dengan `npm run seed:synthetic`. SKU seperti `SPR-0001` hanya dipakai untuk mencocokkan file master, transaksi, dan ringkasan saat impor; skema backend menggunakan ID integer dan tidak menyimpan SKU atau label `SYNTHETIC_DUMMY`. Karena itu, sampel rekomendasi di atas hanya ilustrasi kontrak, bukan hasil yang dijamin untuk setiap seed lokal.

### Chat AI

`POST /api/v1/ai/chat`

Request:

```json
{
  "message": "Apa arti stok minimum?"
}
```

`message` wajib berupa string setelah trim, sepanjang 1–500 karakter. Backend meneruskan request ke `POST /api/v1/ai/chat` pada layanan FastAPI dan mencatat respons yang berhasil.

Respons `200`:

```json
{
  "status": "success",
  "message": "Chat AI berhasil diproses",
  "data": {
    "log_id": 310,
    "reply": "Stok minimum adalah batas aman persediaan barang.",
    "in_scope": true
  }
}
```

Jika layanan AI mengembalikan error kuota, backend meneruskan status `429`. Jika layanan tidak tersedia, backend mengembalikan `503`; jika timeout, `504`.

## Status error

| HTTP | Kondisi |
| --- | --- |
| `400` | JSON tidak valid, validasi gagal, ID barang tidak valid, username duplikat, stok tidak cukup, atau belum ada barang untuk rekomendasi |
| `401` | Token tidak ada/tidak valid, refresh token kedaluwarsa/terpakai, atau kredensial login salah |
| `403` | Pengguna bukan owner saat mengakses endpoint pengguna |
| `404` | Endpoint, pengguna, atau barang tidak ditemukan |
| `409` | Barang tidak dapat dihapus karena memiliki riwayat transaksi |
| `429` | Kuota layanan AI habis saat chat |
| `500` | Kesalahan internal; detail teknis tidak dikirim kepada klien |
| `503` | Layanan chatbot tidak tersedia |
| `504` | Request chatbot timeout |

Error `404` untuk endpoint yang tidak terdaftar menggunakan format response standar dengan `data: null`.

## Catatan implementasi

- Daftar barang dan transaksi belum mendukung paginasi.
- Tidak ada endpoint untuk menghapus pengguna.
- Barang yang belum memiliki transaksi dapat dihapus; barang dengan riwayat transaksi ditolak agar histori tetap utuh.
- Endpoint pembuatan pengguna mewajibkan field `role` (`owner` atau `staff`); kolom database `role` juga `NOT NULL` dan tidak memiliki nilai default.
- Refresh token disimpan sebagai SHA-256 hash pada tabel `refresh_tokens`; jalankan migrasi sebelum memakai login, refresh, atau logout.
- Refresh token lama dicabut saat rotasi. Penggunaan ulang token yang dicabut membatalkan seluruh sesi terkait. Logout tidak mencabut access token yang sudah diterbitkan.
- Dataset yang tersedia berlabel `SYNTHETIC_DUMMY`; data ini simulasi dan bukan transaksi operasional Bakas Motor. Kolom sumber seperti `rack_location`, `tx_source`, dan `order_date` tidak tersimpan pada skema backend.
