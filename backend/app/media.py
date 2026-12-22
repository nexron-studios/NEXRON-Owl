"""Now playing and playback control through Windows' media transport controls.

Every media app that shows up in the Windows volume flyout (the Spotify
desktop app included) publishes a session there. Reading it needs no Spotify
account or API key. Off Windows, or when the WinRT wheels are missing, the
service reports that nothing is playing.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from .models import MediaAction, MediaResponse, MediaSession, PlaybackStatus, RepeatMode
from .normalize import now

try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSession as WinSession,
        GlobalSystemMediaTransportControlsSessionManager as WinSessionManager,
    )
    from winrt.windows.storage.streams import Buffer, InputStreamOptions
except ImportError:  # not Windows, or the winrt wheels are not installed
    WinSessionManager = None

try:
    from winrt.windows.media import MediaPlaybackAutoRepeatMode
except ImportError:  # an older venv without the wheel: the player works, repeat stays hidden
    MediaPlaybackAutoRepeatMode = None

logger = logging.getLogger(__name__)

#: A polling frontend asks about once a second; WinRT does not need to be
#: asked more often than that.
SNAPSHOT_TTL_SECONDS = 1.0

#: Spotify applies a command asynchronously; reading right away returns the
#: state from before the click.
CONTROL_SETTLE_SECONDS = 0.25

COVER_VERSION_LENGTH = 12

# GlobalSystemMediaTransportControlsSessionPlaybackStatus values.
_PLAYBACK_CHANGING = 2
_PLAYBACK_PLAYING = 4
_PLAYBACK_PAUSED = 5

# MediaPlaybackAutoRepeatMode values, in Spotify's naming.
_REPEAT_BY_CODE: dict[int, RepeatMode] = {0: "off", 1: "one", 2: "all"}
_CODE_BY_REPEAT = {mode: code for code, mode in _REPEAT_BY_CODE.items()}
#: The order Spotify's own repeat button cycles through.
_NEXT_REPEAT: dict[RepeatMode, RepeatMode] = {"off": "all", "all": "one", "one": "off"}

#: WinRT's zero DateTime (1601-01-01) means "never updated".
_EARLIEST_REAL_UPDATE = datetime(2000, 1, 1, tzinfo=timezone.utc)

#: Known apps whose ids do not reduce to a readable name.
_KNOWN_APPS = {"spotify": "Spotify"}


def app_name_from_id(app_id: str) -> str:
    """``Spotify.exe`` or ``SpotifyAB.SpotifyMusic_zpdnekdrzrea0!Spotify`` -> ``Spotify``."""
    lowered = app_id.lower()
    for marker, name in _KNOWN_APPS.items():
        if marker in lowered:
            return name

    # Packaged apps: `<Publisher>.<Name>_<hash>!<AppId>`; desktop apps: an exe
    # name or path.
    base = app_id.split("!", 1)[0].split("_", 1)[0].rsplit("\\", 1)[-1]
    if base.lower().endswith(".exe"):
        base = base[: -len(".exe")]
    base = base.rsplit(".", 1)[-1]
    return base[:1].upper() + base[1:] if base else app_id


def status_from_playback(code: int) -> PlaybackStatus:
    if code == _PLAYBACK_PAUSED:
        return "paused"
    # "Changing" is the moment between two tracks while playback goes on.
    if code in (_PLAYBACK_PLAYING, _PLAYBACK_CHANGING):
        return "playing"
    return "stopped"


def repeat_from_code(code: int | None) -> RepeatMode | None:
    """``None`` when the app does not report a repeat mode."""
    return None if code is None else _REPEAT_BY_CODE.get(code)


def next_repeat_code(code: int | None) -> int:
    """Off -> all -> one -> off, like Spotify's button; an unknown mode starts at all."""
    current = repeat_from_code(code) or "off"
    return _CODE_BY_REPEAT[_NEXT_REPEAT[current]]


def timeline_seconds(
    start: timedelta, end: timedelta, position: timedelta
) -> tuple[float | None, float | None]:
    """``(position, duration)`` in seconds; both ``None`` without a timeline."""
    duration = (end - start).total_seconds()
    if duration <= 0:
        return None, None
    offset = (position - start).total_seconds()
    return min(max(offset, 0.0), duration), duration


def position_updated_at(updated: datetime) -> datetime | None:
    return updated if updated > _EARLIEST_REAL_UPDATE else None


def image_content_type(data: bytes, declared: str) -> str:
    """The stream's declared type is sometimes empty, the magic bytes never are."""
    if data.startswith(b"\x89PNG"):
        return "image/png"
    if data.startswith(b"\xff\xd8"):
        return "image/jpeg"
    return declared or "application/octet-stream"


def pick_session_index(
    app_ids: list[str], playing: list[bool], current_id: str | None, shown_id: str | None = None
) -> int | None:
    """Playing Spotify, any playing app, the app shown last, idle Spotify, Windows' current, any.

    The app shown last comes before idle Spotify, so pausing a video keeps the
    card (and the next Play) on that video.
    """
    is_spotify = ["spotify" in app_id.lower() for app_id in app_ids]
    for wanted in (
        lambda i: playing[i] and is_spotify[i],
        lambda i: playing[i],
        lambda i: app_ids[i] == shown_id,
        lambda i: is_spotify[i],
        lambda i: app_ids[i] == current_id,
    ):
        index = next((i for i in range(len(app_ids)) if wanted(i)), None)
        if index is not None:
            return index
    return 0 if app_ids else None


def _is_playing(session: WinSession) -> bool:
    try:
        return status_from_playback(int(session.get_playback_info().playback_status)) == "playing"
    except OSError:
        # A session can close between listing and asking it; it plays nothing then.
        return False


