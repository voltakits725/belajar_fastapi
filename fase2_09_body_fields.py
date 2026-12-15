from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 2 - 09 Body Fields")


# Gunakan Field() dari pydantic untuk memvalidasi atribut di dalam model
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