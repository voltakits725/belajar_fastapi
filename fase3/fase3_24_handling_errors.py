from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI(title="Fase 3 - 24: Handling Errors")

db_produk = {
    "p1": {"nama": "Shampoo", "harga": 10000, "stok": 5},
    "p2": {"nama": "Sabun Mandi", "harga": 8000, "stok": 0},
}


# ---------------------------------------------------------
# 1. HTTPException dasar (404 Not Found)
# ---------------------------------------------------------
@app.get("/produk/{produk_id}")
async def baca_produk(produk_id: str):
    if produk_id not in db_produk:
        # WAJIB pakai `raise`, bukan `return`
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produk dengan ID '{produk_id}' tidak ditemukan",
        )
    return db_produk[produk_id]


# ---------------------------------------------------------
# 2. HTTPException + Custom Header
# ---------------------------------------------------------
@app.get("/produk-header/{produk_id}")
async def baca_produk_dengan_header(produk_id: str):
    if produk_id not in db_produk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan",
            headers={"X-Error": "ID produk tidak terdaftar di database"},
        )
    return db_produk[produk_id]


# ---------------------------------------------------------
# 3. Custom Exception + Global Exception Handler
# ---------------------------------------------------------
class StokHabisException(Exception):
    def __init__(self, nama_produk: str):
        self.nama_produk = nama_produk


@app.exception_handler(StokHabisException)
async def stok_habis_handler(request: Request, exc: StokHabisException):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "status": "gagal",
            "kode_error": "STOK_HABIS",
            "pesan": f"Maaf, stok '{exc.nama_produk}' sedang tidak mencukupi.",
            "path": str(request.url.path),
        },
    )


@app.post("/beli/{produk_id}")
async def beli_produk(produk_id: str, jumlah: int):
    if produk_id not in db_produk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan",
        )

    produk = db_produk[produk_id]
    if produk["stok"] < jumlah:
        # Lempar custom exception -> otomatis ditangkap stok_habis_handler
        raise StokHabisException(nama_produk=produk["nama"])

    return {
        "pesan": f"Berhasil membeli {jumlah} {produk['nama']}",
        "total": produk["harga"] * jumlah,
    }


# ---------------------------------------------------------
# 4. Override format error validasi bawaan FastAPI (422)
# ---------------------------------------------------------
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={
            "status": "error_validasi",
            "pesan": "Input tidak valid, cek kembali tipe data yang dikirim.",
            "detail_error": exc.errors(),
        },
    )
