// Daily and Christmas lighting for the three windows of each house.
// A line-for-line port of village/study/lighting.py and calendar.py; the
// firmware has a third copy in firmware/src/village_lighting.cpp.
// test/lighting.test.ts checks this file against samples from the Python.

export type Rgb = readonly [number, number, number];
/** Emissive intensity, then RGB in 0-1. */
export type Light = readonly [number, number, number, number];
export type Mode = "daily" | "finale";

const TAU = 2 * Math.PI;
export const FINALE_PERIOD = 36.0;
export const WARM_WHITE: Rgb = [1.0, 232 / 255, 189 / 255];
export const EMBER: Rgb = [1.0, 0.64, 0.25];
export const FINALE_GOLD: Rgb = [1.0, 0.53, 0.12];
export const FINALE_CRANBERRY: Rgb = [1.0, 0.045, 0.15];
export const FINALE_PINE: Rgb = [0.02, 0.92, 0.21];
export const CHRISTMAS_CYCLE: readonly (readonly [number, number, Rgb])[] = [
  [0.0, 1.1, WARM_WHITE],
  [1.3, 1.55, [1.0, 0.06, 0.12]],
  [2.6, 1.3, [1.0, 0.06, 0.12]],
  [4.0, 1.25, [0.015, 1.0, 0.16]],
  [5.3, 1.1, [0.015, 1.0, 0.16]],
  [6.8, 1.9, [1.0, 0.49, 0.045]],
  [8.0, 1.55, [1.0, 0.49, 0.045]],
  [9.2, 2.2, WARM_WHITE],
  [12.0, 1.1, WARM_WHITE],
];

export function clamp(value: number): number {
  return Math.max(0, Math.min(1, value));
}

/** Python's `%`: the result takes the sign of the divisor. */
function mod(a: number, b: number): number {
  return ((a % b) + b) % b;
}

function blendRgb(first: Rgb, second: Rgb, weight: number): Rgb {
  return [0, 1, 2].map((i) => first[i] + (second[i] - first[i]) * weight) as unknown as Rgb;
}

export function christmasLight(pixel: number, seconds: number): Light {
  // The same cue reaches the left, front and right windows in that order.
  const time = mod(seconds - 0.95 * pixel, CHRISTMAS_CYCLE[CHRISTMAS_CYCLE.length - 1][0]);
  for (let i = 0; i < CHRISTMAS_CYCLE.length - 1; i++) {
    const start = CHRISTMAS_CYCLE[i];
    const end = CHRISTMAS_CYCLE[i + 1];
    if (time < end[0]) {
      const progress = (time - start[0]) / (end[0] - start[0]);
      const weight = progress * progress * (3 - 2 * progress);
      const level = start[1] + (end[1] - start[1]) * weight;
      return [level, ...blendRgb(start[2], end[2], weight)];
    }
  }
  throw new Error("unreachable: time is below the cycle length");
}

export function dailyLight(
  adventDay: number,
  revealDay: number,
  houseId: number,
  pixel: number,
  seconds: number,
): Light {
  if (revealDay > adventDay) return [0.0, ...WARM_WHITE];
  if (revealDay < adventDay) {
    const phase = houseId * 1.93 + pixel * 0.72;
    const drift =
      0.022 * Math.sin((seconds * TAU) / 11 + phase) + 0.008 * Math.sin((seconds * TAU) / 5.5 + phase * 1.4);
    return [0.21 + drift, ...blendRgb(EMBER, WARM_WHITE, 0.2 + 2 * drift)];
  }
  return christmasLight(pixel, seconds);
}

/** A bright candlelit glow between soft, alternating colour sweeps. */
export function finaleLight(position: number, pixel: number, seconds: number): Light {
  const glow = 1.72 + 0.38 * Math.sin((seconds * TAU) / 10 - position * Math.PI);
  const candlelight = blendRgb(WARM_WHITE, FINALE_GOLD, 0.13 + 0.05 * Math.sin((seconds * TAU) / 13));
  const sweep = Math.floor(seconds / FINALE_PERIOD);
  const time = mod(seconds, FINALE_PERIOD);
  const reverse = mod(sweep, 2) === 1;
  const distance = reverse ? 1 - position : position;
  const window = reverse ? 2 - pixel : pixel;
  const center = 3.5 + 8.5 * distance + 0.16 * window;
  const offset = (time - center) / 2.5;
  if (Math.abs(offset) >= 1) return [glow, ...candlelight];

  // The leading edge is cranberry, the middle is gold and the tail is pine.
  const edge = clamp(Math.abs(offset) / 0.65);
  const outerColor = offset < 0 ? FINALE_CRANBERRY : FINALE_PINE;
  const hue = blendRgb(FINALE_GOLD, outerColor, edge);
  const weight = 0.5 + 0.5 * Math.cos(Math.PI * clamp((Math.abs(offset) - 0.65) / 0.35));
  const peak = 2.18 - 0.87 * edge;
  return [glow + (peak - glow) * weight, ...blendRgb(candlelight, hue, 0.94 * weight)];
}

// The live Advent schedule, in Europe/Zurich time.

const FIRST_SEASON = 2026;
const ZURICH = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Europe/Zurich",
  hourCycle: "h23",
  year: "numeric",
  month: "numeric",
  day: "numeric",
  hour: "numeric",
  minute: "numeric",
  second: "numeric",
});

interface Local {
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
  second: number;
}

function zurich(ms: number): Local {
  const parts = Object.fromEntries(ZURICH.formatToParts(ms).map((p) => [p.type, Number(p.value)]));
  return parts as unknown as Local;
}

/** Epoch milliseconds of a Zurich wall-clock time. */
function zurichEpoch(year: number, month: number, day: number, hour: number): number {
  const guess = Date.UTC(year, month - 1, day, hour);
  const local = zurich(guess);
  const shown = Date.UTC(local.year, local.month - 1, local.day, local.hour, local.minute, local.second);
  return guess - (shown - guess);
}

/** The Advent day, lighting mode and seconds since that mode began. */
export function scheduledLighting(ms: number): [number, Mode, number] {
  const local = zurich(ms);
  const decemberYear = local.year - (local.month !== 12 ? 1 : 0);
  const finaleStart = zurichEpoch(decemberYear, 12, 24, 22);
  if (decemberYear >= FIRST_SEASON && ms >= finaleStart) return [24, "finale", (ms - finaleStart) / 1000];
  if (local.month !== 12 || local.year < FIRST_SEASON) return [0, "daily", 0];
  const day = local.day - (local.hour < 7 ? 1 : 0);
  if (!day) return [0, "daily", 0];
  return [day, "daily", (ms - zurichEpoch(local.year, 12, day, 7)) / 1000];
}
