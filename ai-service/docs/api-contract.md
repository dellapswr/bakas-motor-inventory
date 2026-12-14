# Kontrak API Layanan AI (USULAN v2.3, perlu disepakati dengan Tim Full-stack)

Base URL lokal: http://localhost:8000
Dokumentasi interaktif: /docs (Swagger)

## Perubahan v2.3 (dari v2.2)
1. Model prediksi diganti menjadi **Poisson Regression** yang dilatih pada Dataset V2 tim Data Science (data sintetis). `model_version` sekarang berbunyi "Poisson Regression (data latih sampai 2026-11-23)".
2. Kategori yang dikenal model mengikuti dataset tim DS: **Aki, Ban, Kampas Rem, Oli Mesin**. Pencocokan tidak membedakan huruf besar atau kecil.
3. `min_stock` **tidak lagi dipakai model prediksi**. Ia tetap dipakai pada aturan jumlah restock dan prioritas (lihat di bawah). Efeknya: prediksi tidak berubah hanya karena owner mengganti angka stok minimum.
4. Contoh request dan respons diperbarui dengan hasil nyata dari model baru.
5. Sudah dicek terhadap dokumen "Kontrak API Bakas Motor (khusus backend)" milik Tim Full-stack: alur Express, fallback Express, dan kode error chat selaras (lihat bagian terakhir).

## Perubahan v2.2 (dari v2.1)
1. `lead_time_days` sekarang **opsional**, bawaan 1 hari (jawaban Bakas Motor: barang datang di hari yang sama atau H+1). Tabel `items` Tim Full-stack memang tidak punya kolom ini, jadi Express tidak perlu mengirimnya.
2. Endpoint `/api/v1/ai/*` dijaga header `X-Internal-Key` (lihat "Autentikasi antar-layanan"). Ada error baru 401.
3. Contoh kode `buildHistory` diperbaiki: versi lama menggeser tanggal satu hari di server berzona waktu WITA.
4. Penjelasan tiga tingkat kegagalan (model, Gemini, layanan AI mati) supaya selaras dengan spesifikasi Tim Full-stack.

## Perubahan dari v1
1. Request restock sekarang wajib memuat `as_of_date`.
2. `daily_outflow_history` minimal **28 hari** (sebelumnya 7), karena model memakai total 28 hari terakhir.
3. `GET /health` menambahkan `model_loaded`, `model_version`, dan `gemini_configured`.
4. `explanation` sekarang diisi Gemini untuk item prioritas tinggi dan sedang (lihat di bawah).
5. `POST /api/v1/ai/chat` sudah aktif dengan guardrail.

## Prinsip
1. Hanya backend Express yang memanggil layanan ini. Frontend tidak memanggil langsung, supaya API key dan URL layanan tetap aman di server.
2. Layanan AI tidak mengakses database. Express mengirim data yang dibutuhkan pada setiap request.
3. Semua error memakai format yang sama.
4. Endpoint `/api/v1/ai/*` hanya menerima request yang membawa kunci internal dari Express.

## Autentikasi antar-layanan
Layanan AI tidak punya login pengguna. Sebagai gantinya, Express mengirim header rahasia pada setiap panggilan:
```
X-Internal-Key: <nilai yang sama dengan INTERNAL_API_KEY di .env layanan AI>
```
- Bila `INTERNAL_API_KEY` di layanan AI **kosong**, endpoint terbuka (hanya untuk uji lokal).
- Bila **diisi**, request tanpa header atau dengan nilai salah ditolak dengan 401 `UNAUTHORIZED`.
- `GET /health` tidak dijaga supaya bisa dipakai pengecekan status oleh platform hosting.
- Wajib diisi saat layanan di-deploy online, karena kalau tidak, siapa pun yang tahu URL-nya bisa memakai kuota Gemini.
- Simpan nilainya hanya di `.env` backend Express dan `.env` layanan AI. Jangan di frontend atau di repo.

