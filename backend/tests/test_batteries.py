import asyncio
from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace

import pytest

from app import batteries
from app.airpods import _aes
from app.batteries import BatteryService
from app.battery_models import DeviceBattery
from app.config import Settings

ENC_KEY = bytes(range(16))
# BT Core Vol 3 Part H Appendix D.7 sample; the config holds it reversed, like the keychain.
IRK = bytes.fromhex("ec0234a357c8ad05341010a60a397d9b")
OWN_ADDRESS = 0x7081940DFBAA
STRANGER_ADDRESS = 0x7081940DFBAB


class FakeWatcher:
    def __init__(self) -> None:
        self.status = "created"
        self.handler = None
        self.scanning_mode = None

    def add_received(self, handler) -> None:
        self.handler = handler

    def start(self) -> None:
        self.status = "started"

    def stop(self) -> None:
        self.status = "stopped"


@pytest.fixture
def service(tmp_path, monkeypatch) -> BatteryService:
    monkeypatch.setattr(batteries, "BluetoothLEAdvertisementWatcher", FakeWatcher)
    monkeypatch.setattr(
        batteries,
        "BluetoothLEAdvertisementWatcherStatus",
        SimpleNamespace(STARTED="started", ABORTED="aborted"),
    )
    monkeypatch.setattr(batteries, "BluetoothLEScanningMode", SimpleNamespace(ACTIVE="active"))

    async def devices() -> list[DeviceBattery]:
        return [DeviceBattery(name="iPhone", percent=71), DeviceBattery(name="MX KEYS S", percent=65)]

    monkeypatch.setattr(batteries, "read_device_batteries", devices)
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps({"magicAccIrk": IRK[::-1].hex(), "magicAccEncKey": ENC_KEY.hex(), "hiddenDevices": ["MX KEYS S"]})
    )
    return BatteryService(Settings(airpods_config_path=config))


def advert(levels: list[int], address: int) -> SimpleNamespace:
    encrypted = _aes(ENC_KEY, bytes(levels) + bytes(16 - len(levels)), is_decrypt=False)
    data = bytes([0x07, 0x19, 0x01, 0x1B, 0x20, 0x60, 0x00, 0x8F, 0x11, 0x00, 0x05]) + encrypted
    section = SimpleNamespace(company_id=0x004C, data=data)
    return SimpleNamespace(advertisement=SimpleNamespace(manufacturer_data=[section]), bluetooth_address=address)


def test_reports_own_airpods_and_hides_configured_devices(service: BatteryService) -> None:
    service.start()
    service._watcher.handler(None, advert([0, 80, 0x80 | 75, 50], OWN_ADDRESS))

    response = asyncio.run(service.current())

    assert response.airpods.status == "seen"
    assert (response.airpods.left.percent, response.airpods.right.percent) == (80, 75)
    assert response.airpods.right.is_charging is True
    assert response.airpods.case.percent == 50
    assert response.devices == [DeviceBattery(name="iPhone", percent=71)]


def test_ignores_other_peoples_airpods(service: BatteryService) -> None:
    service.start()
    service._watcher.handler(None, advert([0, 80, 75, 50], STRANGER_ADDRESS))

    response = asyncio.run(service.current())

    assert response.airpods.status == "waiting"
    assert response.airpods.left is None


def test_restarts_a_stopped_scan_on_the_next_request(service: BatteryService) -> None:
    service.start()
    service._watcher.status = "aborted"

    asyncio.run(service.current())

    assert service._watcher.status == "started"


def test_without_keys_says_so(service: BatteryService, tmp_path) -> None:
    service._settings.airpods_config_path.write_text('{"magicAccIrk": "", "magicAccEncKey": ""}')
    service.start()

    assert asyncio.run(service.current()).airpods.status == "missing_keys"


def test_broken_config_still_lists_devices(service: BatteryService) -> None:
    service._settings.airpods_config_path.write_text('{"magicAccIrk": "abc", "magicAccEncKey": "def"}')
    service.start()

    response = asyncio.run(service.current())

    assert response.airpods.status == "invalid_config"
    assert [device.name for device in response.devices] == ["iPhone", "MX KEYS S"]


def test_a_silent_pod_drops_while_the_other_keeps_reporting(service: BatteryService, monkeypatch) -> None:
    service.start()
    clock = [datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)]
    monkeypatch.setattr(batteries, "now", lambda: clock[0])
    service._watcher.handler(None, advert([0, 80, 75, 0x7F], OWN_ADDRESS))
    clock[0] += timedelta(minutes=3)
    # Only the primary pod (left, status 0x60 has the left-primary bit) reports now.
    service._watcher.handler(None, advert([0, 79, 0x7F, 0x7F], OWN_ADDRESS))

    response = asyncio.run(service.current())

    assert response.airpods.left.percent == 79
    assert response.airpods.right is None


def test_closed_case_keeps_every_last_value(service: BatteryService, monkeypatch) -> None:
    service.start()
    clock = [datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)]
    monkeypatch.setattr(batteries, "now", lambda: clock[0])
    service._watcher.handler(None, advert([0, 80, 75, 50], OWN_ADDRESS))
    clock[0] += timedelta(minutes=10)

    reading = asyncio.run(service.current()).airpods

    assert reading.status == "away"
    assert (reading.left.percent, reading.right.percent, reading.case.percent) == (80, 75, 50)


def test_no_restart_after_stop(service: BatteryService) -> None:
    service.start()
    service.stop()

    asyncio.run(service.current())

    assert service._watcher.status == "stopped"


def test_demo_reading_is_fresh(tmp_path) -> None:
    service = BatteryService(Settings(demo_mode=True, airpods_config_path=tmp_path / "none.json"))

    reading = asyncio.run(service.current()).airpods

    assert reading.status == "seen"
    assert reading.last_seen_at is not None


def test_switched_off_reads_nothing(tmp_path) -> None:
    service = BatteryService(Settings(batteries_enabled=False, airpods_config_path=tmp_path / "none.json"))
    service.start()

    response = asyncio.run(service.current())

    assert (response.airpods.status, response.devices) == ("disabled", [])


def test_a_case_not_heard_for_long_keeps_its_level_but_not_its_charging(service: BatteryService, monkeypatch) -> None:
    service.start()
    clock = [datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)]
    monkeypatch.setattr(batteries, "now", lambda: clock[0])
    service._watcher.handler(None, advert([0, 80, 75, 0x80 | 60], OWN_ADDRESS))
    clock[0] += timedelta(hours=5)
    service._watcher.handler(None, advert([0, 70, 68, 0x7F], OWN_ADDRESS))

    case = asyncio.run(service.current()).airpods.case

    assert (case.percent, case.is_charging) == (60, False)
