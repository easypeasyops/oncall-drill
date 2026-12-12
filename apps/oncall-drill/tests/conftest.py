import pytest


@pytest.fixture(autouse=True)
def _greeting(monkeypatch: pytest.MonkeyPatch) -> None:
    """The drill's bad release answers / with 500 without GREETING (platform PT-232)."""
    monkeypatch.setenv("GREETING", "world")
