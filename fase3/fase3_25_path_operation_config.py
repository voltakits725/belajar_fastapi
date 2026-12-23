from enum import Enum
from fastapi import FastAPI, status
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 3 - 25: Path Operation Configuration")


# Best practice: pakai Enum untuk tags supaya konsisten dan anti-typo
class Tags(Enum):
    produk = "Produk"
    pengguna = "Pengguna"
    arsip = "Endpoint Lama"


class Produk(BaseModel):
    nama: str = Field(examples=["Keyboard Mechanical 75%"])
    harga: float = Field(examples=[650000.0])
    deskripsi: str | None = Field(default=None, examples=["Switch tactile, hotswap"])
    tags: set[str] = Field(default=set(), examples=[["mechanical", "wireless"]])



# ---------------------------------------------------------
# 1. Tags, Summary, Description, dan Response Description
# ---------------------------------------------------------
@app.post(
    "/produk/",
    response_model=Produk,
    status_code=status.HTTP_201_CREATED,
    tags=[Tags.produk],
    summary="Buat produk baru",
    description="Endpoint ini digunakan untuk menambahkan data produk baru ke dalam katalog toko.",
    response_description="Data produk yang berhasil disimpan",
)
async def buat_produk(produk: Produk):
    return produk


# ---------------------------------------------------------
# 2. Deskripsi panjang pakai Docstring (support Markdown!)
# ---------------------------------------------------------
@app.get(
    "/produk/",
    tags=[Tags.produk],
    summary="Ambil daftar produk",
    response_description="Daftar seluruh produk aktif",
    description="Endpoint ini digunakan untuk mengambil daftar produk yang tersedia di katalog toko.",
)
async def ambil_produk():
    """
    Mengambil daftar produk yang tersedia di katalog dengan detail:

    - **nama**: nama produk
    - **harga**: harga jual dalam Rupiah
    - **deskripsi**: keterangan singkat produk *(opsional)*
    - **tags**: label kategori unik
    """
    return [
        {"nama": "Mouse Wireless", "harga": 250000.0},
        {"nama": "Keyboard Mechanical", "harga": 650000.0},
    ]


# ---------------------------------------------------------
# 3. Grouping endpoint ke tag berbeda
# ---------------------------------------------------------
@app.get("/pengguna/", tags=[Tags.pengguna], summary="Ambil daftar pengguna")
async def ambil_pengguna():
    return [{"username": "rafly"}, {"username": "budi"}]


# ---------------------------------------------------------
# 4. Menandai endpoint lama dengan deprecated=True
# ---------------------------------------------------------
@app.get(
    "/v1/items/",
    tags=[Tags.arsip],
    summary="Ambil item (versi lama)",
    deprecated=True,
)
async def ambil_item_lama():
    return [{"item_id": "lama-01", "catatan": "Gunakan endpoint /produk/ sebagai gantinya"}]
