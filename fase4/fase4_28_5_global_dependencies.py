from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status


# ---------------------------------------------------------
# 1. Dependency Global (akan jalan di SEMUA endpoint)
# ---------------------------------------------------------
async def verify_token(x_token: Annotated[str, Header()]):
    if x_token != "rahasia-global-123":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-Token global tidak valid",
        )


async def catat_akses(request: Request):
    # Otomatis mencatat setiap request yang masuk ke terminal server
    print(f"[LOG GLOBAL] {request.method} {request.url.path}")


# Pasang langsung di instance FastAPI!
app = FastAPI(
    title="Fase 4 - 28.5: Global Dependencies",
    dependencies=[Depends(verify_token), Depends(catat_akses)],
)


# ---------------------------------------------------------
# 2. Dependency Lokal (khusus endpoint tertentu saja)
# ---------------------------------------------------------
async def verify_admin_key(x_admin_key: Annotated[str, Header()]):
    if x_admin_key != "admin-sakti":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Khusus Admin: X-Admin-Key salah",
        )


# ---------------------------------------------------------
# 3. Endpoint biasa (otomatis kena verify_token & catat_akses)
# ---------------------------------------------------------
@app.get("/produk/")
async def baca_produk():
    return [{"id": 1, "nama": "Mouse Wireless"}, {"id": 2, "nama": "Keyboard"}]


@app.get("/pengguna/")
async def baca_pengguna():
    return [{"username": "rafly"}, {"username": "budi"}]


# ---------------------------------------------------------
# 4. Gabungan Global + Lokal (kena verify_token, catat_akses, DAN verify_admin_key)
# ---------------------------------------------------------
@app.get(
    "/admin/pengaturan/",
    dependencies=[Depends(verify_admin_key)],
)
async def baca_pengaturan_admin():
    return {"mode_maintenance": False, "versi_api": "1.0.0"}
