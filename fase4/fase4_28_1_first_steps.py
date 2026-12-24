from typing import Annotated
from fastapi import Depends, FastAPI, Query

app = FastAPI(title="Fase 4 - 28: Dependencies - First Steps")


# ---------------------------------------------------------
# 1. Buat fungsi dependency (bisa def biasa atau async def)
# ---------------------------------------------------------
async def common_parameters(
    q: str | None = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(gt=0, le=100)] = 10,
):
    return {"q": q, "skip": skip, "limit": limit}


# Simpan Annotated + Depends ke dalam Type Alias biar nggak ngetik panjang berulang kali
CommonsDep = Annotated[dict, Depends(common_parameters)]


# ---------------------------------------------------------
# 2. Contoh data simulasi
# ---------------------------------------------------------
db_produk = [
    {"id": 1, "nama": "Mouse Wireless"},
    {"id": 2, "nama": "Keyboard Mechanical"},
    {"id": 3, "nama": "Monitor 24 Inch"},
    {"id": 4, "nama": "Headset Gaming"},
]

db_pengguna = [
    {"id": 1, "username": "rafly"},
    {"id": 2, "username": "budi"},
    {"id": 3, "username": "siti"},
]


# ---------------------------------------------------------
# 3. Pasang dependency ke banyak endpoint sekaligus
# ---------------------------------------------------------
@app.get("/produk/")
async def baca_produk(commons: CommonsDep):
    hasil = db_produk
    if commons["q"]:
        hasil = [
            p for p in hasil if commons["q"].lower() in p["nama"].lower()
        ]
    skip = commons["skip"]
    limit = commons["limit"]
    return {
        "filter_aktif": commons,
        "data": hasil[skip : skip + limit],
    }


@app.get("/pengguna/")
async def baca_pengguna(commons: CommonsDep):
    hasil = db_pengguna
    if commons["q"]:
        hasil = [
            u for u in hasil if commons["q"].lower() in u["username"].lower()
        ]
    skip = commons["skip"]
    limit = commons["limit"]
    return {
        "filter_aktif": commons,
        "data": hasil[skip : skip + limit],
    }
