// The browser's lighting must match village/study/lighting.py and calendar.py.
// Regenerate the samples with `python -m study.site_export` from village/.
import { describe, expect, it } from "vitest";
import samples from "./lighting-samples.json";
import { dailyLight, finaleLight, scheduledLighting } from "../src/lighting";

function expectClose(actual: readonly number[], expected: readonly number[], label: string) {
  expect(actual.length, label).toBe(expected.length);
  actual.forEach((value, i) => expect(value, `${label} [${i}]`).toBeCloseTo(expected[i], 9));
}

describe("lighting matches Python", () => {
  it("daily light", () => {
    for (const [advent, reveal, house, pixel, t, expected] of samples.daily as [
      number, number, number, number, number, number[],
    ][]) {
      expectClose(dailyLight(advent, reveal, house, pixel, t), expected, `daily ${advent} ${reveal} ${house} ${pixel} ${t}`);
    }
  });

  it("finale light", () => {
    for (const [position, pixel, t, expected] of samples.finale as [number, number, number, number[]][]) {
      expectClose(finaleLight(position, pixel, t), expected, `finale ${position} ${pixel} ${t}`);
    }
  });

  it("calendar", () => {
    for (const [instant, [day, mode, elapsed]] of samples.calendar as [string, [number, string, number]][]) {
      const [actualDay, actualMode, actualElapsed] = scheduledLighting(Date.parse(instant));
      expect([actualDay, actualMode], instant).toEqual([day, mode]);
      expect(actualElapsed, instant).toBeCloseTo(elapsed, 6);
    }
  });
});
