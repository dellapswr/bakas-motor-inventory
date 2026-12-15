# Bakas Motor Backend API

Backend REST API untuk aplikasi manajemen inventaris Bengkel Bakas Motor. Proyek menggunakan Node.js, Express, PostgreSQL, JWT, dan dapat meneruskan permintaan AI ke layanan FastAPI jika layanan tersebut tersedia.

Kontrak lengkap endpoint, request/response, otorisasi, error, dan integrasi AI tersedia di [kontrak-api-bakas-motor.md](./kontrak-api-bakas-motor.md).
Struktur tabel, kolom, batasan, relasi PostgreSQL, serta pemetaan dataset sintetis dijelaskan di [struktur-data-bakas-motor.md](./struktur-data-bakas-motor.md).
Ringkasan tes otomatis, Newman, migrasi, dan seeder tersedia di [hasil-pengujian-bakas-motor.md](./hasil-pengujian-bakas-motor.md) dan [reports/newman-report-2026-12-10.md](./reports/newman-report-2026-12-10.md).

## Fitur

- Login dengan username dan password, menggunakan JWT.
- Refresh token dengan rotasi dan pencabutan melalui logout.
- Endpoint barang dengan kategori yang dibuat otomatis.
- Penghapusan barang yang belum memiliki riwayat transaksi.
- Batch transaksi barang masuk (`IN`) dan keluar (`OUT`).
- Perhitungan harga modal rata-rata tertimbang untuk transaksi `IN`.
- Rekomendasi restock dengan riwayat barang keluar harian 28 hari.
- Chat AI dengan logging dan penanganan kegagalan yang eksplisit.
- Koleksi Postman untuk mencoba API.

## Teknologi

- Node.js 20 atau lebih baru
- Express 5
- PostgreSQL
- `node-pg-migrate`

## Persiapan

1. Pastikan Node.js dan PostgreSQL telah terpasang dan layanan PostgreSQL berjalan.
2. Buat database PostgreSQL untuk aplikasi.
3. Salin `.env.example` menjadi `.env`, lalu isi konfigurasi PostgreSQL dan ganti kedua secret JWT dengan nilai acak yang kuat:

   ```env
   HOST=localhost
   PORT=3000

   DATABASE_URL=postgres://postgres:password_database@localhost:5432/bakas_motor

   # Atau gunakan konfigurasi PG* sebagai fallback:
   PGUSER=postgres
   PGHOST=localhost
   PGPASSWORD=password_database
   PGDATABASE=bakas_motor
   PGPORT=5432

   ACCESS_TOKEN_KEY=
   REFRESH_TOKEN_KEY=
   ACCESS_TOKEN_TTL=15m
   REFRESH_TOKEN_TTL=7d
   AI_SERVICE_URL=http://localhost:8000
   AI_SERVICE_TIMEOUT_MS=150000
   AI_INTERNAL_KEY=
   ```

   `DATABASE_URL` memiliki prioritas utama untuk koneksi aplikasi, migrasi, dan
   seeder. Jika `DATABASE_URL` kosong, backend menggunakan konfigurasi `PGUSER`,
   `PGHOST`, `PGPASSWORD`, `PGDATABASE`, dan `PGPORT`. Untuk layanan hosted,
   gunakan URL database dari provider dan sertakan parameter SSL bila diperlukan.

   Buat dua secret berbeda dengan menjalankan perintah berikut dua kali, lalu isi masing-masing ke `ACCESS_TOKEN_KEY` dan `REFRESH_TOKEN_KEY`:

   ```powershell
   node -e "console.log(require('node:crypto').randomBytes(32).toString('base64url'))"
   ```

   Secret minimal 32 byte; jangan membagikan atau meng-commit `.env`.
   Jika `INTERNAL_API_KEY` di layanan AI diaktifkan, isi `AI_INTERNAL_KEY` di backend
   dengan nilai yang sama. Backend akan mengirimkannya melalui header `X-Internal-Key`
   pada setiap permintaan ke layanan AI. Gunakan nilai acak yang kuat dan simpan di
   environment masing-masing layanan, jangan di source code. Timeout default backend
   di kode adalah 40000 ms; nilai lokal 150000 ms memberi waktu lebih panjang untuk
   panggilan Gemini.

4. Pasang dependency:

   ```bash
   npm install
   ```

5. Jalankan migrasi:

   > Folder migrasi sekarang merupakan baseline baru dengan satu tabel per file. Jangan jalankan pada database yang masih memakai riwayat migrasi lama. Buat database baru atau siapkan backup dan database target baru terlebih dahulu, lalu sesuaikan `PGDATABASE`.

   ```bash
   npm run migrate up
   ```

