from typing import Annotated
from fastapi import Depends, FastAPI, Query

app = FastAPI(title="Fase 4 - 28.2: Classes as Dependencies")

db_produk = [
    {"id": 1, "nama": "Mouse Wireless", "harga": 250000},
    {"id": 2, "nama": "Keyboard Mechanical", "harga": 650000},
    {"id": 3, "nama": "Monitor 24 Inch", "harga": 2100000},
    {"id": 4, "nama": "Headset Gaming", "harga": 450000},
]


# ---------------------------------------------------------
# 1. Buat Class sebagai Dependency (parameter taruh di __init__)
# ---------------------------------------------------------
class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: Annotated[int, Query(ge=0)] = 0,
        limit: Annotated[int, Query(gt=0, le=100)] = 10,
    ):
        self.q = q
        self.skip = skip
        self.limit = limit


# ---------------------------------------------------------
# 2. Cara eksplisit: sebutkan nama class di dalam Depends(...)
# ---------------------------------------------------------
@app.get("/produk-eksplisit/")
async def baca_produk_eksplisit(
    commons: Annotated[CommonQueryParams, Depends(CommonQueryParams)],
):
    hasil = db_produk
    if commons.q:
        hasil = [p for p in hasil if commons.q.lower() in p["nama"].lower()]
    return {
        "keyword": commons.q,
        "data": hasil[commons.skip : commons.skip + commons.limit],
    }


# ---------------------------------------------------------
# 3. Best Practice (Shortcut): cukup tulis Depends() kosong!
# ---------------------------------------------------------
CommonsDep = Annotated[CommonQueryParams, Depends()]


@app.get("/produk/")
async def baca_produk(commons: CommonsDep):
    hasil = db_produk
    if commons.q:
        hasil = [p for p in hasil if commons.q.lower() in p["nama"].lower()]

    return {
        "filter_aktif": {
            "q": commons.q,
            "skip": commons.skip,
            "limit": commons.limit,
        },
        "data": hasil[commons.skip : commons.skip + commons.limit],
    }
