from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from fastapi import HTTPException

from app.media import (
    MediaService,
    app_name_from_id,
    image_content_type,
    next_repeat_code,
    pick_session_index,
    position_updated_at,
    repeat_from_code,
    status_from_playback,
    timeline_seconds,
)


class AppNameTests(unittest.TestCase):
    def test_spotify_desktop_and_store_ids_are_spotify(self) -> None:
        self.assertEqual(app_name_from_id("Spotify.exe"), "Spotify")
        self.assertEqual(
            app_name_from_id("SpotifyAB.SpotifyMusic_zpdnekdrzrea0!Spotify"), "Spotify"
        )

    def test_other_ids_reduce_to_a_readable_name(self) -> None:
        self.assertEqual(app_name_from_id("chrome.exe"), "Chrome")
        self.assertEqual(
            app_name_from_id("Microsoft.ZuneMusic_8wekyb3d8bbwe!Microsoft.ZuneMusic"),
            "ZuneMusic",
        )
        self.assertEqual(app_name_from_id(r"C:\Apps\foobar2000.exe"), "Foobar2000")


class RepeatTests(unittest.TestCase):
    def test_maps_windows_repeat_codes_to_spotify_names(self) -> None:
        self.assertEqual(repeat_from_code(0), "off")
        self.assertEqual(repeat_from_code(1), "one")
        self.assertEqual(repeat_from_code(2), "all")
        self.assertIsNone(repeat_from_code(None))

    def test_cycles_off_all_one_like_spotify(self) -> None:
        self.assertEqual(next_repeat_code(0), 2)
        self.assertEqual(next_repeat_code(2), 1)
        self.assertEqual(next_repeat_code(1), 0)
        self.assertEqual(next_repeat_code(None), 2)


class PlaybackStatusTests(unittest.TestCase):
    def test_maps_windows_playback_codes(self) -> None:
        self.assertEqual(status_from_playback(4), "playing")
        self.assertEqual(status_from_playback(5), "paused")
        self.assertEqual(status_from_playback(2), "playing")
        self.assertEqual(status_from_playback(3), "stopped")
        self.assertEqual(status_from_playback(0), "stopped")


class TimelineTests(unittest.TestCase):
    def test_position_and_duration_are_relative_to_the_start(self) -> None:
        result = timeline_seconds(
            timedelta(0), timedelta(seconds=114), timedelta(seconds=67.954)
        )

        self.assertEqual(result, (67.954, 114.0))

    def test_no_timeline_gives_no_numbers(self) -> None:
        self.assertEqual(timeline_seconds(timedelta(0), timedelta(0), timedelta(0)), (None, None))

    def test_position_is_clamped_into_the_track(self) -> None:
        position, _ = timeline_seconds(
            timedelta(0), timedelta(seconds=100), timedelta(seconds=130)
        )

        self.assertEqual(position, 100.0)

    def test_the_zero_date_means_never_updated(self) -> None:
        self.assertIsNone(position_updated_at(datetime(1601, 1, 1, tzinfo=timezone.utc)))
        moment = datetime(2026, 12, 21, 22, 14, tzinfo=timezone.utc)
        self.assertEqual(position_updated_at(moment), moment)


class CoverTypeTests(unittest.TestCase):
    def test_magic_bytes_win_over_the_declared_type(self) -> None:
        self.assertEqual(image_content_type(b"\x89PNG\r\n", ""), "image/png")
        self.assertEqual(image_content_type(b"\xff\xd8\xff\xe0", "image/png"), "image/jpeg")
        self.assertEqual(image_content_type(b"GIF89a", "image/gif"), "image/gif")


class PickSessionTests(unittest.TestCase):
    def test_spotify_wins_over_the_current_session(self) -> None:
        self.assertEqual(pick_session_index(["chrome.exe", "Spotify.exe"], [False, False], "chrome.exe"), 1)

    def test_prefers_a_playing_app_over_idle_spotify(self) -> None:
        self.assertEqual(pick_session_index(["Spotify.exe", "chrome.exe"], [False, True], None), 1)

    def test_prefers_playing_spotify_over_another_playing_app(self) -> None:
        self.assertEqual(pick_session_index(["chrome.exe", "Spotify.exe"], [True, True], None), 1)

    def test_keeps_the_paused_app_shown_last_over_idle_spotify(self) -> None:
        self.assertEqual(
            pick_session_index(["Spotify.exe", "chrome.exe"], [False, False], None, "chrome.exe"), 1
        )

    def test_falls_back_to_the_current_then_the_first_session(self) -> None:
        self.assertEqual(pick_session_index(["a.exe", "b.exe"], [False, False], "b.exe"), 1)
        self.assertEqual(pick_session_index(["a.exe", "b.exe"], [False, False], None), 0)
        self.assertIsNone(pick_session_index([], [], None))


@patch("app.media.WinSessionManager", None)
class WithoutMediaControlsTests(unittest.IsolatedAsyncioTestCase):
    async def test_nothing_is_playing(self) -> None:
        response = await MediaService().current()

        self.assertIsNone(response.session)

    async def test_a_control_command_is_a_conflict(self) -> None:
        with self.assertRaises(HTTPException) as caught:
            await MediaService().control("next")

        self.assertEqual(caught.exception.status_code, 409)


if __name__ == "__main__":
    unittest.main()
