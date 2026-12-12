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