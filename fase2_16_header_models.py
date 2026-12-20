from typing import Annotated
from fastapi import FastAPI, Header
from pydantic import BaseModel

app = FastAPI(title="Fase 2 - 16: Header Parameter Models")


# ---------------------------------------------------------
# 1. Header Model standar (header lain diabaikan)
# ---------------------------------------------------------
class CommonHeaders(BaseModel):
    host: str
    x_api_key: str | None = None
    accept_language: str | None = None
    x_tag: list[str] = []


@app.get("/items/")
async def read_items(headers: Annotated[CommonHeaders, Header()]):
    return headers


# ---------------------------------------------------------
# 2. Header Model ketat (extra="forbid")
# ---------------------------------------------------------
class StrictHeaders(BaseModel):
    model_config = {"extra": "forbid"}

    host: str
    user_agent: str
    accept: str
    x_api_key: str | None = None


@app.get("/strict-headers/")
async def read_strict_headers(headers: Annotated[StrictHeaders, Header()]):
    return headers


# ---------------------------------------------------------
# 3. Matikan konversi underscore di level model
# ---------------------------------------------------------
class RawHeaders(BaseModel):
    strange_header: str | None = None


@app.get("/raw-headers/")
async def read_raw_headers(
    headers: Annotated[RawHeaders, Header(convert_underscores=False)],
):
    return headers
