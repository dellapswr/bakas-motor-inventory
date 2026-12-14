import pytest


@pytest.fixture(autouse=True)
def tanpa_gemini_asli(monkeypatch):
    """Tes tidak boleh memanggil Gemini asli atau terpengaruh isi .env pengembang."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("GEMINI_MODEL", "")
    monkeypatch.setenv("INTERNAL_API_KEY", "")
