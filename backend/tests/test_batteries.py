import asyncio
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
