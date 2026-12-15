from typing import Annotated, Literal
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Fase 2 - 07 Query Parameter Models")


# Kelompokkan semua aturan query parameter ke dalam satu class Pydantic
class FilterKatalog(BaseModel):
    # Melarang klien mengirim query parameter tambahan di luar daftar ini
    model_config = {"extra": "forbid"}

    limit: int = Field(default=10, gt=0, le=100)
    offset: int = Field(default=0, ge=0)
    urutkan: Literal["terbaru", "termurah", "termahal"] = "terbaru"
    keyword: str | None = Field(default=None, min_length=3)


# Pasang model tersebut menggunakan Annotated[..., Query()]
@app.get("/katalog")
def get_katalog(filter_query: Annotated[FilterKatalog, Query()]):
    return {"filter_aktif": filter_query}