import pytest


@pytest.fixture(autouse=True)
def tanpa_gemini_asli(monkeypatch):
    """Biar testing nggak hit API Gemini asli atau kepengaruh isi .env lokal."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("GEMINI_MODEL", "")
    monkeypatch.setenv("INTERNAL_API_KEY", "")