from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

app = FastAPI(title="Fase 4 - 29.3: Security - Simple OAuth2")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# ---------------------------------------------------------
# 1. Model User (publik) vs UserInDB (internal dengan password)
# ---------------------------------------------------------
class User(BaseModel):
    username: str
    email: str | None = None
    nama_lengkap: str | None = None
    disabled: bool | None = None


class UserInDB(User):
    hashed_password: str


# ---------------------------------------------------------
# 2. Simulasi Database User & Fungsi Hashing Sederhana
#    (Password asli: rafly -> "rahasia123", budi -> "budi123")
# ---------------------------------------------------------
def fake_hash_password(password: str) -> str:
    return "fakehashed_" + password


fake_users_db = {
    "rafly": {
        "username": "rafly",
        "nama_lengkap": "Rafly",
        "email": "rafly@example.com",
        "hashed_password": fake_hash_password("rahasia123"),
        "disabled": False,
    },
    "budi": {
        "username": "budi",
        "nama_lengkap": "Budi Santoso",
        "email": "budi@example.com",
        "hashed_password": fake_hash_password("budi123"),
        "disabled": True,  # Akun dinonaktifkan untuk tes 400 Bad Request
    },
}


def get_user(db: dict, username: str) -> UserInDB | None:
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)
    return None


def fake_decode_token(token: str) -> UserInDB | None:
    # Di 29.3, token masih berupa username; di 29.4 akan diganti JWT
    return get_user(fake_users_db, token)


# ---------------------------------------------------------
# 3. Rantai Sub-dependencies: Token -> User -> Active User
# ---------------------------------------------------------
async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> UserInDB:
    user = fake_decode_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kredensial tidak valid",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def get_current_active_user(
    current_user: Annotated[UserInDB, Depends(get_current_user)],
) -> UserInDB:
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Akun pengguna tidak aktif",
        )
    return current_user


ActiveUserDep = Annotated[UserInDB, Depends(get_current_active_user)]


# ---------------------------------------------------------
# 4. Endpoint Login: POST /token (otomatis dipanggil tombol Authorize)
# ---------------------------------------------------------
@app.post("/token")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = get_user(fake_users_db, form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username atau password salah",
        )

    hashed_input = fake_hash_password(form_data.password)
    if hashed_input != user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username atau password salah",
        )

    return {"access_token": user.username, "token_type": "bearer"}


# ---------------------------------------------------------
# 5. Endpoint Terproteksi
#    Pakai response_model=User supaya hashed_password otomatis dibuang!
# ---------------------------------------------------------
@app.get("/users/me/", response_model=User)
async def baca_user_saat_ini(current_user: ActiveUserDep):
    return current_user


@app.get("/users/me/items/")
async def baca_item_milik_user(current_user: ActiveUserDep):
    return [
        {"item_id": "item-01", "nama": "Keyboard Mechanical", "pemilik": current_user.username}
    ]
