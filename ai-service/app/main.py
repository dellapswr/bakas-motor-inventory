import logging
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .explainer import answer_chat, attach_explanations
from .gemini_client import GeminiError, GeminiService
from .model_service import ModelService
from .schemas import (
    ChatRequest, ChatResponse, ErrorResponse, RestockRequest, RestockResponse,
)

load_dotenv()
log = logging.getLogger("ai-service")
DEFAULT_MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "restock_model.joblib"


@asynccontextmanager
async def lifespan(app: FastAPI):
    service = ModelService()
    service.load(Path(os.getenv("MODEL_PATH", str(DEFAULT_MODEL_PATH))))
    app.state.service = service
    app.state.gemini = GeminiService.from_env()
    if not app.state.gemini.configured:
        log.warning("GEMINI_API_KEY atau GEMINI_MODEL belum diisi: penjelasan dinonaktifkan, chat mengembalikan 503")
    yield


app = FastAPI(
    title="Bakas Motor AI Service",
    version="0.5.0",
    description="Layanan AI untuk rekomendasi restock dan chatbot guardrail (tim A26-CS209).",
    lifespan=lifespan,
)


def get_service(request: Request) -> ModelService:
    return getattr(request.app.state, "service", None) or ModelService()


def get_gemini(request: Request) -> GeminiService:
    return getattr(request.app.state, "gemini", None) or GeminiService.from_env()


class InternalAuthError(Exception):
    """Header X-Internal-Key tidak ada atau salah."""


def require_internal_key(request: Request) -> None:
    """Hanya backend Express yang boleh memanggil endpoint AI.

    Aktif bila INTERNAL_API_KEY diisi di .env (WAJIB diisi saat layanan di-deploy online).
    Bila kosong, endpoint terbuka supaya mudah dicoba di lokal. /health tidak dijaga.
    """
    expected = os.getenv("INTERNAL_API_KEY", "").strip()
    if not expected:
        return
    got = request.headers.get("X-Internal-Key", "")
    if not secrets.compare_digest(got.encode(), expected.encode()):
        raise InternalAuthError()


@app.exception_handler(InternalAuthError)
async def internal_auth_handler(request: Request, exc: InternalAuthError):
    return JSONResponse(
        status_code=401,
        content={"error": {"code": "UNAUTHORIZED", "message": "Akses ditolak."}},
    )


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "INVALID_INPUT", "message": "Format data tidak valid."}},
    )


@app.exception_handler(GeminiError)
async def gemini_handler(request: Request, exc: GeminiError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message}},
    )


@app.get("/health")
def health(request: Request):
    service = get_service(request)
    return {"status": "ok", "model_loaded": service.loaded, "model_version": service.version,
            "gemini_configured": get_gemini(request).configured}


@app.post(
    "/api/v1/ai/restock-recommendation",
    response_model=RestockResponse,
    responses={401: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
    dependencies=[Depends(require_internal_key)],
)
def restock_recommendation(req: RestockRequest, request: Request):
    recs, fallback_used, version = get_service(request).recommend(req.items, req.as_of_date)
    # Penjelasan bersifat tambahan: bila Gemini gagal, rekomendasi tetap dikirim dengan explanation null.
    attach_explanations(get_gemini(request), req.items, recs, req.as_of_date)
    return RestockResponse(recommendations=recs, model_version=version, fallback_used=fallback_used)


@app.post(
    "/api/v1/ai/chat",
    response_model=ChatResponse,
    responses={401: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 429: {"model": ErrorResponse},
               503: {"model": ErrorResponse}, 504: {"model": ErrorResponse}},
    dependencies=[Depends(require_internal_key)],
)
def chat(req: ChatRequest, request: Request):
    reply, in_scope = answer_chat(get_gemini(request), req.message)
    return ChatResponse(reply=reply, in_scope=in_scope)
