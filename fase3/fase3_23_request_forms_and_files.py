from typing import Annotated
from fastapi import FastAPI, File, Form, UploadFile

app = FastAPI(title="Fase 3 - 23: Request Forms and Files")


# ---------------------------------------------------------
# 1. Kasus nyata: Upload produk (Form data + 1 UploadFile)
# ---------------------------------------------------------
@app.post("/produk/")
async def tambah_produk(
    nama: Annotated[str, Form(min_length=3, max_length=50)],
    harga: Annotated[float, Form(gt=0)],
    foto: Annotated[UploadFile, File(description="Foto produk (PNG/JPG)")],
    deskripsi: Annotated[str | None, Form()] = None,
):
    isi_foto = await foto.read()
    return {
        "nama": nama,
        "harga": harga,
        "deskripsi": deskripsi,
        "info_foto": {
            "nama_file": foto.filename,
            "tipe_konten": foto.content_type,
            "ukuran_bytes": len(isi_foto),
        },
    }


# ---------------------------------------------------------
# 2. Gabungan lengkap: bytes (File) + UploadFile + Form
# ---------------------------------------------------------
@app.post("/verifikasi/")
async def kirim_verifikasi(
    file_kecil: Annotated[bytes, File(description="File kecil dibaca sebagai bytes")],
    dokumen: Annotated[UploadFile, File(description="Dokumen utama pakai UploadFile")],
    token: Annotated[str, Form(min_length=5)],
):
    return {
        "ukuran_file_kecil": len(file_kecil),
        "token": token,
        "dokumen_nama": dokumen.filename,
        "dokumen_tipe": dokumen.content_type,
    }
