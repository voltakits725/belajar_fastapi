from typing import Annotated
from fastapi import FastAPI, Form

app = FastAPI(title="Fase 3 - 20: Form Data")

@app.post("/login/")
async def login(
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
):
    return {
        "username": username,
        "status": "Login berhasil(simulasi)",
    }
    
@app.post("/kontak/")
async def kirim_pesan(
    nama: Annotated[str, Form(min_length=3, max_length=50)],
    pesan: Annotated[str, Form(min_length=10)],
    rating: Annotated[int, Form(ge=1, le=5)] = 5,
    email: Annotated[str | None, Form()] = None,
    
):
   return {
        "nama": nama,
        "email": email,
        "rating": rating,
        "pesan": pesan,
    }