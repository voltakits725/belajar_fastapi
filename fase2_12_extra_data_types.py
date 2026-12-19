from datetime import datetime, time, timedelta
from decimal import Decimal
from typing import Annotated
from uuid import UUID
from fastapi import Body, FastAPI
from pydantic import BaseModel

app = FastAPI(title="Fase 2 - 12: Extra Data Types")

@app.put("/sesi/{sesi_id}")
async def atur_sesi(
    sesi_id: UUID,
    waktu_mulai: Annotated[datetime, Body()],
    waktu_selesai: Annotated[datetime, Body()],
    jeda_istirahat: Annotated[timedelta | None, Body()] = None,
    jam_pengingat: Annotated[time | None, Body()] = None,
):
    # Karena sudah otomatis jadi objek datetime & timedelta,
    # bisa langsung dihitung pakai operator +/-
    mulai_efektif = waktu_mulai + jeda_istirahat if jeda_istirahat else waktu_mulai
    total_durasi = waktu_selesai - mulai_efektif

    return {
        "sesi_id": sesi_id,
        "waktu_mulai": waktu_mulai,
        "waktu_selesai": waktu_selesai,
        "jeda_istirahat": jeda_istirahat,
        "mulai_efektif": mulai_efektif,
        "total_durasi_detik": total_durasi.total_seconds(),
        "jam_pengingat": jam_pengingat,
    }
    
# ---------------------------------------------------------
# 2. Decimal (presisi uang) & frozenset (unik/tanpa duplikat)
# ---------------------------------------------------------
class Transaksi(BaseModel):
    transaksi_id: UUID
    harga_satuan: Decimal
    diskon: Decimal = 0
    pajak: Decimal
    tags: frozenset[str] = frozenset()
    model_config={
        "json_schema_extra":{
            "examples":[
                {
                    "transaksi_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
                    "harga_satuan": 100000.00,
                    "diskon": 0.1,
                    "pajak": 0.11,
                    "tags": ["elektronik", "promo"],
                },
            ]
        }
    }


@app.post("/transaksi/")
async def buat_transaksi(trx: Transaksi):
    potongan_diskon = trx.harga_satuan * trx.diskon
    harga_setelah_diskon = trx.harga_satuan - potongan_diskon
    nominal_pajak = harga_setelah_diskon * trx.pajak
    total = harga_setelah_diskon + nominal_pajak
    return {
        "transaksi_id": trx.transaksi_id,
        "total": total,
        "tags_unik": trx.tags,
    }