## GET /health
```json
{ "status": "ok", "model_loaded": true, "model_version": "Poisson Regression (data latih sampai 2026-11-23)", "gemini_configured": true }
```
`model_loaded: false` berarti model gagal dimuat dan layanan memakai aturan cadangan.
`gemini_configured: false` berarti API key atau nama model Gemini belum diisi. Rekomendasi tetap jalan tanpa penjelasan, sedangkan `/chat` mengembalikan 503.

## POST /api/v1/ai/restock-recommendation

Request (contoh nyata dari Dataset V2: Kampas Rem Belakang Beat, SPR-0039):
```json
{
  "as_of_date": "2026-11-23",
  "items": [
    {
      "item_id": 39,
      "name": "Kampas Rem Belakang Beat",
      "category": "Kampas Rem",
      "current_stock": 4,
      "min_stock": 8,
      "lead_time_days": 1,
      "daily_outflow_history": [0, 0, 2, 1, 1, 0, 0, 2, 2, 0, 1, 0, 2, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 3, 0, 2, 3]
    }
  ]
}
```
Aturan field:
| Field | Aturan |
| --- | --- |
| `as_of_date` | Format YYYY-MM-DD. Tanggal hari terakhir pada riwayat |
| `items` | 1 sampai 200 item |
| `daily_outflow_history` | Minimal 28 dan maksimal 365 angka bulat tidak negatif. Urut dari paling lama ke terbaru. Elemen terakhir adalah barang keluar pada `as_of_date`. Hari tanpa barang keluar harus diisi 0, jangan dilewati |
| `category` | Teks bebas dari tabel `categories`. Model dilatih dengan kategori Aki, Ban, Kampas Rem, dan Oli Mesin. Pencocokan tidak membedakan huruf besar atau kecil dan mengabaikan spasi berlebih. Kategori yang tidak dikenal tetap diproses (dihitung tanpa pengaruh kategori) dan dicatat sebagai peringatan di log layanan AI. Kategori memberi perbaikan kecil: MAE 1,479 dengan kategori vs 1,509 tanpa kategori pada uji silang |
| `current_stock`, `min_stock` | Bilangan bulat tidak negatif |
| `lead_time_days` | Opsional, bilangan bulat tidak negatif, bawaan 1 |

Contoh di atas berisi tepat 28 angka (batas minimum). `predicted_demand_7d`, `recommended_qty`, dan `priority` pada respons di bawah adalah hasil model sungguhan untuk request ini. Kalimat `explanation` hanya contoh karena dibuat Gemini dan bisa berbeda tiap kali.

Respons 200:
```json
{
  "recommendations": [
    {
      "item_id": 39,
      "name": "Kampas Rem Belakang Beat",
      "predicted_demand_7d": 5.04,
      "recommended_qty": 10,
      "priority": "tinggi",
      "explanation": "Kampas Rem Belakang Beat berprioritas tinggi karena stok saat ini 4 sudah di bawah batas minimum 8, sehingga disarankan restock sebanyak 10."
    }
  ],
  "model_version": "Poisson Regression (data latih sampai 2026-11-23)",
  "fallback_used": false
}
```
| Field | Arti |
| --- | --- |
| `predicted_demand_7d` | Perkiraan total barang keluar 7 hari ke depan |
| `recommended_qty` | Jumlah yang disarankan dibeli |
| `priority` | tinggi, sedang, atau rendah |
| `explanation` | Penjelasan singkat dari Gemini (1 sampai 2 kalimat bahasa Indonesia), hanya untuk item prioritas **tinggi** dan **sedang**, maksimal 15 item per request (yang paling mendesak lebih dulu). `null` untuk item prioritas rendah, item di luar 15 teratas, atau bila Gemini gagal. Gemini hanya menjelaskan angka yang sudah dihitung model, tidak menghitung ulang |
| `fallback_used` | `true` bila model tidak tersedia atau gagal, dan prediksi memakai rata-rata mingguan dari 28 hari terakhir |

