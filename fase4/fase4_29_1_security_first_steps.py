from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer

app = FastAPI(title="Fase 4 - 29.1: Security - First Steps")

# ---------------------------------------------------------
# 1. Buat skema keamanan OAuth2PasswordBearer
#    tokenUrl="token" memberi tahu Swagger UI endpoint login (dibuat di 29.3)
# ---------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Simpan di Type Alias supaya rapi kalau dipakai di banyak endpoint
TokenDep = Annotated[str, Depends(oauth2_scheme)]


# ---------------------------------------------------------
# 2. Endpoint yang butuh header "Authorization: Bearer <token>"
# ---------------------------------------------------------
@app.get("/items/")
async def baca_items(token: TokenDep):
    # Di tahap First Steps ini, token cuma diambil sebagai string (belum divalidasi ke DB)
    return {"token_diterima": token}


# ---------------------------------------------------------
# 3. Endpoint publik (tanpa oauth2_scheme -> tidak kena gembok)
# ---------------------------------------------------------
@app.get("/publik/")
async def baca_publik():
    return {"pesan": "Endpoint ini bebas diakses tanpa token"}
