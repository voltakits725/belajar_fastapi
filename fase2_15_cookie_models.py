from typing import Annotated
from fastapi import Cookie, FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 2 - 15: Cookie Parameter Models")


# ---------------------------------------------------------
# 1. Cookie Model standar (cookie lain diabaikan)
# ---------------------------------------------------------
class PreferensiCookie(BaseModel):
    session_id: str
    tema: str = Field(default="light", min_length=3)
    bahasa: str = "id"


@app.get("/preferensi/")
async def baca_preferensi(cookies: Annotated[PreferensiCookie, Cookie()]):
    return {
        "session_id": cookies.session_id,
        "tema": cookies.tema,
        "bahasa": cookies.bahasa,
    }


# ---------------------------------------------------------
# 2. Cookie Model ketat (tolak jika ada cookie tambahan/asing)
# ---------------------------------------------------------
class StrictCookie(BaseModel):
    model_config = {"extra": "forbid"}

    session_id: str
    tracking_id: str | None = None


@app.get("/strict-cookie/")
async def baca_strict_cookie(cookies: Annotated[StrictCookie, Cookie()]):
    return cookies
