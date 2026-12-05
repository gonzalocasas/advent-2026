"""The live Advent schedule. Manual previews can override it in the viewer."""

from datetime import datetime
from zoneinfo import ZoneInfo


ZURICH = ZoneInfo("Europe/Zurich")
FIRST_SEASON = 2026


def scheduled_lighting(instant):
    """Return the Advent day, lighting mode and seconds since that mode began."""
    local = instant.astimezone(ZURICH)
    december_year = local.year - (local.month != 12)
    finale_start = datetime(december_year, 12, 24, 22, tzinfo=ZURICH)
    if december_year >= FIRST_SEASON and local >= finale_start:
        return 24, "finale", instant.timestamp() - finale_start.timestamp()
    if local.month != 12 or local.year < FIRST_SEASON:
        return 0, "daily", 0.0
    day = local.day - (local.hour < 7)
    if not day:
        return 0, "daily", 0.0
    reveal = datetime(local.year, 12, day, 7, tzinfo=ZURICH)
    return day, "daily", instant.timestamp() - reveal.timestamp()
