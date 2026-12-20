# Catatan Belajar FastAPI — Fase 2: Request Lebih Dalam (07–16)

Ringkasan lengkap materi, fungsi, dan kegunaan di project nyata untuk seluruh topik di **Fase 2**.

---

## 07. Query Parameter Models

**File:** `fase2_07_query_models.py`

* **Fungsi:** Mengelompokkan banyak query parameter ke dalam satu class Pydantic `BaseModel`, lalu dipasang di endpoint menggunakan `Annotated[NamaModel, Query()]`.
* **Kegunaan:**
  * Bikin kode endpoint jauh lebih bersih saat butuh banyak filter sekaligus (seperti `limit`, `offset`, `urutkan`, `keyword`).
  * Model bisa dipakai ulang (*reusable*) di banyak endpoint berbeda.
  * Bisa memakai `Literal[...]` untuk membatasi pilihan nilai yang sah dan `model_config = {"extra": "forbid"}` untuk menolak query parameter asing yang tidak terdaftar.

---

## 08. Body - Multiple Parameters

**File:** `fase2_08_body_multiple.py`

* **Fungsi:** Menerima lebih dari satu model Pydantic sekaligus (misal `Mahasiswa` + `DosenWali`) dan/atau menyelipkan nilai tunggal (`str`, `int`) ke dalam satu JSON Request Body menggunakan `Annotated[..., Body()]`.
* **Kegunaan:**
  * Mengirim payload JSON yang terdiri dari beberapa entitas terpisah dalam satu request (contoh: pengajuan perwalian yang memuat data `mahasiswa`, `dosen`, dan `catatan`).
  * Memaksa tipe data tunggal (seperti `catatan: str`) agar dibaca dari JSON body, bukan dianggap sebagai Query Parameter oleh FastAPI.

---

## 09. Body - Fields

**File:** `fase2_09_body_fields.py`

* **Fungsi:** Menambahkan aturan validasi dan metadata langsung pada atribut di dalam model Pydantic menggunakan `Field()` dari `pydantic`.
* **Kegunaan:**
  * Memastikan data bisnis yang masuk sudah benar sebelum diproses (misal: `min_length=3`, `max_length=50`, `gt=0` untuk harga, `ge=0` untuk stok).
  * Memberikan `description` yang otomatis tampil rapi di dokumentasi Swagger UI (`/docs`).

---

## 10. Body - Nested Models

**File:** `fase2_10_body_nested.py`

* **Fungsi:** Menyusun struktur JSON bertingkat (objek di dalam objek, list of objects, atau `set` untuk data unik) dengan menjadikan satu model Pydantic sebagai tipe data atribut di model lain.
* **Kegunaan:**
  * Menangani struktur data kompleks di aplikasi nyata, misalnya satu `Order` yang punya objek `Alamat` dan daftar `list[Item]`.
  * Memastikan validasi tetap berjalan otomatis sampai ke lapisan JSON terdalam.

---

## 11. Declare Request Example Data

**File:** `fase2_11_example_data.py`

* **Fungsi:** Memberikan contoh payload JSON realistis pada dokumentasi Swagger UI (`/docs`) menggunakan:
  1. `model_config = {"json_schema_extra": {"examples": [...]}}` (level model)
  2. `Field(examples=[...])` (level atribut)
  3. `Body(openapi_examples={...})` (beberapa skenario dalam bentuk dropdown: normal, minimal, invalid)
* **Kegunaan:**
  * Memudahkan developer frontend atau QA saat membaca dokumentasi dan mengetes API tanpa perlu menebak-nebak format data yang valid.

---

## 12. Extra Data Types

**File:** `fase2_12_extra_data_types.py`

