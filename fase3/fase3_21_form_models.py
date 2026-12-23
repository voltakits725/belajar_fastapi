from typing import Annotated
from fastapi import FastAPI, Form
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 3 - 21: Form Models")


# ---------------------------------------------------------
# 1. Form Model standar (field tambahan diabaikan)
# ---------------------------------------------------------
class FormPendaftaran(BaseModel):
    nama: str = Field(min_length=3, max_length=50)
    email: str
    umur: int = Field(ge=17, le=100)
    catatan: str | None = None


@app.post("/daftar/")
async def daftar_akun(data: Annotated[FormPendaftaran, Form()]):
    return {
        "pesan": "Pendaftaran diterima",
        "data": data,
    }


# ---------------------------------------------------------
# 2. Form Model ketat (tolak field form di luar skema)
# ---------------------------------------------------------
class StrictLoginForm(BaseModel):
    model_config = {"extra": "ignore"}
#   model_config = {"extra": "forbid"}  # Tolak field tambahan di luar skema
#   model_config = {"extra": "allow"}   # Terima field tambahan di luar skema
#   model_config = {"extra": "ignore"}  # Field asing diam-diam dibuang/diabaikan, request tetap jalan normal.

    username: str = Field(min_length=3)
    password: str = Field(min_length=6)


@app.post("/strict-login/")
async def strict_login(data: Annotated[StrictLoginForm, Form()]):
    return {
        "username": data.username,
        "status": "Login ketat berhasil",
    }
