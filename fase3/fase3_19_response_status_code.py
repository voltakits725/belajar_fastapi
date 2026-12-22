from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI(title="Fase 3 - 19: Response Status Code")


class Produk(BaseModel):
    nama: str
    harga: float


db_produk: dict[int, Produk] = {
    1: Produk(nama="Mouse Wireless", harga=250000.0),
    2: Produk(nama="Keyboard Mechanical", harga=650000.0),
}


# ---------------------------------------------------------
# 1. Pakai angka langsung (bisa, tapi kurang disarankan)
# ---------------------------------------------------------
@app.post("/items-manual/", status_code=201)
async def buat_item_manual(nama: str):
    return {"nama": nama}


# ---------------------------------------------------------
# 2. Best Practice: pakai konstanta `status` (201 Created)
# ---------------------------------------------------------
@app.post("/produk/", status_code=status.HTTP_201_CREATED)
async def buat_produk(produk: Produk):
    id_baru = max(db_produk.keys(), default=0) + 1
    db_produk[id_baru] = produk
    return {"id": id_baru, "produk": produk}


# ---------------------------------------------------------
# 3. 202 Accepted (cocok untuk proses berat / antrean)
# ---------------------------------------------------------
@app.post("/laporan/ekspor/", status_code=status.HTTP_202_ACCEPTED)
async def ekspor_laporan(bulan: str):
    return {
        "pesan": f"Permintaan ekspor laporan bulan {bulan} diterima dan sedang diproses"
    }


# ---------------------------------------------------------
# 4. 204 No Content (umum untuk DELETE, wajib tanpa return body)
# ---------------------------------------------------------
@app.delete("/produk/{produk_id}", status_code=status.HTTP_204_NO_CONTENT)
async def hapus_produk(produk_id: int):
    db_produk.pop(produk_id, None)
    # Khusus 204 No Content, jangan return data apa pun (cukup return None / kosong)
    return None
