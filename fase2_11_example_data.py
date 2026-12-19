from typing import Annotated
from fastapi import Body, FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 2 - 11: Declare Request Example Data")


# ---------------------------------------------------------
# 1. Contoh utuh di level Model (model_config)
# ---------------------------------------------------------
class Produk(BaseModel):
    nama: str
    deskripsi: str | None = None
    harga: float
    diskon: float | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "nama": "Keyboard Mechanical 75%",
                    "deskripsi": "Switch tactile, hotswap",
                    "harga": 650000.0,
                    "diskon": 50000.0,
                }
            ]
        }
    }


@app.put("/produk/{produk_id}")
async def update_produk(produk_id: int, produk: Produk):
    return {"produk_id": produk_id, "produk": produk}


# ---------------------------------------------------------
# 2. Contoh per-field pakai Field(examples=[...])
# ---------------------------------------------------------
class Pelanggan(BaseModel):
    nama: str = Field(examples=["Budi Santoso"])
    email: str = Field(examples=["budi@contoh.id"])
    poin: int = Field(default=0, examples=[150])


@app.post("/pelanggan/")
async def buat_pelanggan(pelanggan: Pelanggan):
    return {"pelanggan": pelanggan}


# ---------------------------------------------------------
# 3. Banyak skenario (Dropdown di /docs) pakai openapi_examples
# ---------------------------------------------------------
class Pesanan(BaseModel):
    kode_barang: str
    jumlah: int
    catatan: str | None = None


@app.put("/pesanan/{pesanan_id}")
async def update_pesanan(
    pesanan_id: int,
    pesanan: Annotated[
        Pesanan,
        Body(
            openapi_examples={
                "normal": {
                    "summary": "Pesanan standar",
                    "description": "Contoh payload lengkap yang valid.",
                    "value": {
                        "kode_barang": "BRG-001",
                        "jumlah": 2,
                        "catatan": "Packing bubble wrap",
                    },
                },
                "minimal": {
                    "summary": "Pesanan minimal",
                    "description": "Field opsional (catatan) tidak diisi.",
                    "value": {
                        "kode_barang": "BRG-002",
                        "jumlah": 1,
                    },
                },
                "invalid": {
                    "summary": "Contoh data salah (buat tes error)",
                    "description": "Field jumlah diisi teks, harusnya kena error 422.",
                    "value": {
                        "kode_barang": "BRG-099",
                        "jumlah": "lima",
                    },
                },
            }
        ),
    ],
):
    return {"pesanan_id": pesanan_id, "pesanan": pesanan}
