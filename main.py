from fastapi import FastAPI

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