@dataclass(frozen=True)
class Cover:
    data: bytes
    content_type: str


@dataclass(frozen=True)
class _Snapshot:
    response: MediaResponse
    cover: Cover | None
    taken_at: datetime


class MediaService:
    """Reads the preferred media session and forwards control commands."""

    def __init__(self) -> None:
        self._manager: WinSessionManager | None = None
        self._lock = asyncio.Lock()
        self._snapshot: _Snapshot | None = None
        self._shown_app_id: str | None = None

    async def current(self) -> MediaResponse:
        return (await self._fresh_snapshot()).response

    async def cover(self) -> Cover:
        cover = (await self._fresh_snapshot()).cover
        if cover is None:
            raise HTTPException(status_code=404, detail="No cover for the current media")
        return cover

    async def control(self, action: MediaAction) -> MediaResponse:
        session = await self._session()
        if session is None:
            raise HTTPException(status_code=409, detail="No media session to control")

        try:
            await self._send(session, action)
        except OSError as exc:
            logger.warning("media.control_failed: %s (%s)", action, exc)
            raise HTTPException(status_code=502, detail="The player did not take the command") from exc

        await asyncio.sleep(CONTROL_SETTLE_SECONDS)
        # Under the lock, so a poll that started before the command cannot
        # store its older state after this one.
        async with self._lock:
            self._snapshot = await self._take_snapshot()
            return self._snapshot.response

    async def _fresh_snapshot(self) -> _Snapshot:
        async with self._lock:
            snapshot = self._snapshot
            if snapshot is None or _age(snapshot.taken_at) >= SNAPSHOT_TTL_SECONDS:
                snapshot = await self._take_snapshot()
                self._snapshot = snapshot
            return snapshot

    async def _take_snapshot(self) -> _Snapshot:
        empty = _Snapshot(MediaResponse(session=None), None, now())
        try:
            session = await self._session()
            if session is None:
                return empty
            return await self._read(session)
        except OSError as exc:
            # A session can close between listing and reading it.
            logger.warning("media.read_failed: %s", exc)
            return empty

    async def _session(self) -> WinSession | None:
        if WinSessionManager is None:
            return None
        if self._manager is None:
            self._manager = await WinSessionManager.request_async()

        sessions = list(self._manager.get_sessions())
        current = self._manager.get_current_session()
        index = pick_session_index(
            [session.source_app_user_model_id for session in sessions],
            [_is_playing(session) for session in sessions],
            current.source_app_user_model_id if current else None,
            self._shown_app_id,
        )
        return None if index is None else sessions[index]

    async def _read(self, session: WinSession) -> _Snapshot:
        properties = await session.try_get_media_properties_async()
        playback = session.get_playback_info()
        timeline = session.get_timeline_properties()
        position, duration = timeline_seconds(
            timeline.start_time, timeline.end_time, timeline.position
        )
        # The cover is read on every refresh: Spotify swaps the thumbnail a
        # moment after the title, so hashing the bytes is the only version
        # that changes when the picture does.
        cover = await _read_cover(properties.thumbnail) if properties.thumbnail else None
        app_id = session.source_app_user_model_id
        self._shown_app_id = app_id

        media = MediaSession(
            app_id=app_id,
            app_name=app_name_from_id(app_id),
            title=properties.title or "",
            artist=properties.artist or "",
            album=properties.album_title or None,
            status=status_from_playback(int(playback.playback_status)),
            position_seconds=position,
            duration_seconds=duration,
            position_updated_at=position_updated_at(timeline.last_updated_time)
            if duration is not None
            else None,
            shuffle=playback.is_shuffle_active,
            repeat=_repeat_of(playback),
            cover_version=hashlib.sha1(cover.data).hexdigest()[:COVER_VERSION_LENGTH]
            if cover
            else None,
        )
        return _Snapshot(MediaResponse(session=media), cover, now())

    @staticmethod
    async def _send(session: WinSession, action: MediaAction) -> None:
        match action:
            case "play_pause":
                await session.try_toggle_play_pause_async()
            case "next":
                await session.try_skip_next_async()
            case "previous":
                await session.try_skip_previous_async()
            case "toggle_shuffle":
                is_active = bool(session.get_playback_info().is_shuffle_active)
                await session.try_change_shuffle_active_async(not is_active)
            case "cycle_repeat":
                playback = session.get_playback_info()
                if MediaPlaybackAutoRepeatMode is None or not playback.controls.is_repeat_enabled:
                    raise HTTPException(status_code=409, detail="This player offers no repeat")
                code = next_repeat_code(_repeat_code(playback))
                await session.try_change_auto_repeat_mode_async(MediaPlaybackAutoRepeatMode(code))


def _repeat_code(playback: object) -> int | None:
    mode = playback.auto_repeat_mode
    return None if mode is None else int(mode)


def _repeat_of(playback: object) -> RepeatMode | None:
    # Without the wheel, reading the property itself raises.
    if MediaPlaybackAutoRepeatMode is None or not playback.controls.is_repeat_enabled:
        return None
    # Some apps allow repeat but leave the mode unset; that is off.
    return repeat_from_code(_repeat_code(playback)) or "off"


def _age(moment: datetime) -> float:
    return (now() - moment).total_seconds()


async def _read_cover(thumbnail: object) -> Cover | None:
    stream = await thumbnail.open_read_async()
    size = stream.size
    if size == 0:
        return None
    buffer = await stream.read_async(Buffer(size), size, InputStreamOptions.READ_AHEAD)
    data = bytes(buffer)
    return Cover(data=data, content_type=image_content_type(data, stream.content_type))
