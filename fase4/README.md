# Catatan Belajar FastAPI — Fase 4: Dependencies & Security (28–29)

Ringkasan lengkap dan detail mengenai konsep, cara kerja kode, serta kegunaan di project nyata untuk seluruh topik di **Fase 4 (Inti FastAPI)**.

---

## Bagian A: Dependencies (Nomor 28)

**Dependency Injection (`Depends`)** adalah mekanisme inti di FastAPI untuk berbagi logika, parameter, validasi, koneksi database, hingga keamanan antar banyak endpoint tanpa perlu copy-paste kode.

---

### 28.1. Dependencies — First Steps
**File:** `fase4_28_1_first_steps.py`

* **Konsep:** Membuat fungsi biasa (`def` atau `async def`) sebagai *dependable* (misalnya untuk parameter pagination `q`, `skip`, `limit`), lalu menyuntikkannya ke endpoint menggunakan `Depends(nama_fungsi)`.
* **Penjelasan Kode & Cara Kerja:**
  * Setiap ada request masuk, FastAPI otomatis memanggil fungsi dependency lebih dulu, memvalidasi parameter di dalamnya, lalu memasukkan hasil `return`-nya ke parameter endpoint.
  * **Type Alias (`CommonsDep = Annotated[dict, Depends(common_parameters)]`):** Best practice agar penulisan di banyak endpoint tetap singkat dan bersih.
  * Parameter di dalam dependency otomatis ikut tampil lengkap dengan validasinya di Swagger UI (`/docs`).

---

### 28.2. Classes as Dependencies
**File:** `fase4_28_2_classes.py`

* **Konsep:** Menggunakan `class` Python (lewat `__init__`) sebagai pengganti fungsi yang me-return `dict`.
* **Keunggulan Utama:**
  * **Autocomplete & Type Checking Penuh:** Data diakses lewat atribut (`commons.q`, `commons.skip`, `commons.limit`), sehingga editor (VS Code) bisa memberikan saran otomatis dan mencegah typo key seperti pada `dict`.
  * **Shortcut `Depends()` Kosong:** Cukup tulis `Annotated[CommonQueryParams, Depends()]` tanpa perlu mengulang nama class di dalam `Depends(...)`—FastAPI otomatis mengenalinya dari type annotation.

---

### 28.3. Sub-dependencies
**File:** `fase4_28_3_sub_dependencies.py`

* **Konsep:** Dependency di dalam dependency (berantai). Satu fungsi dependency bisa memanggil `Depends(...)` ke dependency lainnya sedalam apa pun.
* **Penjelasan Kode & Cara Kerja:**
  * **Chaining (`query_extractor` → `query_or_cookie_extractor`):** Mengambil parameter `q` dari query; jika kosong, otomatis *fallback* membaca dari `Cookie` (`last_query`).
  * **Dependency Caching (`use_cache=True` secara default):** Jika dalam **1 request yang sama** beberapa sub-dependency memanggil dependency yang sama (contoh: `buat_tracking_id`), FastAPI hanya mengeksekusinya **1 kali** lalu membagikan hasilnya ke semuanya.
  * **`use_cache=False`:** Digunakan jika memang butuh fungsi tersebut dijalankan ulang setiap kali dipanggil di dalam request yang sama.
  * Cache hanya berlaku selama 1 request dan tidak bocor ke request berikutnya.

---

### 28.4. Dependencies in Path Operation Decorators
**File:** `fase4_28_4_dependencies_in_decorators.py`

* **Konsep:** Memasang dependency langsung di decorator endpoint lewat parameter `dependencies=[Depends(...)]` saat endpoint **tidak membutuhkan nilai `return`** dari dependency tersebut.
* **Penjelasan Kode & Aturan Main:**
  * Cocok untuk dependency bertipe "satpam" (verifikasi header `X-Token`, `X-Key`, cek role admin, atau rate limiting).
  * Berbentuk `list` dan dieksekusi berurutan dari kiri ke kanan.
  * Jika gagal, dependency bisa langsung melempar `HTTPException` (`401` / `403`) untuk menghentikan request sebelum fungsi endpoint sempat berjalan.
  * Nilai `return` diabaikan, parameter fungsi endpoint tetap bersih, namun header/query yang diminta tetap muncul otomatis di Swagger UI.

