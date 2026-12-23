from fastapi import FastAPI, HTTPException, status
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel

app = FastAPI(title="Fase 3 - 27: Body - Updates")


class Produk(BaseModel):
    nama: str | None = None
    deskripsi: str | None = None
    harga: float | None = None
    pajak: float = 11.0
    tags: list[str] = []


# Simulasi database produk
db_produk = {
    "p1": {
        "nama": "Mouse Wireless",
        "deskripsi": "Sensor 26K DPI, ringan",
        "harga": 250000.0,
        "pajak": 11.0,
        "tags": ["elektronik", "aksesoris"],
    },
    "p2": {
        "nama": "Keyboard Mechanical",
        "deskripsi": "Layout 75%, switch tactile",
        "harga": 650000.0,
        "pajak": 10.0,
        "tags": ["elektronik", "gaming"],
    },
}


# Endpoint bantu untuk melihat kondisi database saat ini
@app.get("/produk/{produk_id}", response_model=Produk)
async def baca_produk(produk_id: str):
    if produk_id not in db_produk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan",
        )
    return db_produk[produk_id]


# ---------------------------------------------------------
# 1. PUT: Timpa seluruh data (Full Update)
# ---------------------------------------------------------
@app.put("/produk/{produk_id}", response_model=Produk)
async def ganti_produk(produk_id: str, produk: Produk):
    if produk_id not in db_produk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan",
        )

    # Semua field ditimpa; field yang tidak dikirim klien akan balik ke nilai default!
    encoded_produk = jsonable_encoder(produk)
    db_produk[produk_id] = encoded_produk
    return encoded_produk


# ---------------------------------------------------------
# 2. PATCH: Update sebagian data saja (Partial Update)
# ---------------------------------------------------------
@app.patch("/produk/{produk_id}", response_model=Produk)
async def ubah_sebagian_produk(produk_id: str, produk: Produk):
    if produk_id not in db_produk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan",
        )

    # Langkah 1: Ambil data lama dari DB -> jadikan objek Pydantic
    stored_data = db_produk[produk_id]
    stored_model = Produk(**stored_data)

    # Langkah 2: Ambil HANYA field yang benar-benar dikirim klien
    update_data = produk.model_dump(exclude_unset=True)

    # Langkah 3: Salin data lama lalu timpa bagian yang berubah saja
    updated_produk = stored_model.model_copy(update=update_data)

    # Langkah 4: Simpan kembali dalam format JSON-compatible
    db_produk[produk_id] = jsonable_encoder(updated_produk)
    return updated_produk
