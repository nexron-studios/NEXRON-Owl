import { describe, expect, it } from "vitest";
import type { AirPodsReading } from "@/api/types";
import { airpodsViewOf, isLow, phoneOf } from "../batteries";

const NOW = Date.parse("2026-12-22T10:00:00Z");

const reading = (overrides: Partial<AirPodsReading>): AirPodsReading => ({
  status: "seen",
  left: { percent: 72, is_charging: false },
  right: { percent: 70, is_charging: false },
  case: null,
  last_seen_at: "2026-12-22T09:59:50Z",
  ...overrides,
});

describe("airpodsViewOf", () => {
  it("should show the pods while adverts keep coming", () => {
    expect(airpodsViewOf(reading({}), NOW)).toBe("pods");
  });

  it("should call the AirPods away after two silent minutes", () => {
    expect(
      airpodsViewOf(reading({ last_seen_at: "2026-12-22T09:57:59Z" }), NOW),
    ).toBe("away");
  });

  it("should pass every other status through", () => {
    expect(airpodsViewOf(reading({ status: "unavailable" }), NOW)).toBe(
      "unavailable",
    );
  });
});

describe("isLow", () => {
  it("should treat 20 percent as low and 21 as fine", () => {
    expect([isLow(20), isLow(21)]).toEqual([true, false]);
  });
});

describe("phoneOf", () => {
  it("should prefer the iPhone over other devices", () => {
    const devices = [
      { name: "Pixel Buds", percent: 40 },
      { name: "Jonas iPhone", percent: 87 },
    ];

    expect(phoneOf(devices)).toEqual({ name: "Jonas iPhone", percent: 87 });
  });

  it("should leave the phone ring empty when no iPhone is paired", () => {
    expect(phoneOf([{ name: "MX Master 3", percent: 40 }])).toBeUndefined();
  });
});
