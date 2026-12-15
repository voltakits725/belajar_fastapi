from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 2 - 10 Body Nested Models")


# Model anak yang akan ditanam di dalam model induk
class JadwalKuliah(BaseModel):
    hari: str
    jam_mulai: str
    ruangan: str


# Model induk dengan tipe set dan list berisi model lain (nested)
class KelasPerkuliahan(BaseModel):
    kode_kelas: str = Field(min_length=3)
    nama_matkul: str
    topik: set[str] = set()  # Otomatis menghapus duplikat string
    jadwal: list[JadwalKuliah]  # Nested model bersarang


@app.post("/kelas")
def buat_kelas(kelas: KelasPerkuliahan):
    return {"pesan": "Kelas berhasil dibuat", "detail_kelas": kelas}