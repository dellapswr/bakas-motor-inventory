from datetime import date
from typing import Annotated, List, Optional
from pydantic import BaseModel, Field, field_validator

MIN_HISTORY_DAYS = 28
NonNegInt = Annotated[int, Field(ge=0)]


class RestockItem(BaseModel):
    item_id: int
    name: str
    category: str
    current_stock: int = Field(ge=0)
    min_stock: int = Field(ge=0)
    # Opsional. Di Bakas Motor, barang biasanya sampai hari itu juga atau H+1, jadi default-nya 1 hari
    lead_time_days: int = Field(default=1, ge=0)
    # Data barang keluar harian, urut dari yang paling lama ke terbaru.
    # Elemen paling akhir = jumlah keluar tepat di tanggal as_of_date.
    daily_outflow_history: List[NonNegInt] = Field(min_length=MIN_HISTORY_DAYS, max_length=365)


class RestockRequest(BaseModel):
    as_of_date: date  # tanggal terakhir di deret riwayat
    items: List[RestockItem] = Field(min_length=1, max_length=200)


class RestockRecommendation(BaseModel):
    item_id: int
    name: str
    predicted_demand_7d: float
    recommended_qty: int
    priority: str  # tinggi | sedang | rendah
    explanation: Optional[str] = None


class RestockResponse(BaseModel):
    recommendations: List[RestockRecommendation]
    model_version: str
    fallback_used: bool = False


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)

    @field_validator("message")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Pesan tidak boleh kosong")
        return v


class ChatResponse(BaseModel):
    reply: str
    in_scope: bool


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody