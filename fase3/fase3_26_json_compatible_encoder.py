from datetime import datetime
from uuid import UUID, uuid4

from fastapi import FastAPI, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 3 - 26: JSON Compatible Encoder")

# Simulasi database yang hanya menerima data JSON-compatible (dict biasa)
fake_db: dict[str, dict] = {}


class Artikel(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    judul: str
    waktu_dibuat: datetime
    deskripsi: str | None = None
    tags: set[str] = set()


# ---------------------------------------------------------
# 1. Simpan ke "database" JSON-compatible pakai jsonable_encoder
# ---------------------------------------------------------
@app.put("/artikel/{artikel_id}")
async def simpan_artikel(artikel_id: str, artikel: Artikel):
    # Bandingkan tipe data sebelum vs sesudah jsonable_encoder di terminal
    raw_dict = artikel.model_dump()
    json_compatible_data = jsonable_encoder(artikel)

    print("=== PERBANDINGAN TIPE DATA ===")
    print("model_dump() -> waktu_dibuat:", type(raw_dict["waktu_dibuat"]))
    print("jsonable_encoder() -> waktu_dibuat:", type(json_compatible_data["waktu_dibuat"]))
    print("model_dump() -> tags:", type(raw_dict["tags"]))
    print("jsonable_encoder() -> tags:", type(json_compatible_data["tags"]))

    fake_db[artikel_id] = json_compatible_data
    return {
        "pesan": "Artikel berhasil dikonversi dan disimpan",
        "tersimpan": fake_db[artikel_id],
    }


# ---------------------------------------------------------
# 2. Kasus nyata: Kirim Pydantic model lewat JSONResponse manual
# ---------------------------------------------------------
@app.post("/artikel/custom-response/")
async def buat_artikel_custom(artikel: Artikel):
    # Kalau pakai content=artikel.model_dump() -> bakal ERROR 500
    # karena JSONResponse tidak bisa serialisasi UUID, datetime, dan set!
    #encoded_data = artikel.model_dump()
    encoded_data = jsonable_encoder(artikel)
    
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={
            "status": "sukses",
            "data": encoded_data,
        },
        headers={"X-Custom-Header": "encoded-with-jsonable"},
    )
