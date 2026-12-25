from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException, status

app = FastAPI(title="Fase 4 - 28.4: Dependencies in Path Operation Decorators")


# ---------------------------------------------------------
# 1. Dependency "satpam" untuk validasi Header
# ---------------------------------------------------------
async def verify_token(x_token: Annotated[str, Header()]):
    if x_token != "rahasia-token-123":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-Token tidak valid",
        )


async def verify_key(x_key: Annotated[str, Header()]):
    if x_key != "kunci-super-aman":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="X-Key tidak memiliki akses",
        )
    # Nilai return ini akan diabaikan jika dipasang di decorator dependencies=[...]
    return x_key


# ---------------------------------------------------------
# 2. Pasang beberapa dependency sekaligus di decorator
#    Perhatikan: parameter fungsi baca_laporan() tetap bersih/kosong!
# ---------------------------------------------------------
@app.get(
    "/laporan-rahasia/",
    dependencies=[Depends(verify_token), Depends(verify_key)],
)
async def baca_laporan():
    return {
        "judul": "Laporan Keuangan Q4",
        "omzet": 150000000,
        "status": "Akses terverifikasi",
    }


# ---------------------------------------------------------
# 3. Bisa digabung juga dengan path/query parameter biasa di fungsi
# ---------------------------------------------------------
db_produk = {
    1: "Mouse Wireless",
    2: "Keyboard Mechanical",
}


@app.delete(
    "/produk/{produk_id}",
    dependencies=[Depends(verify_key)],
)
async def hapus_produk(produk_id: int):
    if produk_id not in db_produk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan",
        )
    nama = db_produk.pop(produk_id)
    return {"pesan": f"Produk '{nama}' berhasil dihapus"}