* **Fungsi:** Menggunakan tipe data Python lanjutan di luar tipe dasar (`UUID`, `datetime`, `time`, `timedelta`, `Decimal`, `frozenset`) yang otomatis divalidasi dan dikonversi oleh FastAPI.
* **Kegunaan:**
  * **`UUID`**: ID unik yang aman dan sulit ditebak (user ID, transaksi ID).
  * **`datetime` / `time` / `timedelta`**: Langsung bisa dipakai operasi hitung waktu (`+`, `-`) tanpa parsing manual.
  * **`Decimal`**: Perhitungan uang, diskon, dan pajak dengan presisi tinggi (bebas bug pembulatan `float`).
  * **`frozenset`**: Menyimpan kumpulan data unik tanpa duplikat yang tidak bisa diubah.

---

## 13. Cookie Parameters

**File:** `fase2_13_cookie_parameters.py`

* **Fungsi:** Membaca data cookie yang dikirim otomatis oleh browser menggunakan `Annotated[..., Cookie()]`. Wajib memakai `Cookie()` agar tidak dianggap sebagai Query Parameter.
* **Kegunaan:**
  * Autentikasi & session login di aplikasi web (`session_id`, `refresh_token`).
  * Menyimpan preferensi ringan user (`tema`, `bahasa`) atau guest cart.
  * **Catatan:** Browser melarang Swagger UI mengirim custom cookie secara manual, jadi pengetesan akurat dilakukan lewat endpoint `response.set_cookie()` atau `curl.exe -b`.

---

## 14. Header Parameters

**File:** `fase2_14_header_parameters.py`

* **Fungsi:** Membaca metadata HTTP Header menggunakan `Annotated[..., Header()]`. FastAPI otomatis mengubah underscore (`_`) menjadi strip (`-`) secara *case-insensitive*, mendukung header duplikat (`list[str]`), dan bisa mematikan konversi dengan `convert_underscores=False`.
* **Kegunaan:**
  * Autentikasi API & mobile app (`Authorization: Bearer <token>`, `X-API-Key`).
  * Membaca konteks klien (`User-Agent`, `Accept-Language`, `X-App-Version`).
  * Tracking request & keamanan (`X-Request-ID`, `Origin`).

---

## 15. Cookie Parameter Models

**File:** `fase2_15_cookie_models.py`

* **Fungsi:** Membungkus beberapa cookie sekaligus ke dalam satu model Pydantic menggunakan `Annotated[NamaModel, Cookie()]`.
* **Kegunaan:**
  * Merapikan kode jika endpoint butuh membaca banyak cookie sekaligus.
  * Mendukung `model_config = {"extra": "forbid"}` untuk menolak request jika ada cookie asing di luar model.

---

## 16. Header Parameter Models

**File:** `fase2_16_header_models.py`

* **Fungsi:** Membungkus banyak HTTP Header ke dalam satu model Pydantic menggunakan `Annotated[NamaModel, Header()]`.
* **Kegunaan:**
  * Merapikan endpoint yang butuh banyak header sekaligus (misal `Host`, `X-API-Key`, `Accept-Language`, `X-Tag`).
  * Mendukung `Header(convert_underscores=False)` di level model.
  * **Catatan:** Hati-hati saat memakai `extra="forbid"` pada Header Model karena browser dan `curl` otomatis mengirim header bawaan (`Host`, `User-Agent`, `Accept`).

---

## Ringkasan Cepat: Kapan Pakai Apa?

| Sumber Data | Deklarasi FastAPI | Dipakai Untuk |
| :--- | :--- | :--- |
| **Query** | `Query()` / `Annotated[Model, Query()]` | Filter, pencarian, sorting, pagination (`?limit=10&urutkan=termurah`). |
| **Body** | `BaseModel` / `Body()` / `Field()` | Data utama bisnis (JSON transaksi, produk, form, struktur bertingkat). |
| **Cookie** | `Cookie()` / `Annotated[Model, Cookie()]` | Data kecil yang ditanam server di browser & ikut terkirim otomatis (session web, preferensi). |
| **Header** | `Header()` / `Annotated[Model, Header()]` | Metadata request, token akses (`Authorization`, `X-API-Key`), info perangkat & versi app. |