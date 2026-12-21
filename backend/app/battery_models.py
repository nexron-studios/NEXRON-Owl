"""Response shapes of ``GET /api/batteries``."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

AirPodsStatus = Literal[
    "unsupported",  # not Windows, or the Bluetooth wheels are missing
    "missing_keys",  # the widget config holds no AirPods keys yet
    "invalid_config",  # the widget config exists but cannot be read
    "unavailable",  # Bluetooth is off or the adapter is gone
    "waiting",  # scanning, no advert from the own AirPods yet
    "seen",
]


class BatteryLevel(BaseModel):
    percent: int = Field(ge=0, le=100)
    is_charging: bool


class AirPodsReading(BaseModel):
    status: AirPodsStatus
    left: BatteryLevel | None = None
    right: BatteryLevel | None = None
    case: BatteryLevel | None = None
    last_seen_at: datetime | None = Field(
        default=None, description="Last advert from the own AirPods; old means they are in the closed case."
    )


class DeviceBattery(BaseModel):
    name: str = Field(description="Name the device was paired under, e.g. the iPhone.")
    percent: int = Field(ge=0, le=100)


class BatteryResponse(BaseModel):
    airpods: AirPodsReading
    devices: list[DeviceBattery]