---

### 28.5. Global Dependencies
**File:** `fase4_28_5_global_dependencies.py`

* **Konsep:** Mendaftarkan dependency langsung di instance `FastAPI(dependencies=[...])` agar otomatis berlaku ke **seluruh endpoint** di aplikasi.
* **Penjelasan Kode & Catatan Penting:**
  * **Urutan Eksekusi:** Global dependency jalan paling dulu → dilanjutkan dependency di decorator endpoint → terakhir dependency di parameter fungsi.
  * Dapat digabungkan dengan dependency lokal (misal: global untuk cek `X-Token` & logging request, lokal khusus endpoint `/admin/` untuk cek `X-Admin-Key`).
  * **Catatan Project Nyata:** Hati-hati jika aplikasi memiliki endpoint publik seperti `/login` atau `/register`, karena global dependency di level `FastAPI` akan mengunci semuanya. Untuk mengunci sebagian grup endpoint saja, nantinya digunakan `APIRouter(dependencies=[...])`.

---

### 28.6. Dependencies with `yield`
**File:** `fase4_28_6_dependencies_with_yield.py`

* **Konsep:** Menggunakan `yield` (bukan `return`) agar bisa menjalankan kode **sebelum** endpoint dieksekusi (*setup*) dan kode **sesudah** endpoint selesai (*cleanup/teardown*).
* **Penjelasan Kode & Alur Eksekusi:**
  1. **Sebelum `yield` (*Setup*):** Membuka resource (misalnya koneksi session database `FakeDBSession`).
  2. **Saat `yield`:** Menyuntikkan objek koneksi ke endpoint.
  3. **Setelah `yield` di dalam `finally:` (*Cleanup*):** Menutup koneksi (`db.close()`). Blok `finally` **pasti dijalankan** baik endpoint sukses (`200`) maupun error (`404`), sehingga mencegah kebocoran koneksi (*connection leak*).
  * **Error Handling (`try / except / finally`):** Dependency dengan `yield` juga bisa menangkap exception internal dari endpoint (contoh: `DataRusakError`) lalu mengubahnya menjadi `HTTPException` (`400 Bad Request`) yang rapi untuk klien.

---

## Bagian B: Security (Nomor 29)

Sistem keamanan di FastAPI dibangun langsung di atas **Dependencies (`Depends`)** dan mengikuti standar **OAuth2**.

---

### 29.1. Security — First Steps
**File:** `fase4_29_1_security_first_steps.py`

* **Konsep:** Menggunakan `OAuth2PasswordBearer(tokenUrl="token")` untuk membaca token dari header `Authorization: Bearer <token>`.
* **Cara Kerja:**
  * Otomatis memunculkan tombol **Authorize** dan ikon gembok di Swagger UI (`/docs`).
  * Mengekstrak teks token (tanpa kata `Bearer`) dan menyuntikkannya sebagai `str` ke endpoint.
  * Otomatis menolak dengan **`401 Unauthorized`** (disertai header `WWW-Authenticate: Bearer`) jika header kosong atau formatnya bukan `Bearer`.
  * *Tahap ini baru mengekstrak string token mentah, belum memvalidasi ke database dan belum memiliki endpoint `POST /token`.*

---

### 29.2. Security — Get Current User
**File:** `fase4_29_2_get_current_user.py`

* **Konsep:** Menerapkan **Sub-dependencies** untuk mengubah string token mentah dari `oauth2_scheme` menjadi objek Pydantic `User`.
* **Alur Rantai:** `oauth2_scheme` (ambil token) → `get_current_user` (decode token jadi objek `User`) → Endpoint (`CurrentUserDep`).
* **Manfaat:** Endpoint langsung menerima objek `User` lengkap dengan autocomplete VS Code (`current_user.username`, `current_user.email`), tanpa mengulang logika baca token di setiap route.

---

