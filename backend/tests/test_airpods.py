"""Ported from the battery widget's Rust tests, same fixtures."""

import json

import pytest

from app.airpods import (
    AirPodsBattery,
    Level,
    _aes,
    is_own_address,
    load_config,
    parse_advert,
    parse_key,
)

KEY = bytes(range(16))
PLAINTEXT_HEADER = bytes([0x07, 0x19, 0x01, 0x1B, 0x20])
# Captured from real AirPods 4: the plaintext battery byte is 00 on current firmware
PLAINTEXT_TAIL = bytes([0x00, 0x8F, 0x11, 0x00, 0x05])
SEQUENTIAL = bytes([*range(15), 255])


def advert(status: int, levels: list[int]) -> bytes:
    decrypted = bytes(levels) + bytes(16 - len(levels))
    return PLAINTEXT_HEADER + bytes([status]) + PLAINTEXT_TAIL + _aes(KEY, decrypted, is_decrypt=False)


def test_left_primary_in_case_reports_all_three() -> None:
    battery = parse_advert(advert(0x20 | 0x40, [0, 80, 0x80 | 75, 50]), KEY)

    assert battery == AirPodsBattery(Level(80, False), Level(75, True), Level(50, False))


def test_right_primary_swaps_pods() -> None:
    battery = parse_advert(advert(0x0B, [0, 80, 75, 0x7F]), KEY)

    assert battery == AirPodsBattery(Level(75, False), Level(80, False), None)


def test_reads_the_case_while_charging_without_the_in_case_bit() -> None:
    battery = parse_advert(advert(0x04, [0x00, 0x9A, 0xFF, 0x5C]), KEY)

    assert battery == AirPodsBattery(None, Level(26, True), Level(92, False))


def test_non_proximity_advert_is_ignored() -> None:
    assert parse_advert(bytes([0x10, 0x05]) + bytes(25), KEY) is None


def test_merge_keeps_parts_the_newer_advert_does_not_report() -> None:
    older = AirPodsBattery(Level(40, False), Level(41, False), Level(90, True))
    newer = AirPodsBattery(Level(39, False), None, None)

    assert older.merge(newer) == AirPodsBattery(Level(39, False), Level(41, False), Level(90, True))


def test_resolves_core_spec_sample_address() -> None:
    # BT Core Vol 3 Part H Appendix D.7: prand=708194 -> hash=0dfbaa
    irk = bytes.fromhex("ec0234a357c8ad05341010a60a397d9b")

    assert is_own_address(0x7081940DFBAA, irk)
    assert not is_own_address(0x7081940DFBAB, irk)


@pytest.mark.parametrize(
    "text",
    [
        "000102030405060708090a0b0c0d0eFF",
        "<00010203 04050607 08090a0b 0c0d0eff>",
        "00-01-02-03-04-05-06-07-08-09-0A-0B-0C-0D-0E-FF",
    ],
)
def test_parses_keys_in_every_pasted_form(text: str) -> None:
    assert parse_key(text, "irk") == SEQUENTIAL


@pytest.mark.parametrize("text", ["0001", "zz0102030405060708090a0b0c0d0e0f"])
def test_rejects_malformed_keys(text: str) -> None:
    with pytest.raises(ValueError, match="irk"):
        parse_key(text, "irk")


def test_reverses_the_irk_but_not_the_enc_key(tmp_path) -> None:
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            {
                "magicAccIrk": "000102030405060708090a0b0c0d0eff",
                "magicAccEncKey": "000102030405060708090a0b0c0d0eff",
                "hiddenDevices": ["MX KEYS S"],
            }
        )
    )

    config = load_config(path)

    assert config.keys is not None
    assert config.keys.irk == SEQUENTIAL[::-1]
    assert config.keys.enc_key == SEQUENTIAL
    assert config.hidden_devices == frozenset({"MX KEYS S"})


def test_empty_template_and_missing_file_mean_no_keys(tmp_path) -> None:
    path = tmp_path / "config.json"
    path.write_text('{"magicAccIrk": "", "magicAccEncKey": "", "hiddenDevices": []}')

    assert load_config(path).keys is None
    assert load_config(tmp_path / "missing.json").keys is None
