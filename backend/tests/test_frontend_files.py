from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_serves_the_favicon_and_not_the_app_shell(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<html>shell</html>", encoding="utf-8")
    (tmp_path / "favicon.svg").write_text("<svg/>", encoding="utf-8")
    client = TestClient(create_app(Settings(frontend_dist=tmp_path, demo_mode=True)))

    icon = client.get("/favicon.svg")

    assert icon.text == "<svg/>"
    assert icon.headers["content-type"].startswith("image/svg+xml")
    assert client.get("/settings").text == "<html>shell</html>"