### 29.3. Security — Simple OAuth2
**File:** `fase4_29_3_simple_oauth2.py`

* **Konsep:** Membangun alur login OAuth2 utuh dengan endpoint `POST /token` sehingga tombol **Authorize** di Swagger UI berfungsi penuh.
* **Komponen Utama:**
  * **`OAuth2PasswordRequestForm`:** Dependency bawaan FastAPI untuk menerima `username` dan `password` sebagai **Form Data** (`application/x-www-form-urlencoded`) sesuai standar OAuth2.
  * **Pemisahan Model:** `User` (output aman untuk publik lewat `response_model=User`) vs `UserInDB` (internal server yang menyimpan `hashed_password`).
  * **Format Response Login Wajib:** `{"access_token": "...", "token_type": "bearer"}`.
  * **Rantai 3 Lapis Dependency:**
    1. `oauth2_scheme` → ambil Bearer token.
    2. `get_current_user` → cari user di DB; jika tidak valid tolak dengan `401 Unauthorized`.
    3. `get_current_active_user` → cek status `disabled`; jika akun nonaktif tolak dengan `400 Bad Request` (penting agar token lama milik user yang baru di-ban langsung tidak bisa dipakai).

---

### 29.4. Security — OAuth2 + JWT (Production-Ready)
**File:** `fase4_29_4_oauth2_jwt.py`

* **Konsep:** Meng-upgrade sistem login dengan **Password Hashing asli (`Argon2`)** dan **JSON Web Token (`PyJWT`)** yang ditandatangani serta memiliki batas waktu kedaluwarsa.
* **Library yang Digunakan:** `pip install pyjwt "pwdlib[argon2]"`
* **Komponen Utama:**
  * **Password Hashing (`pwdlib` + Argon2):** Hashing satu arah (`get_password_hash` & `verify_password`). Password asli tidak pernah disimpan di database.
  * **Pembuatan JWT (`create_access_token`):**
    * Menandatangani payload berisi `"sub"` (identitas user) dan `"exp"` (waktu kedaluwarsa dalam UTC, default 30 menit di endpoint `/token`, dengan fallback 15 menit jika `expires_delta` tidak diberikan).
    * Menggunakan `SECRET_KEY` acak (`secrets.token_hex(32)`) dan algoritma `HS256`.
  * **Validasi JWT (`jwt.decode`):** Jika token palsu, isinya diubah, atau sudah melewati waktu `exp`, `PyJWT` melempar `InvalidTokenError` yang langsung diubah menjadi **`401 Unauthorized`**.
  * **Catatan Keamanan Penting:** Payload JWT hanya di-encode Base64 (bisa dibaca siapa saja di `jwt.io`), **bukan dienkripsi**. Jangan pernah menyimpan password atau data rahasia di dalam payload JWT, dan simpan `SECRET_KEY` di environment variable (`.env`) pada aplikasi nyata.

---

## Ringkasan Cepat Fase 4

| Topik | Fitur / Library Utama | Kegunaan di Aplikasi Nyata |
| :--- | :--- | :--- |
| **Dependencies Dasar & Class** (28.1–28.2) | `Depends()`, `Annotated`, `class` | Berbagi parameter query/pagination dengan autocomplete penuh. |
| **Sub-dependencies** (28.3) | Chaining `Depends`, `use_cache` | Membangun alur bertingkat & efisiensi eksekusi per request. |
| **Decorator & Global** (28.4–28.5) | `dependencies=[Depends(...)]` | Validasi header/satpam di level endpoint maupun seluruh aplikasi. |
| **Dependencies `yield`** (28.6) | `yield`, `try / except / finally` | Membuka & menutup koneksi database otomatis tanpa kebocoran. |
| **Security & OAuth2** (29.1–29.3) | `OAuth2PasswordBearer`, `OAuth2PasswordRequestForm` | Ekstraksi Bearer token, login form OAuth2, dan pengecekan user aktif. |
| **OAuth2 + JWT** (29.4) | `PyJWT`, `pwdlib[argon2]` | Autentikasi aman standar industri dengan password hashing & token kedaluwarsa. |