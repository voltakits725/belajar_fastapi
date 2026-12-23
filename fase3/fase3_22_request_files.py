from typing import Annotated
from fastapi import FastAPI, File, UploadFile

app = FastAPI(title="Fase 3 - 22: Request Files")


# ---------------------------------------------------------
# 1. Upload file sebagai bytes (cocok untuk file kecil)
# ---------------------------------------------------------
@app.post("/files/")
async def upload_file_bytes(file: Annotated[bytes, File()]):
    return {"ukuran_bytes": len(file)}


# ---------------------------------------------------------
# 2. Upload file pakai UploadFile (rekomendasi utama)
# ---------------------------------------------------------
@app.post("/uploadfile/")
async def upload_file_utama(file: UploadFile):
    isi = await file.read()
    return {
        "nama_file": file.filename,
        "tipe_konten": file.content_type,
        "ukuran_bytes": len(isi),
    }


# ---------------------------------------------------------
# 3. Optional UploadFile + metadata description di Swagger
# ---------------------------------------------------------
@app.post("/upload-opsional/")
async def upload_opsional(
    file: Annotated[
        UploadFile | None,
        File(description="File opsional, boleh dikosongkan"),
    ] = None,
):
    if not file:
        return {"pesan": "Tidak ada file yang di-upload"}
    return {
        "nama_file": file.filename,
        "tipe_konten": file.content_type,
    }


# ---------------------------------------------------------
# 4. Upload banyak file sekaligus (list[UploadFile])
# ---------------------------------------------------------
@app.post("/upload-banyak/")
async def upload_banyak_file(files: list[UploadFile]):
    hasil = []
    for f in files:
        isi = await f.read()
        hasil.append(
            {
                "nama_file": f.filename,
                "tipe_konten": f.content_type,
                "ukuran_bytes": len(isi),
            }
        )
    return {
        "total_file": len(hasil),
        "daftar_file": hasil,
    }
