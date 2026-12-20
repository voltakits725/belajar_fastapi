from typing import Annotated
from fastapi import Cookie, FastAPI, Response

app = FastAPI(title="Fase 2 - 13: Cookie Parameters")


# ---------------------------------------------------------
# 1. Baca 1 cookie (opsional)
# ---------------------------------------------------------
@app.get("/items/")
async def read_items(ads_id: Annotated[str | None, Cookie()] = None):
    return {"ads_id": ads_id}


# ---------------------------------------------------------
# 2. Baca beberapa cookie + default value & validasi
# ---------------------------------------------------------
@app.get("/preferensi/")
async def baca_preferensi(
    tema: Annotated[str, Cookie(min_length=3)] = "light",
    bahasa: Annotated[str, Cookie()] = "id",
):
    return {
        "tema": tema,
        "bahasa": bahasa,
    }


# ---------------------------------------------------------
# 3. Endpoint bantu buat nanem cookie ke browser (biar gampang tes di /docs)
# ---------------------------------------------------------
@app.post("/set-cookie/")
async def pasang_cookie(response: Response):
    response.set_cookie(key="ads_id", value="promo-desember-2026")
    response.set_cookie(key="tema", value="dark")
    response.set_cookie(key="bahasa", value="en")
    return {"pesan": "Cookie berhasil ditanam di browser! Sekarang coba hit GET /items/ dan /preferensi/"}
