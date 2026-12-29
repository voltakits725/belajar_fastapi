from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status

app = FastAPI(title="Fase 4 - 28.6: Dependencies with yield")


# ---------------------------------------------------------
# 1. Simulasi class koneksi database sederhana
# ---------------------------------------------------------
class FakeDBSession:
    def __init__(self):
        self.terbuka = True
        self.data = {
            1: {"id": 1, "nama": "Mouse Wireless", "harga": 250000},
            2: {"id": 2, "nama": "Keyboard Mechanical", "harga": 650000},
        }

    def ambil_semua(self) -> list[dict]:
        return list(self.data.values())

    def cari_produk(self, produk_id: int) -> dict | None:
        return self.data.get(produk_id)

    def close(self):
        self.terbuka = False


# ---------------------------------------------------------
# 2. Dependency dengan `yield` (Setup -> Yield -> Cleanup)
# ---------------------------------------------------------
def get_db():
    db = FakeDBSession()
    print("[1] Buka koneksi database")
    try:
        # Nilai ini disuntikkan ke parameter endpoint
        yield db
    finally:
        # Tetap jalan baik endpoint sukses maupun kena error
        db.close()
        print("[3] Tutup koneksi database (cleanup selesai)\n")


DBDep = Annotated[FakeDBSession, Depends(get_db)]


@app.get("/produk/")
def baca_semua_produk(db: DBDep):
    print("[2] Ambil semua data produk di endpoint")
    return {"data": db.ambil_semua()}


@app.get("/produk/{produk_id}")
def baca_satu_produk(produk_id: int, db: DBDep):
    print(f"[2] Cari produk ID {produk_id} di endpoint")
    produk = db.cari_produk(produk_id)
    if not produk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produk ID {produk_id} tidak ditemukan",
        )
    return produk


# ---------------------------------------------------------
# 3. Menangkap error internal dengan try / except / finally
# ---------------------------------------------------------
class DataRusakError(Exception):
    pass


def get_service():
    print("[1] Menyiapkan service")
    try:
        yield "service-siap"
    except DataRusakError as exc:
        print(f"[2b] Menangkap error internal: {exc}")
        # Ubah error internal menjadi response HTTP yang rapi untuk klien
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Data tidak bisa diproses: {exc}",
        )
    finally:
        print("[3] Membereskan resource service\n")


@app.get("/simulasi-error/")
def tes_error(
    service: Annotated[str, Depends(get_service)],
    picu_error: bool = False,
):
    print(f"[2] Endpoint jalan dengan status: {service}")
    if picu_error:
        raise DataRusakError("Format kolom harga tidak valid")
    return {"pesan": "Proses normal selesai", "service": service}
