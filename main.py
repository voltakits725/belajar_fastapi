from typing import Annotated, Literal
from fastapi import Body, FastAPI, Path, Query
from pydantic import BaseModel, Field

app = FastAPI(title="API Latihan Pertama")

@app.get("/")
def read_root():
    return {"pesan": "Server FastAPI berjalan"}

@app.get("/produk/{produk_id}")
def get_produk(produk_id: int, detail: bool = False, kategori: str | None = None):
    hasil = {
        "produk_id": produk_id,
        "kategori": kategori,
    }
    if detail:
        hasil["deskripsi"] = "Ini adalah deskripsi produk"
    return hasil
    # return {
    #     "produk_id": produk_id,
    #     "detail": detail,
    #     "kategori": kategori,
    # }
    
@app.get("/mahasiswa/{nim}")
def get_mahasiswa(nim: int, nama: str | None = None, jurusan: str | None = None, semester: int = 1, aktif: bool = True):
    hasil = {
        "nim": nim,
        "nama": nama,
        "jurusan": jurusan,
        "semester": semester,
        "aktif": aktif,
    }
    if aktif:
        hasil["status"] = "Aktif Kuliah"
    else:
        hasil["status"] = "Tidak Aktif Kuliah"
    return hasil
# 1. Definisikan skema data JSON menggunakan BaseModel
class Barang(BaseModel):
    nama: str = "masukan nama barang"
    harga: float
    stok: int = 0                # Opsional karena punya nilai default
    deskripsi: str | None = None # Opsional, default None
    
    
# 2. Gunakan class Barang sebagai type hint di parameter endpoint POST 
@app.post("/barang")
def tambah_barang(barang: Barang):
    # Atributnya bisa langsung diakses pakai titik (dot notation)
    total_aset = barang.harga * barang.stok
    return {
        "pesan": "Barang berhasil disimpan",
        "data": barang,
        "total_nilai_stok": total_aset
    }
    
@app.get("/cari-produk")
def cari_produk(
    # Opsional (default None), tapi JIKA diisi, minimal 3 huruf dan maksimal 30 huruf
    keyword: Annotated[
        str | None,
        Query(
            min_length=3,
            max_length=30,
            title="Kata Kunci Pencarian",
            description="Masukkan minimal 3 karakter untuk mencari produk",
        ),
    ] = None,
    # Wajib diisi (tidak ada '= ...'), dan harus diawali kode 'PRD-' diikuti angka
    kode_gudang: Annotated[
        str,
        Query(pattern=r"^PRD-\d+$"),
    ] = "PRD-01",
):
    return {"keyword": keyword, "kode_gudang": kode_gudang}
    

@app.put("/barang/{barang_id}")
def update_barang(
    # Path parameter wajib >= 1 dan <= 1000
    barang_id: Annotated[int, Path(title="ID Barang", ge=1, le=1000)],
    # Query parameter opsional dengan panjang maksimal 50 karakter
    catatan_revisi: Annotated[str | None, Query(max_length=50)] = None,
    # Request Body JSON
    barang: Barang | None = None,
):
    return {
        "barang_id": barang_id,
        "catatan_revisi": catatan_revisi,
        "data_baru": barang,
    }

class MataKuliah(BaseModel):
    kode: str
    nama: str
    sks: int
    dosen: str | None = None
    
@app.post("/mata-kuliah")
def tambah_matakuliah(mata_kuliah: MataKuliah):
    return {
        "message": "Mata Kuliah berhasil ditambahkan",
        "data": mata_kuliah
    }
    
@app.put("/matakuliah/{mk_id}")
def update_matakuliah(
    # 1. Path Parameter: nama harus sama dengan {mk_id} di URL, validasi 1 - 500
    mk_id: Annotated[int, Path(ge=1, le=500)],
    # 2. Query Parameter: wajib diisi (tidak dikasih '= ...'), panjang 4 - 10 huruf
    semester: Annotated[str, Query(min_length=4, max_length=10)],
    # 3. Request Body: wajib diisi, otomatis dibaca sebagai JSON dari class MataKuliah
    mk: MataKuliah,
):
    return {
        "mk_id": mk_id,
        "semester": semester,
        "data_terbaru": mk,
    }
    
    
# 1. Kelompokkan semua aturan query parameter dalam satu model
class FilterKatalog(BaseModel):
    # Opsional: melarang klien mengirim query parameter liar di luar daftar ini
    model_config = {"extra": "forbid"}

    limit: int = Field(default=10, gt=0, le=100)
    offset: int = Field(default=0, ge=0)
    urutkan: Literal["terbaru", "termurah", "termahal"] = "terbaru"
    keyword: str | None = Field(default=None, min_length=3)


# 2. Pasang model tersebut dengan Query()
# Contoh URL: GET /katalog?limit=5&offset=0&urutkan=termurah&keyword=laptop
@app.get("/katalog")
def get_katalog(filter_query: Annotated[FilterKatalog, Query()]):
    return {"filter_aktif": filter_query}

class Mahasiswa(BaseModel):
    nim: str
    nama:str

class DosenWali(BaseModel):
    nidn: str
    nama_dosen: str
@app.post("/perwalian")
def ajukan_perwalian(
    mahasiswa: Mahasiswa,
    dosen: DosenWali,
    # Nilai tunggal yang dipaksa masuk ke JSON body (bukan query parameter)
    catatan: Annotated[str, Body(min_length=5)],
):
    return {
        "pesan": "Perwalian berhasil diajukan",
        "mahasiswa": mahasiswa,
        "dosen": dosen,
        "catatan": catatan,
    }
    
class Produk(BaseModel):
    nama: str = Field(
        min_length=3,
        max_length=50,
        description="Nama produk minimal 3 karakter",
    )
    harga: float = Field(
        gt=0,
        description="Harga harus lebih besar dari 0",
    )
    stok: int = Field(default=0, ge=0)
    deskripsi: str | None = Field(default=None, max_length=200)


@app.post("/produk")
def buat_produk(produk: Produk):
    return {"pesan": "Produk valid", "data": produk}