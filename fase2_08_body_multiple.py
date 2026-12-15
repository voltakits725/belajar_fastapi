from typing import Annotated
from fastapi import Body, FastAPI
from pydantic import BaseModel

app = FastAPI(title="Fase 2 - 08 Body Multiple Parameters")


class Mahasiswa(BaseModel):
    nim: int
    nama: str


class DosenWali(BaseModel):
    nidn: str
    nama_dosen: str


# Menggabungkan 2 model Pydantic + 1 nilai tunggal (str) ke dalam satu JSON Request Body
@app.post("/perwalian")
def ajukan_perwalian(
    mahasiswa: Mahasiswa,
    dosen: DosenWali,
    # Body() memaksa tipe data tunggal masuk ke JSON body, bukan query parameter
    catatan: Annotated[str, Body(min_length=5)],
):
    return {
        "mahasiswa": mahasiswa,
        "dosen": dosen,
        "catatan": catatan,
    }