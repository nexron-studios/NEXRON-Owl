"""AirPods and iPhone battery levels for the dashboard's battery card.

Works like the NEXRON battery widget and reads its ``config.json``: the
AirPods levels come from their BLE adverts (see ``airpods.py``), the iPhone's
from the battery Windows keeps for paired Bluetooth devices.
"""

from __future__ import annotations

import asyncio
import logging
import threading
import time
from datetime import datetime, timedelta

from .airpods import APPLE_COMPANY_ID, AirPodsBattery, AirPodsKeys, Level, is_own_address, load_config, parse_advert
from .battery_models import AirPodsReading, AirPodsStatus, BatteryLevel, BatteryResponse, DeviceBattery
from .config import Settings
from .device_battery import read_device_batteries
from .normalize import now

try:
    from winrt.windows.devices.bluetooth.advertisement import (
        BluetoothLEAdvertisementWatcher,
        BluetoothLEAdvertisementWatcherStatus,
        BluetoothLEScanningMode,
    )
except ImportError:  # not Windows, or the winrt wheels are not installed
    BluetoothLEAdvertisementWatcher = None

logger = logging.getLogger(__name__)

#: Windows refreshes a device's battery value rarely; asking more often only costs time.
DEVICE_POLL_SECONDS = 60.0

#: A part not heard from this long lies in the closed case; matches the frontend's away limit.
PART_STALE = timedelta(minutes=2)

_PARTS = ("left", "right", "case")


def _demo() -> BatteryResponse:
    return BatteryResponse(
        airpods=AirPodsReading(
            status="seen",
            left=BatteryLevel(percent=82, is_charging=False),
            right=BatteryLevel(percent=78, is_charging=False),
            case=BatteryLevel(percent=64, is_charging=True),
            last_seen_at=now(),
        ),
        devices=[DeviceBattery(name="iPhone", percent=71)],
    )


def _to_model(level: Level | None) -> BatteryLevel | None:
    return None if level is None else BatteryLevel(percent=level.percent, is_charging=level.is_charging)


class BatteryService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._lock = threading.Lock()  # adverts arrive on a WinRT thread
        self._status: AirPodsStatus = "unsupported"
        self._battery = AirPodsBattery()
        self._last_seen_at: datetime | None = None
        self._parts_seen_at: dict[str, datetime] = {}
        self._is_stopped = False
        self._keys: AirPodsKeys | None = None
        self._watcher = None
        self._hidden_devices: frozenset[str] = frozenset()
        self._devices: list[DeviceBattery] = []
        self._devices_read_at: float | None = None
        self._devices_lock = asyncio.Lock()

    def start(self) -> None:
        if self._settings.demo_mode:
            return
        try:
            config = load_config(self._settings.airpods_config_path)
        except (OSError, ValueError) as error:
            # The messages name the field, never the key itself.
            logger.warning("batteries.invalid_config: %s", error)
            self._status = "invalid_config"
            return
        self._hidden_devices = config.hidden_devices
        if BluetoothLEAdvertisementWatcher is None:
            return
        if config.keys is None:
            self._status = "missing_keys"
            return
        self._keys = config.keys
        self._status = "waiting"
        self._watcher = BluetoothLEAdvertisementWatcher()
        self._watcher.scanning_mode = BluetoothLEScanningMode.ACTIVE
        self._watcher.add_received(self._on_received)
        self._keep_watcher_alive()

    def stop(self) -> None:
        self._is_stopped = True
        if self._watcher is not None:
            self._watcher.stop()

    def _on_received(self, _watcher: object, args: object) -> None:
        keys = self._keys
        if keys is None:
            return
        for section in args.advertisement.manufacturer_data:
            if section.company_id != APPLE_COMPANY_ID:
                continue
            battery = parse_advert(bytes(memoryview(section.data)), keys.enc_key)
            # The IRK check filters out other people's AirPods nearby.
            if battery is None or not is_own_address(args.bluetooth_address, keys.irk):
                continue
            stamp = now()
            with self._lock:
                self._battery = self._battery.merge(battery)
                self._last_seen_at = stamp
                self._parts_seen_at |= {part: stamp for part in _PARTS if getattr(battery, part)}
                self._status = "seen"

    def _keep_watcher_alive(self) -> None:
        """The watcher aborts when Bluetooth is switched off and never resumes on its own."""
        if self._is_stopped or self._watcher is None:
            return
        if self._watcher.status == BluetoothLEAdvertisementWatcherStatus.STARTED:
            return
        try:
            self._watcher.start()
            is_down = self._watcher.status == BluetoothLEAdvertisementWatcherStatus.ABORTED
        except OSError as error:
            logger.warning("batteries.scan_down: %s", error)
            is_down = True
        with self._lock:
            if is_down:
                self._status = "unavailable"
            elif self._status == "unavailable":
                self._status = "seen" if self._last_seen_at else "waiting"

    async def _refresh_devices(self) -> None:
        async with self._devices_lock:
            is_fresh = (
                self._devices_read_at is not None
                and time.monotonic() - self._devices_read_at < DEVICE_POLL_SECONDS
            )
            if is_fresh:
                return
            self._devices_read_at = time.monotonic()
            try:
                devices = await read_device_batteries()
            # TypeError: a property of an unexpected type; the old list stays.
            except (OSError, TypeError) as error:
                logger.warning("batteries.devices_unreadable: %s", error)
                return
            self._devices = [device for device in devices if device.name not in self._hidden_devices]

    def _reading(self) -> AirPodsReading:
        """A pod back in the case goes silent while the other keeps reporting, so each part ages on its own."""
        stamp = now()
        is_away = self._last_seen_at is None or stamp - self._last_seen_at > PART_STALE

        def part(name: str) -> BatteryLevel | None:
            seen_at = self._parts_seen_at.get(name)
            if not is_away and (seen_at is None or stamp - seen_at > PART_STALE):
                return None
            return _to_model(getattr(self._battery, name))

        return AirPodsReading(
            status=self._status,
            left=part("left"),
            right=part("right"),
            case=part("case"),
            last_seen_at=self._last_seen_at,
        )

    async def current(self) -> BatteryResponse:
        if self._settings.demo_mode:
            return _demo()
        self._keep_watcher_alive()
        if self._settings.batteries_enabled:
            await self._refresh_devices()
        with self._lock:
            reading = self._reading()
        return BatteryResponse(airpods=reading, devices=self._devices)
