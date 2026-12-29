from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

app = FastAPI(title="Fase 4 - 29.2: Security - Get Current User")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# ---------------------------------------------------------
# 1. Buat Pydantic model untuk merepresentasikan data User
# ---------------------------------------------------------
class User(BaseModel):
    username: str
    email: str | None = None
    nama_lengkap: str | None = None
    disabled: bool | None = None


# ---------------------------------------------------------
# 2. Simulasi decode token -> ubah string jadi objek User
#    (Di 29.3 diganti lookup DB + cek password, di 29.4 jadi JWT)
# ---------------------------------------------------------
def fake_decode_token(token: str) -> User:
    return User(
        username=token + "_fakedecoded",
        email="budi@example.com",
        nama_lengkap="Budi",
        disabled=False,
    )


# ---------------------------------------------------------
# 3. Sub-dependency: token (oauth2_scheme) -> objek User
# ---------------------------------------------------------
async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    user = fake_decode_token(token)
    return user


# Type Alias supaya rapi dipakai ulang di banyak endpoint
CurrentUserDep = Annotated[User, Depends(get_current_user)]


# ---------------------------------------------------------
# 4. Endpoint langsung menerima objek User, bukan string token mentah
# ---------------------------------------------------------
@app.get("/users/me/")
async def baca_user_saat_ini(current_user: CurrentUserDep):
    return current_user


# Bukti reuse: endpoint lain otomatis dapat objek User + autocomplete VS Code
@app.get("/users/me/items/")
async def baca_item_milik_user(current_user: CurrentUserDep):
    return {
        "pemilik": current_user.username,
        "email_pemilik": current_user.email,
        "items": [{"id": 1, "nama": "Laptop Kerja"}],
    }
