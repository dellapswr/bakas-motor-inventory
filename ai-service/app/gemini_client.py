"""Pembungkus tipis untuk Gemini API.

Semua pemanggilan SDK ada di file ini supaya mudah diganti atau ditiru (mock) saat tes.
Kegagalan diterjemahkan menjadi tiga jenis error yang sudah ada di kontrak API:
429 AI_QUOTA_EXCEEDED, 504 AI_TIMEOUT, 503 AI_UNAVAILABLE.
"""
import logging
import os

log = logging.getLogger("ai-service")

# Nilai bawaan dari .env.example dianggap belum diisi.
_PLACEHOLDERS = {"", "isi_api_key_di_sini", "isi_nama_model_sesuai_dokumentasi_google_ai_studio"}


class GeminiError(Exception):
    status_code = 503
    code = "AI_UNAVAILABLE"
    message = "Layanan AI sedang tidak tersedia. Coba lagi beberapa saat."


class GeminiQuotaError(GeminiError):
    status_code = 429
    code = "AI_QUOTA_EXCEEDED"
    message = "Kuota layanan AI sedang habis. Coba lagi nanti."


class GeminiTimeoutError(GeminiError):
    status_code = 504
    code = "AI_TIMEOUT"
    message = "Layanan AI terlalu lama merespons. Coba lagi."


class GeminiService:
    def __init__(self, api_key: str = "", model: str = "", timeout: float = 10.0):
        self.api_key = (api_key or "").strip()
        self.model = (model or "").strip()
        self.timeout = timeout
        self._client = None

    @classmethod
    def from_env(cls) -> "GeminiService":
        try:
            timeout = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "10"))
        except ValueError:
            timeout = 10.0
        return cls(os.getenv("GEMINI_API_KEY", ""), os.getenv("GEMINI_MODEL", ""), timeout)

    @property
    def configured(self) -> bool:
        return self.api_key not in _PLACEHOLDERS and self.model not in _PLACEHOLDERS

    def _get_client(self):
        if self._client is None:
            from google import genai
            from google.genai import types
            self._client = genai.Client(
                api_key=self.api_key,
                http_options=types.HttpOptions(timeout=int(self.timeout * 1000)),  # milidetik
            )
        return self._client

    def generate(self, system: str, prompt: str, json_output: bool = False, max_tokens: int = 1024) -> str:
        if not self.configured:
            log.warning("Gemini dipanggil tetapi GEMINI_API_KEY atau GEMINI_MODEL belum diisi")
            raise GeminiError("Gemini belum dikonfigurasi")
        try:
            from google.genai import types
            cfg = {"system_instruction": system, "temperature": 0.2, "max_output_tokens": max_tokens}
            if json_output:
                cfg["response_mime_type"] = "application/json"
            resp = self._get_client().models.generate_content(
                model=self.model, contents=prompt, config=types.GenerateContentConfig(**cfg),
            )
            text = (resp.text or "").strip()
        except GeminiError:
            raise
        except Exception as e:
            raise self._translate(e) from e
        if not text:
            log.warning("Gemini mengembalikan respons kosong")
            raise GeminiError("Respons kosong")
        return text

    @staticmethod
    def _translate(e: Exception) -> GeminiError:
        """Ubah error SDK atau jaringan menjadi error kontrak. Jangan mencatat API key."""
        code = getattr(e, "code", None)
        status = str(getattr(e, "status", "") or "")
        name = type(e).__name__.lower()
        if code == 429 or status == "RESOURCE_EXHAUSTED":
            log.warning("Kuota Gemini habis")
            return GeminiQuotaError(str(e))
        if code in (408, 504) or "timeout" in name or "timedout" in name:
            log.warning("Gemini timeout")
            return GeminiTimeoutError(str(e))
        log.error("Gemini gagal (%s, code=%s): %s", type(e).__name__, code, e)
        return GeminiError(str(e))
