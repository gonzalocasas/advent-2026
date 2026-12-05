"""Daily and Christmas lighting effects for the three windows of each house."""

from math import cos, pi, sin, tau


FINALE_PERIOD = 36.0
WARM_WHITE = (1.0, 232 / 255, 189 / 255)
EMBER = (1.0, .64, .25)
FINALE_GOLD = (1.0, .53, .12)
FINALE_CRANBERRY = (1.0, .045, .15)
FINALE_PINE = (.02, .92, .21)
CHRISTMAS_CYCLE = (
    (0.0, 1.10, WARM_WHITE),
    (1.3, 1.55, (1.0, .06, .12)),
    (2.6, 1.30, (1.0, .06, .12)),
    (4.0, 1.25, (.015, 1.0, .16)),
    (5.3, 1.10, (.015, 1.0, .16)),
    (6.8, 1.90, (1.0, .49, .045)),
    (8.0, 1.55, (1.0, .49, .045)),
    (9.2, 2.20, WARM_WHITE),
    (12.0, 1.10, WARM_WHITE),
)


def clamp(value):
    return max(0.0, min(1.0, value))


def blend_rgb(first, second, weight):
    return tuple(a + (b - a) * weight for a, b in zip(first, second, strict=True))


def christmas_light(pixel, seconds):
    # The same cue reaches the left, front and right windows in that order.
    time = (seconds - .95 * pixel) % CHRISTMAS_CYCLE[-1][0]
    for start, end in zip(CHRISTMAS_CYCLE, CHRISTMAS_CYCLE[1:]):
        if time < end[0]:
            progress = (time - start[0]) / (end[0] - start[0])
            weight = progress * progress * (3 - 2 * progress)
            level = start[1] + (end[1] - start[1]) * weight
            return level, *blend_rgb(start[2], end[2], weight)


def daily_light(advent_day, reveal_day, house_id, pixel, seconds):
    """Return emissive intensity and RGB for one window."""
    if reveal_day > advent_day:
        return 0.0, *WARM_WHITE
    if reveal_day < advent_day:
        phase = house_id * 1.93 + pixel * .72
        drift = .022 * sin(seconds * tau / 11 + phase) + .008 * sin(seconds * tau / 5.5 + phase * 1.4)
        return .21 + drift, *blend_rgb(EMBER, WARM_WHITE, .20 + 2 * drift)
    return christmas_light(pixel, seconds)


def finale_light(position, pixel, seconds):
    """Keep a bright candlelit glow between soft, alternating color sweeps."""
    glow = 1.72 + .38 * sin(seconds * tau / 10 - position * pi)
    candlelight = blend_rgb(WARM_WHITE, FINALE_GOLD, .13 + .05 * sin(seconds * tau / 13))
    sweep, time = divmod(seconds, FINALE_PERIOD)
    reverse = int(sweep) % 2
    distance = 1 - position if reverse else position
    window = 2 - pixel if reverse else pixel
    center = 3.5 + 8.5 * distance + .16 * window
    offset = (time - center) / 2.5
    if abs(offset) >= 1:
        return glow, *candlelight

    # The leading edge is cranberry, the middle is gold and the tail is pine.
    edge = clamp(abs(offset) / .65)
    outer_color = FINALE_CRANBERRY if offset < 0 else FINALE_PINE
    hue = blend_rgb(FINALE_GOLD, outer_color, edge)
    weight = .5 + .5 * cos(pi * clamp((abs(offset) - .65) / .35))
    peak = 2.18 - .87 * edge
    return glow + (peak - glow) * weight, *blend_rgb(candlelight, hue, .94 * weight)