### Aturan jumlah restock dan prioritas (sementara, perlu disetujui owner)
- `recommended_qty` = prediksi kebutuhan 7 hari + `min_stock` - `current_stock`, dibulatkan ke atas dan tidak kurang dari 0. Prediksi 7 hari berasal dari model (atau rata-rata 28 hari bila model gagal), sedangkan `min_stock` dan `current_stock` hanya dipakai di aturan ini.
- Prioritas **tinggi**: stok sudah sama dengan atau di bawah `min_stock` (aturan pesan-ulang owner: "pesan lagi saat stok tinggal setengah"), atau stok tidak cukup untuk kebutuhan selama `lead_time_days`.
- Prioritas **sedang**: perlu restock tetapi belum mendesak (stok diperkirakan menyentuh batas minimum dalam 7 hari).
- Prioritas **rendah**: belum perlu restock.
- Aturan ini **harus sama persis** dengan perhitungan fallback di Express supaya angkanya konsisten saat layanan AI mati.
- Catatan: cara lama owner adalah memesan sampai kapasitas normal (kira-kira 2 x `min_stock`). Pada data hari terakhir Dataset V2, daftar barang prioritas tinggi menurut layanan AI sama persis dengan daftar "Perlu Restock" tim DS (11 barang), tetapi jumlah yang disarankan AI lebih kecil karena berbasis kebutuhan 7 hari, bukan kapasitas penuh. Owner perlu memilih cara yang dipakai.

Urutan item pada respons sama dengan urutan pada request.

## POST /api/v1/ai/chat
Request: `{ "message": "Apa arti stok minimum?" }` (1 sampai 500 karakter, tidak boleh hanya spasi)
Respons 200: `{ "reply": "...", "in_scope": true }`

Pertanyaan di luar konteks bengkel tetap 200 dengan `in_scope: false` dan `reply` berupa teks penolakan sopan yang tetap:
"Maaf, aku hanya bisa membantu soal stok, restock, dan suku cadang di Bakas Motor. Silakan tanyakan hal seputar itu ya."

Batasan: layanan AI tidak mengakses database, jadi chat **tidak bisa menjawab angka stok tertentu**. Pertanyaan seperti
"Stok oli MPX2 berapa?" dijawab dengan arahan melihat dasbor. Kalau ingin chat bisa menjawab angka stok, Express harus
mengirim konteks tambahan (perubahan kontrak, perlu disepakati).

Waktu tunggu: lihat bagian "Waktu tunggu" di bawah.

## Waktu tunggu (penting untuk Express)
Panggilan ke Gemini dibatasi `GEMINI_TIMEOUT_SECONDS` di `.env` layanan AI (bawaan kode 10 detik, saat ini diatur 30 detik).
Timeout HTTP di Express harus **lebih besar** dari angka itu (disarankan + 10 detik, jadi 40 detik bila diatur 30),
supaya error 504 atau respons tanpa penjelasan dari layanan AI sempat diterima sebelum Express memutus koneksi.
Pada keadaan normal respons restock hanya butuh beberapa detik. Waktu panjang hanya terjadi bila Gemini lambat.

## Format error
```json
{ "error": { "code": "INVALID_INPUT", "message": "Pesan yang ramah untuk pengguna." } }
```
| HTTP | code | Kapan |
| --- | --- | --- |
| 401 | UNAUTHORIZED | Header `X-Internal-Key` tidak ada atau salah (hanya bila `INTERNAL_API_KEY` diisi) |
| 422 | INVALID_INPUT | Format atau nilai request tidak valid, termasuk riwayat kurang dari 28 hari |
| 429 | AI_QUOTA_EXCEEDED | Kuota API Gemini habis (hanya endpoint chat) |
| 503 | AI_UNAVAILABLE | Gemini belum dikonfigurasi, gagal, atau jawabannya tidak bisa dibaca (hanya endpoint chat) |
| 504 | AI_TIMEOUT | Gemini melebihi batas waktu (hanya endpoint chat) |

