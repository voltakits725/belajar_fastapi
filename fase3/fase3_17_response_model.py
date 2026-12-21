from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Fase 3 - 17: Response Model - Return Type")


# ---------------------------------------------------------
# 1. Return Type dasar (-> Produk dan -> list[Produk])
# ---------------------------------------------------------
class Produk(BaseModel):
    nama: str
    harga: float
    deskripsi: str | None = None
    pajak: float = 10.5
    tags: list[str] = []


@app.post("/produk/")
async def buat_produk(produk: Produk) -> Produk:
    return produk


@app.get("/produk/")
async def ambil_semua_produk() -> list[Produk]:
    return [
        Produk(nama="Mouse Wireless", harga=250000.0),
        Produk(nama="Keyboard Mechanical", harga=650000.0, deskripsi="Layout 75%"),
    ]


# ---------------------------------------------------------
# 2. Filter data sensitif (buang password di response)
# ---------------------------------------------------------
class BaseUser(BaseModel):
    username: str
    email: str
    nama_lengkap: str | None = None


class UserIn(BaseUser):
    # Mewarisi semua field BaseUser + tambah password
    password: str


@app.post("/register/")
async def register_user(user: UserIn) -> BaseUser:
    # Meskipun kita me-return objek `user` (yang ada password-nya),
    # karena return type-nya `-> BaseUser`, FastAPI otomatis membuang `password`!
    return user

# cara 2: menggunakan response_model
@app.post("/register2/", response_model=BaseUser)
async def register_user2(user: UserIn):
    # Meskipun kita me-return objek `user` (yang ada password-nya),
    # karena response_model-nya `BaseUser`, FastAPI otomatis membuang `password`!
    return user


# ---------------------------------------------------------
# 3. response_model + response_model_exclude_unset=True
# ---------------------------------------------------------
db_produk = {
    "kopi": {"nama": "Kopi Arabika", "deskripsi": "Kopi khas Indonesia", "harga": 75000.0},
    "teh": {
        "nama": "Teh Matcha",
        "harga": 50000.0,
        "deskripsi": "Bubuk matcha murni",
        "pajak": 11.0,
        "tags": ["minuman", "jepang"],
    },
}


@app.get(
    "/produk-ringkas/{produk_id}",
    response_model=Produk,
    response_model_exclude_unset=True,
)
async def baca_produk_ringkas(produk_id: str):
    # Field default yang tidak ada di data (seperti deskripsi, pajak, tags pada "kopi")
    # tidak akan ikut dikirim di JSON response
    return db_produk[produk_id]