6. Untuk mengisi database lokal dengan Dataset V2 sintetis, jalankan dari folder `backend-service`:

   ```powershell
   npm run seed:synthetic
   ```

   Seeder membaca file dari `data/synthetic/` di folder backend. Folder ini berisi salinan dataset V2; sumber aslinya tetap berada di `ai-service/data/ds_dataset/` untuk notebook dan pelatihan. Jika sumber diperbarui, salin ulang file ke folder backend sebelum impor. Seeder memvalidasi label `SYNTHETIC_DUMMY` dan stok akhir, lalu mengimpor 104 barang serta 2.632 transaksi. Nilai stok mengikuti `current_stock` pada ringkasan. Data inventaris lain yang sudah ada tetap dipertahankan, dan impor dibatalkan bila nama barang dataset sudah ada agar tidak menggandakan data. Harga transaksi dihitung dari `cost_price` master karena CSV sumber tidak menyediakan harga per transaksi; atribut `rack_location`, `tx_source`, `order_date`, dan SKU sumber tidak menjadi kolom tersendiri pada skema backend.

7. (Opsional) Buat atau perbarui akun owner lokal. Password wajib diberikan lewat environment dan tidak memiliki nilai bawaan.

   PowerShell:

   ```powershell
   $env:OWNER_PASSWORD = "password-lokal-anda"
   npm run seed:owner
   ```

   macOS atau Linux:

   ```bash
   OWNER_PASSWORD="password-lokal-anda" npm run seed:owner
   ```

   Akun menggunakan username `owner_bakas`.

## Menjalankan AI Service Lokal

Jalankan AI service terlebih dahulu di terminal terpisah:

```powershell
cd "D:\ASAH 2026\tes bakas motor\ai-service"
& "$env:USERPROFILE\anaconda3\envs\bakas-ai\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Periksa status layanan:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/health"
```

Respons lokal yang diharapkan memiliki `status: "ok"` dan `model_loaded: true`. Versi model aktif saat ini adalah `Poisson Regression (data latih sampai 2026-11-23)`.

Nilai `.env` backend untuk koneksi lokal:

```env
AI_SERVICE_URL=http://localhost:8000
AI_SERVICE_TIMEOUT_MS=150000
AI_INTERNAL_KEY=kunci-yang-sama-dengan-INTERNAL_API_KEY-pada-ai-service
```

Layanan AI saat ini dikonfigurasi dengan timeout Gemini 120 detik; timeout backend harus lebih besar. Jika AI service tidak tersedia, respons rekomendasi memakai fallback lokal dan `fallback_used: true`, sedangkan endpoint chat mengembalikan 503/504/429 sesuai kegagalannya.

## Menjalankan server

Mode pengembangan:

```bash
npm run start:dev
```

Mode produksi:

```bash
npm run start:prod
```

Secara default API berjalan di `http://localhost:3000`. Port dan host dapat diubah melalui `.env`.

## Endpoint API

Endpoint barang, transaksi, AI, dan pengelolaan pengguna memerlukan header berikut. Endpoint refresh dan logout memakai refresh token pada body request, bukan access-token bearer:

```http
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json
```

| Method | Endpoint | Keterangan |
| --- | --- | --- |
| `POST` | `/api/v1/auth/login` | Login dan memperoleh access serta refresh token |
| `POST` | `/api/v1/auth/refresh` | Rotasi refresh token dan memperoleh access token baru |
| `POST` | `/api/v1/auth/logout` | Cabut refresh token |
| `POST` | `/api/v1/users` | Buat pengguna; khusus owner |
| `GET` | `/api/v1/users/:id` | Baca pengguna; khusus owner |
| `GET` | `/api/v1/items` | Daftar barang; mendukung query `search` dan `category_id` |
| `POST` | `/api/v1/items` | Tambah barang; kategori dibuat otomatis bila belum ada |
| `PUT` | `/api/v1/items/:id` | Perbarui barang |
| `DELETE` | `/api/v1/items/:id` | Hapus barang tanpa riwayat transaksi |
| `POST` | `/api/v1/transactions` | Catat satu batch transaksi `IN` atau `OUT` |
| `GET` | `/api/v1/transactions` | Riwayat transaksi |
| `POST` | `/api/v1/ai/recommendations` | Buat rekomendasi restock |
| `POST` | `/api/v1/ai/chat` | Kirim pertanyaan chatbot |

Pembuatan pengguna wajib menyertakan `role` dengan nilai `owner` atau `staff`. Database tidak menetapkan role default.

### Contoh login

```json
{
  "username": "owner_bakas",
  "password": "password-yang-anda-set"
}
```

### Contoh transaksi masuk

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

Setiap item transaksi `IN` wajib menyertakan `total_cost`. Backend menghitung harga modal rata-rata baru dan menyertakan `updated_cost_price` pada respons.

### Contoh transaksi keluar

```json
{
  "transaction_date": "2026-12-02",
  "type": "OUT",
  "items": [
    {
      "item_id": 1,
      "quantity": 2
    }
  ]
}
```

Untuk transaksi `OUT`, backend menghitung `total_cost` dari jumlah barang dikali harga modal saat ini. Stok tidak boleh menjadi negatif.

