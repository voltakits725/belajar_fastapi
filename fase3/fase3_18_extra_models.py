from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Fase 3 - 18: Extra Models")


# ---------------------------------------------------------
# 1. Multiple Models + Inheritance (UserBase -> In, Out, InDB)
# ---------------------------------------------------------
class UserBase(BaseModel):
    username: str
    email: str
    nama_lengkap: str | None = None


class UserIn(UserBase):
    password: str


class UserOut(UserBase):
    pass


class UserInDB(UserBase):
    hashed_password: str


def fake_password_hasher(raw_password: str) -> str:
    return "supersecret_" + raw_password


def fake_save_user(user_in: UserIn) -> UserInDB:
    hashed_password = fake_password_hasher(user_in.password)
    # **user_in.model_dump() membongkar dict jadi keyword arguments.
    # Field `password` otomatis dibuang karena tidak ada di UserInDB.
    user_in_db = UserInDB(**user_in.model_dump(), hashed_password=hashed_password)
    print("Tersimpan di DB (simulasi):", user_in_db)
    return user_in_db


@app.post("/users/", response_model=UserOut)
async def create_user(user_in: UserIn):
    user_saved = fake_save_user(user_in)
    # Yang di-return adalah UserInDB (ada hashed_password),
    # tapi karena response_model=UserOut, hashed_password otomatis disaring!
    return user_saved


# ---------------------------------------------------------
# 2. Union Response Model (bisa return salah satu dari 2 model)
# ---------------------------------------------------------
class BaseKendaraan(BaseModel):
    deskripsi: str
    tipe: str


class Mobil(BaseKendaraan):
    tipe: str = "mobil"


class Pesawat(BaseKendaraan):
    tipe: str = "pesawat"
    kapasitas_penumpang: int = 180


db_kendaraan = {
    "k1": {"deskripsi": "Avanza Veloz 2025", "tipe": "mobil"},
    "k2": {
        "deskripsi": "Boeing 737",
        "tipe": "pesawat",
        "kapasitas_penumpang": 189,
    },
}


# Taruh model yang lebih spesifik (field lebih banyak) di depan: Pesawat | Mobil
@app.get("/kendaraan/{item_id}", response_model=Pesawat | Mobil)
async def baca_kendaraan(item_id: str):
    return db_kendaraan[item_id]


# ---------------------------------------------------------
# 3. Response berupa dict dengan key dinamis
# ---------------------------------------------------------
@app.get("/kurs/")
async def baca_kurs() -> dict[str, float]:
    # Cocok kalau nama key-nya tidak fix/dinamis
    return {
        "USD": 16200.5,
        "EUR": 17500.0,
        "JPY": 105.75,
    }
