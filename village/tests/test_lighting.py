from datetime import datetime, timezone
import unittest

from study.calendar import scheduled_lighting
from study.lighting import FINALE_PERIOD, finale_light


class CalendarChecks(unittest.TestCase):
    def test_zurich_reveal_finale_and_season_reset(self):
        for year, month, date, hour, minute, expected in (
            (2026, 11, 29, 20, 0, (0, "daily")),
            (2026, 12, 1, 5, 59, (0, "daily")),
            (2026, 12, 1, 6, 0, (1, "daily")),
            (2026, 12, 24, 20, 59, (24, "daily")),
            (2026, 12, 24, 21, 0, (24, "finale")),
            (2027, 1, 15, 0, 0, (24, "finale")),
            (2027, 7, 1, 0, 0, (24, "finale")),
            (2027, 11, 30, 22, 59, (24, "finale")),
            (2027, 11, 30, 23, 0, (0, "daily")),
            (2027, 12, 24, 21, 0, (24, "finale")),
        ):
            instant = datetime(year, month, date, hour, minute, tzinfo=timezone.utc)
            with self.subTest(instant=instant):
                self.assertEqual(scheduled_lighting(instant)[:2], expected)

    def test_finale_phase_is_anchored_to_start(self):
        start = datetime(2026, 12, 24, 21, tzinfo=timezone.utc)
        later = datetime(2027, 1, 1, tzinfo=timezone.utc)
        self.assertEqual(scheduled_lighting(start), (24, "finale", 0))
        self.assertEqual(scheduled_lighting(later), (24, "finale", (later - start).total_seconds()))


class FinaleChecks(unittest.TestCase):
    def test_sweep_reverses_and_glow_continues_between_passes(self):
        first_edge = 3.5 - .65 * 2.5
        red = finale_light(0, 0, first_edge)
        green = finale_light(0, 0, 3.5 + .65 * 2.5)
        self.assertGreater(red[1], red[2] + .5)
        self.assertGreater(green[2], green[1] + .5)
        self.assertGreater(finale_light(1, 0, first_edge)[2], .8)
        self.assertLess(finale_light(1, 2, FINALE_PERIOD + first_edge)[2], .2)
        self.assertGreater(finale_light(0, 2, FINALE_PERIOD + first_edge)[2], .8)
        for time in (20, 26, 33, FINALE_PERIOD + 30, FINALE_PERIOD * 50 + 30):
            with self.subTest(time=time):
                level, red, green, blue = finale_light(.5, 1, time)
                self.assertGreater(level, 1.25)
                self.assertGreater(red, green)
                self.assertGreater(green, blue)


class BrowserSampleChecks(unittest.TestCase):
    def test_web_lighting_samples_are_current(self):
        """web/src/lighting.ts is tested against these; regenerate with python -m study.site_export."""
        import json

        from study.site_export import SAMPLES, lighting_samples

        fresh = json.loads(json.dumps(lighting_samples()))
        self.assertEqual(json.loads(SAMPLES.read_text()), fresh)
