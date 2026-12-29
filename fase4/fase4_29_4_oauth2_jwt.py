from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from pydantic import BaseModel

# ---------------------------------------------------------
# 1. Konfigurasi JWT & Password Hasher
#    Generate key asli di terminal:
#    python -c "import secrets; print(secrets.token_hex(32))"
# ---------------------------------------------------------
SECRET_KEY = "32be7524ee5aab111fc59521436e48a84991efa9c09fdd9553e2c0786cb58c52"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Rekomendasi resmi pwdlib (otomatis memakai algoritma Argon2)
password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI(title="Fase 4 - 29.4: Security - OAuth2 + JWT")


# ---------------------------------------------------------
# 2. Pydantic Models
# ---------------------------------------------------------
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class User(BaseModel):
    username: str
    email: str | None = None
    nama_lengkap: str | None = None
    disabled: bool | None = None


class UserInDB(User):
    hashed_password: str


# ---------------------------------------------------------
# 3. Utility Password Hashing & Simulasi Database
#    (Password asli: rafly -> "rahasia123", budi -> "budi123")
# ---------------------------------------------------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return password_hash.hash(password)


# Di aplikasi nyata, hasil hash ini disimpan di DB saat user register
fake_users_db = {
    "rafly": {
        "username": "rafly",
        "nama_lengkap": "Rafly",
        "email": "rafly@example.com",
        "hashed_password": get_password_hash("rahasia123"),
        "disabled": False,
    },
    "budi": {
        "username": "budi",
        "nama_lengkap": "Budi Santoso",
        "email": "budi@example.com",
        "hashed_password": get_password_hash("budi123"),
        "disabled": True,
    },
}


# ---------------------------------------------------------
# 4. Helper Autentikasi & Pembuatan JWT
# ---------------------------------------------------------
def get_user(db: dict, username: str) -> UserInDB | None:
    if username in db:
        return UserInDB(**db[username])
    return None


def authenticate_user(db: dict, username: str, password: str) -> UserInDB | None:
    user = get_user(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_access_token(
    data: dict, expires_delta: timedelta | None = None
) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=15)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# ---------------------------------------------------------
# 5. Rantai Sub-dependencies: Decode JWT -> User -> Active User
# ---------------------------------------------------------
async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> UserInDB:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Tidak dapat memvalidasi kredensial",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        # Ditangkap jika token palsu, diubah isinya, atau sudah expired!
        raise credentials_exception

    user = get_user(fake_users_db, username=token_data.username)
    if user is None:
        raise credentials_exception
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
# 6. Endpoint Login (mengembalikan JWT) & Endpoint Terproteksi
# ---------------------------------------------------------
@app.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires,
    )
    return Token(access_token=access_token, token_type="bearer")


@app.get("/users/me/", response_model=User)
async def baca_user_saat_ini(current_user: ActiveUserDep):
    return current_user


@app.get("/users/me/items/")
async def baca_item_milik_user(current_user: ActiveUserDep):
    return [
        {
            "item_id": "item-01",
            "nama": "Keyboard Mechanical",
            "pemilik": current_user.username,
        }
    ]
