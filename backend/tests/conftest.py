import pytest


@pytest.fixture(autouse=True)
def _isolated_last_good(tmp_path, monkeypatch) -> None:
    # Pollers built from Settings() must never touch the real cache in backend/data.
    monkeypatch.setenv("NEXRON_TOKENSCOPE_LAST_GOOD_PATH", str(tmp_path / "last_good.json"))