### Tiga tingkat kegagalan pada rekomendasi restock
| Yang gagal | Respons layanan AI | `fallback_used` | `explanation` |
| --- | --- | --- | --- |
| Model prediksi (file hilang atau error) | 200, memakai rata-rata mingguan 28 hari | `true` | tetap diisi Gemini |
| Gemini (kuota habis, timeout, belum dikonfigurasi) | 200, prediksi tetap dari model | `false` | `null` |
| Layanan AI mati atau Express timeout | Tidak ada respons dari layanan AI | Express yang memutuskan: hitung rata-rata 28 hari sendiri (`fallback_used: true`) atau tampilkan pesan error | `null` |

Artinya layanan AI **tidak pernah** mengembalikan 429, 503, atau 504 pada endpoint restock. Kode itu hanya muncul di endpoint chat.
Spesifikasi Tim Full-stack menulis bahwa kuota Gemini habis berarti `fallback_used: true`. Yang benar: bila hanya Gemini yang gagal, `fallback_used` tetap `false` karena prediksinya masih dari model.

## Cara Express membangun `daily_outflow_history`
Layanan AI tidak membaca database, jadi Express yang menyusun riwayat. Aturannya:
1. Ambil jumlah barang **keluar** (bukan masuk) per hari untuk tiap barang, minimal 28 hari terakhir (maksimal 365).
2. **Hari tanpa barang keluar harus ditulis 0**, jangan dilewati. Model membaca urutan hari.
3. Urut dari paling lama ke terbaru. Elemen terakhir adalah `as_of_date` (biasanya hari ini).
4. Bila ada dua transaksi keluar pada hari yang sama (misalnya servis dan penjualan), jumlahkan.

Contoh untuk skema PostgreSQL Tim Full-stack (tabel `transactions`, kolom `transaction_date` bertipe DATE).

**Hati-hati zona waktu.** Driver `pg` mengubah kolom DATE menjadi objek `Date` pada tengah malam waktu lokal server. Di server WITA (UTC+8, termasuk laptop di Bali), `toISOString()` lalu menggeser tanggal mundur satu hari, sehingga seluruh riwayat bergeser. Hindari dengan meminta tanggal sebagai teks langsung dari SQL (`to_char`):

```sql
-- $1 = as_of_date (format 'YYYY-MM-DD'), jendela 28 hari terakhir
SELECT item_id,
       to_char(transaction_date, 'YYYY-MM-DD') AS day,
       SUM(quantity)::int AS qty
FROM transactions
WHERE type = 'OUT'
  AND transaction_date BETWEEN ($1::date - 27) AND $1::date
GROUP BY item_id, transaction_date;
```
```js
// rows: hasil query di atas, day berupa teks 'YYYY-MM-DD'
function buildHistory(rows, itemId, asOfDate, days = 28) {
  const qtyByDay = new Map();
  for (const r of rows) {
    if (r.item_id === itemId) qtyByDay.set(r.day, Number(r.qty));
  }
  const history = [];
  const end = new Date(asOfDate + 'T00:00:00Z');
  for (let i = days - 1; i >= 0; i--) {
    const d = new Date(end);
    d.setUTCDate(end.getUTCDate() - i);
    history.push(qtyByDay.get(d.toISOString().slice(0, 10)) ?? 0); // hari kosong = 0
  }
  return history;
}
```

