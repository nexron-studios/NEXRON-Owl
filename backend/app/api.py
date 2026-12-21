from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Annotated, Literal

import anyio.to_thread
from fastapi import APIRouter, Query, Request
from fastapi.responses import Response, StreamingResponse

from . import __version__
from .claude_accounts import ClaudeAccount
from .config import Settings
from .logs import LogStore
from .media import MediaService
from .batteries import BatteryService
from .battery_models import BatteryResponse
from .models import (
    HealthResponse,
    LogSummary,
    MediaControlRequest,
    MediaResponse,
    ServiceStatusResponse,
    SystemStats,
    UsageResponse,
    WeatherReport,
)
from .poller import UsagePoller
from .service_status import ServiceStatusService
from .system_stats import SystemStatsService
from .weather import WeatherService

router = APIRouter(prefix="/api")

#: Abstand zwischen zwei Lebenszeichen im Datenstrom. Ohne sie merkt keine der
#: beiden Seiten, dass die andere weg ist – die Verbindung bliebe als Leiche
#: offen.
STREAM_HEARTBEAT_SECONDS = 20.0


def _settings(request: Request) -> Settings:
    return request.app.state.settings


def _poller(request: Request) -> UsagePoller:
    return request.app.state.poller


@router.get("/usage", response_model=UsageResponse, summary="Aktuelle Kontingente")
async def read_usage(
    request: Request,
    refresh: Annotated[bool, Query(description="Sofort neu abfragen")] = False,
) -> UsageResponse:
    poller = _poller(request)
    if refresh:
        # Der Nutzer hat ausdruecklich einen neuen Stand angefordert. Diese
        # Abfrage darf deshalb nicht an der Entprellung fuer normale Abrufe
        # haengen bleiben (anbieter-seitige Cooldowns gelten weiterhin).
        return await poller.refresh(force=True)
    return poller.snapshot


def _as_event(snapshot: UsageResponse) -> str:
    return f"data: {snapshot.model_dump_json()}\n\n"


@router.get("/events", summary="Kontingente als Datenstrom")
async def stream_usage(request: Request) -> StreamingResponse:
    """Schickt jeden neuen Stand, sobald er da ist.

    Vorher kannte die Oberfläche nur ihr eigenes Intervall: Nach einem
    erneuerten Token blieb die Kachel bis zu eine Minute auf dem alten Wert
    stehen, und nur der Aktualisieren-Knopf half. Kein ``response_model`` –
    der Rumpf ist ein Ereignisstrom, kein einzelnes Objekt.
    """
    poller = _poller(request)

    async def events() -> AsyncIterator[str]:
        with poller.subscribe() as stream:
            # Der erste Push ist der aktuelle Stand. Damit ist auch jede
            # Neuverbindung sofort wieder auf dem Laufenden.
            yield _as_event(poller.snapshot)

            while True:
                try:
                    snapshot = await asyncio.wait_for(
                        stream.get(), STREAM_HEARTBEAT_SECONDS
                    )
                except asyncio.TimeoutError:
                    yield ": ping\n\n"
                    continue

                if snapshot is None:
                    return
                yield _as_event(snapshot)

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


@router.get("/logs/summary", response_model=LogSummary, summary="Verbrauch aus JSONL-Logs")
async def read_log_summary(
    request: Request,
    days: Annotated[int, Query(ge=1, le=365)] = 7,
    group_by: Annotated[
        Literal["day", "project", "model", "provider"], Query()
    ] = "day",
    exclude: Annotated[
        list[str],
        Query(description="Ausgeblendet: `codex` oder einzelne Logins `claude:<id>`"),
    ] = [],
) -> LogSummary:
    store: LogStore = request.app.state.logs
    hidden = frozenset(exclude)
    return await anyio.to_thread.run_sync(
        lambda: store.summary(days=days, group_by=group_by, exclude=hidden)
    )


@router.get(
    "/weather",
    response_model=WeatherReport | None,
    summary="Wetter am Standort",
)
async def read_weather(request: Request) -> WeatherReport | None:
    """Liefert den zwischengespeicherten Wetterbericht, oder ``null``.

    ``null`` heißt: abgeschaltet oder gerade nicht erreichbar. Die Kopfzeile
    blendet die Anzeige dann aus – ein Wetterdienst, der klemmt, ist kein
    Fehler des Dashboards und bekommt deshalb auch keine Fehlermeldung.
    """
    service: WeatherService = request.app.state.weather
    return await service.report()


@router.get(
    "/service-status",
    response_model=ServiceStatusResponse,
    summary="Lage der Anbieter-Statusseiten",
)
async def read_service_status(request: Request) -> ServiceStatusResponse:
    """Liefert den zwischengespeicherten Stand je Anbieter.

    Fehlt ein Anbieter, ist die Abfrage abgeschaltet oder seine Statusseite
    hat noch nie geantwortet. Ein später gescheiterter Abruf liefert den alten
    Stand mit ``stale``.
    """
    service: ServiceStatusService = request.app.state.service_status
    return ServiceStatusResponse(providers=await service.statuses())


@router.get("/system", response_model=SystemStats, summary="CPU, GPU and memory load")
async def read_system(request: Request) -> SystemStats:
    service: SystemStatsService = request.app.state.system_stats
    return await service.stats()


@router.get("/batteries", response_model=BatteryResponse, summary="AirPods and iPhone battery")
async def read_batteries(request: Request) -> BatteryResponse:
    """``airpods.status`` says why no levels are there yet (no keys, Bluetooth off, waiting)."""
    service: BatteryService = request.app.state.batteries
    return await service.current()


@router.get("/media", response_model=MediaResponse, summary="What is playing")
async def read_media(request: Request) -> MediaResponse:
    """``session`` is ``null`` when nothing plays or the platform has no media controls."""
    service: MediaService = request.app.state.media
    return await service.current()


@router.get(
    "/media/cover",
    response_class=Response,
    responses={200: {"content": {"image/jpeg": {}, "image/png": {}}}, 404: {}},
    summary="Cover of what is playing",
)
async def read_media_cover(
    request: Request,
    v: Annotated[str | None, Query(description="Cache-busting `cover_version`")] = None,
) -> Response:
    service: MediaService = request.app.state.media
    cover = await service.cover()
    return Response(
        cover.data, media_type=cover.content_type, headers={"Cache-Control": "no-store"}
    )


@router.post("/media/control", response_model=MediaResponse, summary="Control playback")
async def control_media(request: Request, body: MediaControlRequest) -> MediaResponse:
    service: MediaService = request.app.state.media
    return await service.control(body.action)


@router.get("/health", response_model=HealthResponse, summary="Dienststatus")
async def read_health(request: Request) -> HealthResponse:
    settings = _settings(request)
    poller = _poller(request)
    accounts: list[ClaudeAccount] = request.app.state.claude_accounts

    return HealthResponse(
        status="ok",
        version=__version__,
        demo_mode=settings.demo_mode,
        loopback_only=settings.binds_loopback_only,
        last_poll_at=poller.last_poll_at,
        last_poll_error=poller.last_error,
        sources={
            "claude_credentials": any(
                path.exists() for account in accounts for path in account.credential_paths
            ),
            "claude_logs": any(
                path.is_dir() for account in accounts for path in account.projects_dirs
            ),
            "codex_credentials": settings.codex_auth_path.exists(),
            "codex_logs": settings.codex_sessions_dir.is_dir(),
        },
    )
