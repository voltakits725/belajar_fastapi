from typing import Annotated
from fastapi import FastAPI, Header

app = FastAPI(title="Fase 2 - 14: Header Parameters")


# ---------------------------------------------------------
# 1. Baca header standar & custom (otomatis ubah _ jadi -)
# ---------------------------------------------------------
@app.get("/info-klien/")
async def info_klien(
    user_agent: Annotated[str | None, Header()] = None,
    x_app_version: Annotated[str | None, Header()] = None,
):
    # user_agent otomatis baca header "User-Agent"
    # x_app_version otomatis baca header "X-App-Version"
    return {
        "User-Agent": user_agent,
        "X-App-Version": x_app_version,
    }


# ---------------------------------------------------------
# 2. Matikan konversi underscore (convert_underscores=False)
# ---------------------------------------------------------
@app.get("/header-aneh/")
async def baca_header_aneh(
    strange_header: Annotated[str | None, Header(convert_underscores=False)] = None,
):
    # Hanya akan terbaca jika klien mengirim persis "strange_header" (pakai underscore)
    return {"strange_header": strange_header}


# ---------------------------------------------------------
# 3. Header duplikat (banyak nilai dengan nama header sama)
# ---------------------------------------------------------
@app.get("/multi-token/")
async def baca_multi_token(
    x_token: Annotated[list[str] | None, Header()] = None,
):
    return {"X-Token values": x_token}
