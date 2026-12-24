from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .api import router
from .batteries import BatteryService
from .claude_accounts import discover_claude_accounts
from .config import Settings, get_settings
from .logs import LogStore
from .media import MediaService
from .poller import UsagePoller
from .service_status import ServiceStatusService
from .system_stats import SystemStatsService
from .weather import WeatherService

logger = logging.getLogger(__name__)


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings: Settings = app.state.settings

    if not settings.binds_loopback_only:
        logger.warning(
            "Der Dienst lauscht auf %s statt auf 127.0.0.1. Die gelesenen Tokens "
            "sind vollwertige Account-Credentials – nicht ins Netz stellen.",
            settings.host,
        )

    # Einmal beim Start: Ein neu angelegter Login erscheint nach einem Neustart.
    accounts = [] if settings.demo_mode else discover_claude_accounts(settings)
    app.state.claude_accounts = accounts
    logger.info(
        "Claude-Logins: %s",
        ", ".join(account.info.name for account in accounts) or "keine",
    )

    app.state.logs = LogStore(settings, accounts)
    app.state.weather = WeatherService(settings)
    app.state.service_status = ServiceStatusService(settings)
    app.state.system_stats = SystemStatsService()
    app.state.media = MediaService()
    batteries = BatteryService(settings)
    app.state.batteries = batteries
    batteries.start()

    poller = UsagePoller(settings, accounts)
    app.state.poller = poller
    await poller.start()

    logger.info(
        "Bereit auf http://%s:%d (Demo-Modus: %s)",
        settings.host,
        settings.port,
        "an" if settings.demo_mode else "aus",
    )

    try:
        yield
    finally:
        try:
            batteries.stop()
        finally:
            await poller.stop()


def create_app(settings: Settings | None = None) -> FastAPI:
    _configure_logging()
    resolved = settings or get_settings()

    app = FastAPI(
        title="NEXRON-Owl",
        description=(
            "Lokaler Dienst, der die Kontingente von Claude Code und Codex "
            "aus den Dateien der jeweiligen CLI liest und normalisiert ausliefert."
        ),
        version=__version__,
        lifespan=lifespan,
    )
    app.state.settings = resolved

    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved.cors_origins,
        allow_credentials=False,
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def disable_api_cache(request: Request, call_next):
        """API-Antworten enthalten Live-Daten und duerfen nie im WebView-Cache landen."""
        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    app.include_router(router)

    dist = resolved.frontend_dist
    if (dist / "index.html").is_file():
        if (dist / "assets").is_dir():
            app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

        # Before the catch-all, which would answer with index.html.
        @app.get("/favicon.svg", include_in_schema=False)
        async def serve_favicon() -> FileResponse:
            return FileResponse(dist / "favicon.svg", media_type="image/svg+xml")

        @app.get("/{_path:path}", include_in_schema=False)
        async def serve_spa(_path: str) -> FileResponse:
            # Der Einstiegspunkt verweist auf gehashte Bundles und darf deshalb
            # nie aus dem Cache kommen: Ohne diesen Kopf hielt die WebView der
            # Desktop-Huelle ihn fuer frisch und zeigte nach einem neuen Build
            # weiter die alte Oberflaeche - im Browser faellt das nicht auf,
            # weil ein Reload dort revalidiert.
            return FileResponse(
                dist / "index.html",
                headers={"Cache-Control": "no-store"},
            )

    return app


app = create_app()


def main() -> None:
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        log_level="info",
    )


if __name__ == "__main__":
    main()
