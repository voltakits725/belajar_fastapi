from typing import Annotated
from uuid import uuid4

from fastapi import Cookie, Depends, FastAPI

app = FastAPI(title="Fase 4 - 28.3: Sub-dependencies")


# ---------------------------------------------------------
# 1. Sub-dependency berantai (Query -> fallback ke Cookie)
# ---------------------------------------------------------
# Dependency tingkat 1: hanya mengambil query parameter `q`
def query_extractor(q: str | None = None):
    return q


# Dependency tingkat 2: bergantung pada `query_extractor` + baca Cookie
def query_or_cookie_extractor(
    q: Annotated[str | None, Depends(query_extractor)],
    last_query: Annotated[str | None, Cookie()] = None,
):
    # Jika user tidak kirim query `q`, pakai riwayat dari cookie `last_query`
    if not q:
        return last_query
    return q


@app.get("/pencarian/")
async def baca_pencarian(
    kata_kunci: Annotated[str | None, Depends(query_or_cookie_extractor)],
):
    return {"kata_kunci_aktif": kata_kunci}


# ---------------------------------------------------------
# 2. Pembuktian Caching di Sub-dependencies (use_cache)
# ---------------------------------------------------------
def buat_tracking_id() -> str:
    # Setiap kali fungsi ini dieksekusi, hasilnya selalu ID acak baru
    return str(uuid4())[:8]


# Dua sub-dependency yang sama-sama memanggil `buat_tracking_id`
def sub_dep_a(track_id: Annotated[str, Depends(buat_tracking_id)]):
    return track_id


def sub_dep_b(track_id: Annotated[str, Depends(buat_tracking_id)]):
    return track_id


# Sub-dependency dengan cache DIMATIKAN (selalu eksekusi ulang)
def sub_dep_tanpa_cache(
    track_id: Annotated[str, Depends(buat_tracking_id, use_cache=False)],
):
    return track_id


@app.get("/cek-cache/")
async def cek_cache(
    id_dari_a: Annotated[str, Depends(sub_dep_a)],
    id_dari_b: Annotated[str, Depends(sub_dep_b)],
    id_baru: Annotated[str, Depends(sub_dep_tanpa_cache)],
):
    return {
        "id_dari_a": id_dari_a,
        "id_dari_b": id_dari_b,
        "a_sama_dengan_b": id_dari_a == id_dari_b,  # True (pakai cache)
        "id_tanpa_cache": id_baru,
        "berbeda_dari_cache": id_baru != id_dari_a,  # True (dijalankan ulang)
    }