### Contoh permintaan rekomendasi

```json
{
  "as_of_date": "2026-12-02"
}
```

Backend menyusun riwayat jumlah barang keluar selama 28 hari terakhir dari tabel transaksi. Rekomendasi memerlukan minimal satu barang agar dapat diteruskan ke layanan AI.

## Integrasi AI

URL layanan AI diatur melalui `AI_SERVICE_URL` (default `http://localhost:8000`). Backend mengirim request ke:

- `POST /api/v1/ai/restock-recommendation`
- `POST /api/v1/ai/chat`

Payload rekomendasi berisi tanggal, data barang, kategori, stok, stok minimum, lead time, dan array `daily_outflow_history`. Array memuat jumlah keluar per hari, dari tanggal paling lama ke `as_of_date`, dengan nol untuk hari tanpa transaksi.

FastAPI adalah service terpisah dari package backend. Jika layanan belum berjalan atau request rekomendasi gagal, backend membuat rekomendasi fallback dari rata-rata barang keluar selama 28 hari dan menandainya dengan `fallback_used: true`. Chat mengembalikan error 429, 503, atau 504 yang jelas saat layanan AI tidak tersedia.

Waktu tunggu request diatur melalui `AI_SERVICE_TIMEOUT_MS` (default kode 40000 ms; konfigurasi lokal 150000 ms). Gemini lokal dibatasi 120 detik, jadi timeout backend lebih panjang.

## Postman

Impor file koleksi berikut di Postman:

```text
postman/Bakas-Motor-API.postman_collection.json
```

Impor juga environment `postman/Bakas-Motor-Local.postman_environment.json`, pilih **Bakas Motor Local**, lalu isi `password` dengan password owner yang dibuat saat seeding. Jalankan seluruh request berurutan menggunakan **Collection Runner** atau Newman.

Collection menguji login, barang, transaksi, rekomendasi dan chat AI, refresh token, logout, serta penolakan penghapusan barang yang memiliki riwayat transaksi. Chat menerima status layanan AI yang didokumentasikan (200/429/503/504). Collection membuat barang dan transaksi uji dan tidak membersihkannya setelah run; jalankan hanya pada database lokal. Base URL default adalah `http://localhost:3000`; ubah `baseUrl` di environment bila diperlukan. Hasil Newman terakhir (13 request, 23 assertion, tanpa kegagalan) tercatat di `reports/newman-report-2026-12-10.md`.

## Struktur Proyek

```text
migrations/       Migrasi skema PostgreSQL
data/synthetic/   Salinan dataset sintetis V2 untuk seeder backend
postman/          Koleksi Postman
reports/          Laporan hasil Newman
src/
  services/       Modul auth, users, items, transactions, dan AI
  middlewares/    Autentikasi, validasi, dan penanganan error
  security/       Pembuatan dan verifikasi JWT
  server/         Konfigurasi aplikasi Express
  scripts/        Seeder akun owner
test/             Tes otomatis Node.js
```

## Pengujian

Jalankan tes otomatis dengan:

```bash
npm test
```

Tes unit menggunakan test runner bawaan Node.js dan tidak memerlukan database.
Jika `TEST_DATABASE_URL` tidak diatur, pemeriksaan integrasi skema refresh token dan aturan hapus barang akan dilewati.

Untuk menjalankan tes integrasi, gunakan database PostgreSQL khusus testing yang baru dengan nama mengandung `test`. Jangan gunakan database test yang masih memiliki riwayat migrasi lama. Jalankan baseline migrasi pada database tersebut sebelum tes. Contoh PowerShell:

```powershell
$env:TEST_DATABASE_URL = "postgres://USER:PASSWORD@localhost:5432/bakas_motor_test"
$env:DATABASE_URL = $env:TEST_DATABASE_URL
npm run migrate up
npm test
Remove-Item Env:DATABASE_URL
Remove-Item Env:TEST_DATABASE_URL
```

Jangan arahkan `TEST_DATABASE_URL` ke database development atau production.

## Catatan

- Database harus dibuat sebelum menjalankan migrasi.
- Layanan FastAPI adalah service terpisah di workspace; tanpa layanan itu, rekomendasi menggunakan fallback.
- Access token berlaku selama `ACCESS_TOKEN_TTL` (default `15m`); refresh token berlaku selama `REFRESH_TOKEN_TTL` (default `7d`).
- JWT memakai HS256 dengan issuer, audience, dan tujuan token yang diverifikasi. Jika secret tidak valid atau sama, server gagal saat startup.
- Refresh token diputar saat digunakan; reuse token yang sudah dicabut mencabut seluruh token dalam sesi tersebut. Setelah pembaruan format JWT, pengguna perlu login ulang.
- Endpoint refresh dan logout menerima refresh token di body, bukan access-token bearer.
- Error internal tidak mengirim detail stack trace ke klien.
- Jangan gunakan kredensial lokal di lingkungan publik.
