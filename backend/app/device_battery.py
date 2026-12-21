"""Battery levels Windows already knows for paired Bluetooth LE devices, e.g. the iPhone.

Ported from the battery widget's ``device_battery.rs``.
"""

from __future__ import annotations

from .battery_models import DeviceBattery

try:
    from winrt.system import unbox_guid, unbox_uint8
    from winrt.windows.devices.enumeration import DeviceInformation, DeviceInformationKind
except ImportError:  # not Windows, or the winrt wheels are not installed
    DeviceInformation = None

_BATTERY_PROPERTY = "{104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2"
_CONTAINER_ID_PROPERTY = "System.Devices.ContainerId"
_BLE_DEVICES_FILTER = 'System.Devices.DeviceInstanceId:~<"BTHLE\\DEV_"'
_CLASSIC_DEVICES_FILTER = 'System.Devices.DeviceInstanceId:~<"BTHENUM\\DEV_"'


def _lookup(device: object, key: str) -> object | None:
    # Devices without a battery service carry the key with a null value.
    properties = device.properties
    return properties.lookup(key) if properties.has_key(key) else None


def _container_of(device: object) -> object | None:
    value = _lookup(device, _CONTAINER_ID_PROPERTY)
    if value is None:
        return None
    try:
        return unbox_guid(value)
    except TypeError:  # not a GUID; the device just keeps its own name
        return None


async def _find(aqs_filter: str, properties: list[str]) -> list[object]:
    return list(
        await DeviceInformation.find_all_async_with_kind_aqs_filter_and_additional_properties(
            aqs_filter, properties, DeviceInformationKind.DEVICE
        )
    )


async def read_device_batteries() -> list[DeviceBattery]:
    """Raises ``OSError`` when Windows refuses the query."""
    if DeviceInformation is None:
        return []
    found = await _find(_BLE_DEVICES_FILTER, [_BATTERY_PROPERTY, _CONTAINER_ID_PROPERTY])
    # An iPhone's LE entry can carry a meaningless name like "4"; the classic
    # entry in the same container carries the name it was paired under.
    classic_names = {
        container: device.name
        for device in await _find(_CLASSIC_DEVICES_FILTER, [_CONTAINER_ID_PROPERTY])
        if (container := _container_of(device)) is not None
    }
    return [battery for device in found if (battery := _battery_of(device, classic_names))]


def _battery_of(device: object, classic_names: dict[object, str]) -> DeviceBattery | None:
    value = _lookup(device, _BATTERY_PROPERTY)
    if value is None:
        return None
    try:
        percent = unbox_uint8(value)
    except TypeError:  # not a byte; skip only this device
        return None
    # 255 and other values above 100 mean "unknown".
    if percent > 100:
        return None
    return DeviceBattery(name=classic_names.get(_container_of(device)) or device.name, percent=percent)
