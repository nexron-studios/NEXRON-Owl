"""Decode AirPods battery levels from Apple proximity-pairing BLE adverts.

Ported from NEXRON battery widget (``src-tauri/src/airpods.rs``, ``config.rs``).
Current AirPods firmware zeroes the plaintext battery nibbles; the real levels
sit in the last 16 bytes, AES-128 encrypted with the pairing's MagicAccEncKey.
The keys are read from the widget's ``config.json``, so both apps share one setup.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

APPLE_COMPANY_ID = 0x004C
KEY_LENGTH = 16

_PROXIMITY_PAIRING_TYPE = 0x07
_MIN_ADVERT_LEN = 27
_STATUS_INDEX = 5
_STATUS_LEFT_IS_PRIMARY = 0x20
_CHARGING_BIT = 0x80
_LEVEL_MASK = 0x7F
_MAX_LEVEL = 100
_RPA_PART_LEN = 3
_KEY_SEPARATORS = " <>-:\t"


@dataclass(frozen=True)
class Level:
    percent: int
    is_charging: bool


@dataclass(frozen=True)
class AirPodsBattery:
    left: Level | None = None
    right: Level | None = None
    case: Level | None = None

    def merge(self, newer: AirPodsBattery) -> AirPodsBattery:
        """Keep the last known value for every part the newer advert does not report."""
        return AirPodsBattery(
            left=newer.left or self.left,
            right=newer.right or self.right,
            case=newer.case or self.case,
        )


@dataclass(frozen=True)
class AirPodsKeys:
    #: Byte order as the address check needs it, i.e. reversed from the keychain.
    irk: bytes
    enc_key: bytes


@dataclass(frozen=True)
class BatteryConfig:
    keys: AirPodsKeys | None
    hidden_devices: frozenset[str]


def _aes(key: bytes, block: bytes, *, is_decrypt: bool) -> bytes:
    cipher = Cipher(algorithms.AES(key), modes.ECB())
    worker = cipher.decryptor() if is_decrypt else cipher.encryptor()
    return worker.update(block) + worker.finalize()


def is_own_address(address: int, irk: bytes) -> bool:
    """Resolve a resolvable private address against an IRK (BT Core Vol 3 Part H 2.2.2)."""
    raw = address.to_bytes(6, "big")
    prand, address_hash = raw[:_RPA_PART_LEN], raw[_RPA_PART_LEN:]
    padded = bytes(KEY_LENGTH - _RPA_PART_LEN) + prand
    return _aes(irk, padded, is_decrypt=False)[-_RPA_PART_LEN:] == address_hash


def _level(raw: int) -> Level | None:
    percent = raw & _LEVEL_MASK
    # 0x7F means "not reported", e.g. the case while it is closed
    if percent > _MAX_LEVEL:
        return None
    return Level(percent=percent, is_charging=bool(raw & _CHARGING_BIT))


def parse_advert(data: bytes, enc_key: bytes) -> AirPodsBattery | None:
    """``data`` is the Apple manufacturer data without the company id."""
    if len(data) < _MIN_ADVERT_LEN or data[0] != _PROXIMITY_PAIRING_TYPE:
        return None
    status = data[_STATUS_INDEX]
    plain = _aes(enc_key, data[-KEY_LENGTH:], is_decrypt=True)
    primary, secondary = _level(plain[1]), _level(plain[2])
    left, right = (primary, secondary) if status & _STATUS_LEFT_IS_PRIMARY else (secondary, primary)
    # No status bit gates the case level: charging AirPods 4 send status 0x04
    # without the "in case" bit and still a valid case level.
    return AirPodsBattery(left=left, right=right, case=_level(plain[3]))


def parse_key(text: str, field: str) -> bytes:
    """Accept the key with any separators the Mac keychain or a copy adds."""
    text = text.strip().removeprefix("0x")
    if any(char not in _KEY_SEPARATORS and char not in "0123456789abcdefABCDEF" for char in text):
        raise ValueError(f"{field} must contain exactly 32 hex digits")
    digits = "".join(char for char in text if char not in _KEY_SEPARATORS)
    if len(digits) != 2 * KEY_LENGTH:
        raise ValueError(f"{field} must contain exactly 32 hex digits")
    return bytes.fromhex(digits)


def parse_config(raw: dict[str, object]) -> BatteryConfig:
    irk_text = str(raw.get("magicAccIrk") or "")
    enc_text = str(raw.get("magicAccEncKey") or "")
    hidden = raw.get("hiddenDevices") or []
    if not isinstance(hidden, list):
        raise ValueError("hiddenDevices must be a list of names")
    keys = None
    if irk_text.strip() and enc_text.strip():
        # The keychain stores the IRK little-endian; the address check needs it
        # the other way round. The EncKey is used as stored.
        keys = AirPodsKeys(
            irk=parse_key(irk_text, "magicAccIrk")[::-1],
            enc_key=parse_key(enc_text, "magicAccEncKey"),
        )
    return BatteryConfig(keys=keys, hidden_devices=frozenset(str(name) for name in hidden))


def load_config(path: Path) -> BatteryConfig:
    """Raises ``ValueError`` (or ``OSError``) for a config that exists but is broken."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return BatteryConfig(keys=None, hidden_devices=frozenset())
    raw = json.loads(text)
    if not isinstance(raw, dict):
        raise ValueError("config.json must hold an object")
    return parse_config(raw)
