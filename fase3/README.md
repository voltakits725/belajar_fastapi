# Catatan Belajar FastAPI — Fase 3: Response, Form, File & Konfigurasi (17–27)

Ringkasan lengkap penjelasan kode, fungsi, dan kegunaan di project nyata untuk seluruh topik di **Fase 3**.

---

## 17. Response Model - Return Type

**File:** `fase3_17_response_model.py`

* **Fungsi:** Mengatur bentuk data yang dikembalikan oleh endpoint menggunakan Return Type Python (`-> NamaModel`) atau parameter `response_model=...` di decorator.
* **Penjelasan Kode & Kegunaan:**
  * **Filter data sensitif:** Saat `register_user` me-return objek `UserIn` (yang punya `password`) dengan return type `-> BaseUser`, FastAPI otomatis mencegat dan membuang field `password` sebelum dikirim jadi JSON.
  * **`response_model_exclude_unset=True`:** Menyembunyikan field yang nilainya masih default (tidak diset di data asli) agar JSON response lebih ringkas.
  * **Dokumentasi otomatis:** Struktur output langsung tampil jelas di Swagger UI (`/docs`).

---

## 18. Extra Models

**File:** `fase3_18_extra_models.py`

* **Fungsi:** Memisahkan model Pydantic berdasarkan perannya (`UserIn`, `UserOut`, `UserInDB`) tanpa menulis ulang field yang sama, serta menangani response dinamis.
* **Penjelasan Kode & Kegunaan:**
  * **Inheritance (`UserBase`):** Field umum ditaruh di class induk, lalu diwarisi oleh `UserIn` (+ `password`), `UserInDB` (+ `hashed_password`), dan `UserOut` (bersih tanpa password).
  * **Unpacking (`**user_in.model_dump()`):** Cara cepat memindahkan data dari `UserIn` ke `UserInDB`. Field `password` otomatis dibuang karena tidak ada di `UserInDB`.
  * **Union (`Pesawat | Mobil`):** Endpoint bisa mengembalikan salah satu dari beberapa model berbeda (taruh model yang lebih spesifik di depan).
  * **`dict[str, float]`:** Cocok untuk response dengan key yang dinamis (misal daftar kurs mata uang).

---

## 19. Response Status Code

**File:** `fase3_19_response_status_code.py`

* **Fungsi:** Mengubah HTTP status code bawaan (`200 OK`) menjadi status code yang lebih akurat sesuai aksi REST API lewat parameter `status_code=...` di decorator.
* **Penjelasan Kode & Kegunaan:**
  * Best practice menggunakan konstanta `status` dari FastAPI agar terbantu autocomplete dan minim typo:
    * `status.HTTP_201_CREATED` — berhasil membuat data baru (`POST`).
    * `status.HTTP_202_ACCEPTED` — request diterima untuk diproses di background/antrean.
    * `status.HTTP_204_NO_CONTENT` — sukses tanpa mengembalikan body (umum untuk `DELETE`, wajib `return None`).

---

## 20. Form Data

**File:** `fase3_20_form_data.py`

* **Fungsi:** Menerima data dari HTML Form (`application/x-www-form-urlencoded`) menggunakan `Annotated[..., Form()]`. Membutuhkan library `python-multipart`.
* **Penjelasan Kode & Kegunaan:**
  * Wajib ditulis `Form()` agar tidak dianggap sebagai Query Parameter.
  * Mendukung aturan validasi langsung seperti `min_length`, `max_length`, `ge`, `le`.
  * Banyak dipakai untuk submit `<form>` HTML dan endpoint login standar OAuth2.
  * **Catatan:** Tidak bisa dicampur dengan JSON `Body` di satu endpoint yang sama.

---

## 21. Form Models

**File:** `fase3_21_form_models.py`

* **Fungsi:** Mengelompokkan banyak input form ke dalam satu model Pydantic menggunakan `Annotated[NamaModel, Form()]`.
* **Penjelasan Kode & Kegunaan:**
  * Membuat kode endpoint jauh lebih rapi saat form memiliki banyak field, dan validasinya ditaruh di `Field(...)` dalam class.
  * **`model_config = {"extra": "forbid"}`:** Menolak seluruh request dengan error `422 extra_forbidden` jika klien mengirim field form asing yang tidak terdaftar di model (misal menyusupkan `role=admin`).

---

## 22. Request Files

**File:** `fase3_22_request_files.py`

* **Fungsi:** Menerima upload file dari klien dengan encoding `multipart/form-data`.
* **Penjelasan Kode & Kegunaan:**
  * **`Annotated[bytes, File()]`:** Membaca seluruh isi file langsung ke RAM sebagai `bytes`. Hanya cocok untuk file sangat kecil.
  * **`UploadFile` *(rekomendasi utama)*:** Menggunakan *spooled file* (hemat RAM untuk file besar), menyediakan metadata (`file.filename`, `file.content_type`), dan dibaca secara async lewat `await file.read()`.
  * Mendukung upload opsional (`UploadFile | None = None`) dan multi-file (`list[UploadFile]`).

---