## Contoh pemanggilan dari Express
Simpan alamat dan kunci layanan AI di `.env` backend Express (`AI_SERVICE_URL=http://localhost:8000` dan `AI_INTERNAL_KEY=...`), jangan di kode frontend.
```js
const axios = require('axios');

const ai = axios.create({
  baseURL: process.env.AI_SERVICE_URL,
  timeout: 40000, // harus lebih besar dari GEMINI_TIMEOUT_SECONDS di layanan AI
  headers: { 'X-Internal-Key': process.env.AI_INTERNAL_KEY }, // sama dengan INTERNAL_API_KEY di layanan AI
});

async function getRestockRecommendation(asOfDate, items) {
  try {
    const { data } = await ai.post('/api/v1/ai/restock-recommendation', {
      as_of_date: asOfDate,
      items,
    });
    return data; // { recommendations, model_version, fallback_used }
  } catch (err) {
    if (err.response) {
      // Layanan AI menjawab dengan error: { error: { code, message } }
      const { code, message } = err.response.data?.error ?? {};
      throw Object.assign(new Error(message ?? 'Layanan AI bermasalah'), { aiCode: code, status: err.response.status });
    }
    // Tidak ada respons sama sekali: layanan AI mati atau Express timeout
    throw Object.assign(new Error('Layanan rekomendasi sedang tidak tersedia. Coba lagi nanti.'), { aiCode: 'AI_UNREACHABLE', status: 503 });
  }
}
```
Saran penanganan di aplikasi supaya tetap bisa dipakai bila layanan AI gagal:
| Kondisi | Saran tampilan untuk owner |
| --- | --- |
| 200 dengan `explanation: null` | Tampilkan rekomendasi tanpa kalimat penjelasan |
| 200 dengan `fallback_used: true` | Tampilkan rekomendasi dan beri catatan kecil "perkiraan sederhana" |
| 422 `INVALID_INPUT` | Kesalahan di sisi backend (cek riwayat 28 hari dan format). Jangan tampilkan ke owner |
| 429 / 503 / 504 (chat) | Tampilkan pesan dari `error.message` dan tetap izinkan fitur lain dipakai |
| Tidak ada respons | Tampilkan "Layanan rekomendasi sedang tidak tersedia" dan sembunyikan kotak rekomendasi |

Opsional (nilai tambah Playbook): simpan hasil rekomendasi (`recommendations`, `model_version`, `fallback_used`, waktu) ke database sebagai riwayat inferensi.

## Hal yang masih perlu disepakati dengan Express/Full-stack
1. Persetujuan kontrak ini (`as_of_date` dan riwayat minimal 28 hari).
2. Siapa yang men-deploy layanan FastAPI ini dan di mana. Express harus bisa mengakses URL-nya secara online, dan alamatnya masuk `AI_SERVICE_URL`.
3. Apakah chat perlu menjawab angka stok. Bila ya, Express harus mengirim konteks stok pada request chat (perubahan kontrak).

## Catatan penyelarasan dengan "Kontrak API Bakas Motor (khusus backend)"
Dokumen terbaru Tim Full-stack dibandingkan dengan layanan AI ini:
| Hal | Status |
| --- | --- |
| Express menyusun riwayat barang keluar harian 28 hari per barang dan memanggil `POST /api/v1/ai/restock-recommendation` | Selaras dengan kontrak ini |
| Bila FastAPI mati atau responsnya tidak valid, Express menghitung rata-rata mingguan 28 hari, `fallback_used: true`, `explanation: null` | Selaras (tingkat ketiga di tabel "Tiga tingkat kegagalan") |
| Chat: Express meneruskan kuota habis sebagai 429, tidak tersedia 503, timeout 504, pesan 1 sampai 500 karakter setelah trim | Selaras |
| Express mengirim `lead_time_days` | Tidak perlu: opsional di layanan AI, bawaan 1 hari |
| Header `X-Internal-Key` | **Belum ada di dokumen FS.** Express harus mengirimnya bila `INTERNAL_API_KEY` diisi (wajib saat deploy online) |
| Aturan `recommended_qty` dan `priority` pada fallback Express | **Harus sama** dengan bagian "Aturan jumlah restock dan prioritas" di atas |
| `min_stock` bawaan 5 di aplikasi | Dipakai hanya pada aturan restock, bukan oleh model prediksi |
| Contoh respons memakai `"model_version": "Gradient Boosting"` | Hanya contoh. Nilai sebenarnya diambil dari respons layanan AI |
