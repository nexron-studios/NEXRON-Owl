import asyncio
from types import SimpleNamespace

from app import device_battery
from app.battery_models import DeviceBattery


def fake_device(name: str, **properties: object) -> SimpleNamespace:
    return SimpleNamespace(
        name=name,
        properties=SimpleNamespace(has_key=lambda key: key in properties, lookup=lambda key: properties[key]),
    )


def test_names_le_devices_after_their_classic_entry_and_skips_unknown_levels(monkeypatch) -> None:
    battery, container = device_battery._BATTERY_PROPERTY, device_battery._CONTAINER_ID_PROPERTY
    le_devices = [
        fake_device("4", **{battery: 87, container: "phone"}),
        fake_device("Watch", **{battery: 255, container: "watch"}),
        fake_device("Keyboard", **{container: "keys"}),
    ]
    classic_devices = [fake_device("Jonas iPhone", **{container: "phone"})]

    async def find(aqs_filter: str, _properties: list[str]) -> list[SimpleNamespace]:
        return le_devices if aqs_filter == device_battery._BLE_DEVICES_FILTER else classic_devices

    monkeypatch.setattr(device_battery, "DeviceInformation", object())
    monkeypatch.setattr(device_battery, "_find", find)
    monkeypatch.setattr(device_battery, "unbox_uint8", lambda value: value, raising=False)
    monkeypatch.setattr(device_battery, "unbox_guid", lambda value: value, raising=False)

    assert asyncio.run(device_battery.read_device_batteries()) == [DeviceBattery(name="Jonas iPhone", percent=87)]