## 23. Request Forms and Files

**File:** `fase3_23_request_forms_and_files.py`

* **Fungsi:** Menggabungkan input teks/angka (`Form()`) dan upload file (`UploadFile` / `File()`) dalam satu endpoint yang sama.
* **Penjelasan Kode & Kegunaan:**
  * Kasus nyata: form tambah produk yang mengirim `nama`, `harga`, `deskripsi`, sekaligus file `foto` dalam satu request `multipart/form-data`.
  * Tetap wajib menyertakan `Form()` pada field non-file agar tidak berubah jadi Query Parameter, dan tidak bisa digabung dengan JSON `Body`.

---

## 24. Handling Errors

**File:** `fase3_24_handling_errors.py`

* **Fungsi:** Menghentikan eksekusi endpoint secara terkontrol dan mengirimkan respon error HTTP yang jelas ke klien.
* **Penjelasan Kode & Kegunaan:**
  * **`raise HTTPException(...)`:** Cara standar melempar error (misal `404 Not Found`). Wajib pakai `raise` (bukan `return`) dan bisa menyisipkan `headers` custom.
  * **Custom Exception + `@app.exception_handler`:** Membuat error khusus sesuai logika bisnis (misal `StokHabisException`) dan menangkapnya secara global agar format JSON error konsisten.
  * **Override `RequestValidationError`:** Mengubah format respon error validasi `422` bawaan FastAPI sesuai kebutuhan frontend.

---

## 25. Path Operation Configuration

**File:** `fase3_25_path_operation_config.py`

* **Fungsi:** Merapikan dan memperkaya tampilan dokumentasi OpenAPI / Swagger UI (`/docs`) langsung dari decorator endpoint.
* **Penjelasan Kode & Kegunaan:**
  * **`tags=[Tags.produk]`:** Mengelompokkan endpoint per kategori menggunakan `Enum` agar konsisten dan anti-typo.
  * **`summary` & `description`:** Memberi judul singkat dan penjelasan endpoint.
  * **Docstring (`"""..."""`):** Jika deskripsi panjang, taruh di docstring fungsi—FastAPI otomatis merendernya sebagai **Markdown**.
  * **`response_description`:** Mengubah teks default `"Successful Response"` di dokumentasi.
  * **`deprecated=True`:** Menandai endpoint lama (dicoret di `/docs`) tanpa langsung mematikannya.

---

## 26. JSON Compatible Encoder

**File:** `fase3_26_json_compatible_encoder.py`

* **Fungsi:** Mengubah model Pydantic (yang berisi tipe data non-JSON seperti `datetime`, `UUID`, `set`, `Decimal`) menjadi `dict` Python biasa yang aman untuk JSON menggunakan `jsonable_encoder(...)`.
* **Penjelasan Kode & Kegunaan:**
  * Berbeda dengan `model_dump()` yang masih menyisakan objek `datetime`/`UUID`/`set`, `jsonable_encoder()` langsung mengonversinya menjadi `str` dan `list`.
  * **Kegunaan utama:** Menyimpan data ke database NoSQL/JSON dan mengirim data lewat `JSONResponse(content=...)` manual agar tidak terkena error `500 TypeError: Object is not JSON serializable`.

---

## 27. Body - Updates

**File:** `fase3_27_body_updates.py`

* **Fungsi:** Memperbarui data yang sudah ada di database dengan membedakan **`PUT`** (timpa total) dan **`PATCH`** (ubah sebagian).
* **Penjelasan Kode & Kegunaan:**
  * **`PUT` (Full Update):** Menimpa seluruh data lama. Jika ada field yang tidak dikirim klien, field tersebut akan tertimpa nilai default (`None` / `[]`).
  * **`PATCH` (Partial Update):** Hanya mengubah field yang benar-benar dikirim klien dengan 3 langkah inti Pydantic v2:
    1. Ambil data lama -> masukkan ke model: `stored_model = Produk(**stored_data)`
    2. Ambil field yang dikirim saja: `update_data = produk.model_dump(exclude_unset=True)`
    3. Gabungkan perubahan: `updated_produk = stored_model.model_copy(update=update_data)`, lalu simpan pakai `jsonable_encoder(...)`.

---

## Ringkasan Cepat Fase 3

| Topik | Fitur Utama FastAPI | Kegunaan Utama |
| :--- | :--- | :--- |
| **Response & Model** (17–19) | `response_model`, `UserBase`, `status.HTTP_*` | Menyaring data sensitif, memisahkan model In/Out/DB, mengatur HTTP status code. |
| **Form & File** (20–23) | `Form()`, `File()`, `UploadFile` | Menerima data HTML form, form model ketat (`extra="forbid"`), dan upload file. |
| **Error & Docs** (24–25) | `HTTPException`, `@app.exception_handler`, `tags`, `deprecated` | Penanganan error terstruktur & merapikan dokumentasi Swagger UI. |
| **Encoder & Update** (26–27) | `jsonable_encoder`, `exclude_unset=True`, `model_copy(update=...)` | Konversi data ke format JSON-compatible & partial update (`PATCH`) yang aman. |