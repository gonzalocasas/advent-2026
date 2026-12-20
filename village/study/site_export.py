"""Bake the viewer's scene for the static web viewer in web/.

Run from village/:  ../.venv/bin/python -m study.site_export [OUTPUT_DIR]

The live viewer streams compas_pb messages from Python to the compas_threejs_ts
frontend over a WebSocket. Here the same messages are recorded instead of sent:
the App is never started, so its outbox keeps everything queued. The browser
replays them with `viewer.dispatch()`, and runs the lights and the explode
animation itself from scene.json.

Writes:
  scene.bin   the compas_pb messages, each preceded by its length (uint32, little endian)
  scene.json  window panes, moving parts, camera presets and the reveal schedule

`lighting_samples` writes web/test/lighting-samples.json, the reference the
browser's copy of the lighting is tested against.
"""
from datetime import datetime, timezone
import json
import struct
import sys
from pathlib import Path

import compas_pb
from compas_threejs.viewer import App

from .calendar import scheduled_lighting
from .lighting import CHRISTMAS_CYCLE, daily_light, finale_light, EMBER, FINALE_CRANBERRY, FINALE_GOLD, FINALE_PERIOD, FINALE_PINE, WARM_WHITE
from .model import Parameters, make_layout, reveal_order
from .viewer import BACKGROUND, DARK_WINDOW, EXPLODE_SECONDS, MM_PER_VIEW_UNIT, build_scene

WEB = Path(__file__).resolve().parents[2] / "web"
DEFAULT_OUTPUT = WEB / "public"
SAMPLES = WEB / "test" / "lighting-samples.json"


def scene_messages(app):
    """The queued messages a newly connected browser would receive, without UI controls.

    Each object keeps its latest message, in the order it first appeared."""
    latest = {}
    for data, obj_id, persist, *_ in app.outbox._queue:
        if not data or not persist:
            continue
        message = compas_pb.pb_load_bts(data)
        if isinstance(message, dict) and message.get("dispatch") == "ui":
            continue
        latest[obj_id or len(latest)] = data
    return list(latest.values())


def export(output=DEFAULT_OUTPUT):
    p = Parameters()
    houses = make_layout(p)
    order = reveal_order()
    app = App(host="127.0.0.1", websocket_port=0)
    scene = build_scene(app, houses, p)
    messages = scene_messages(app)

    output.mkdir(parents=True, exist_ok=True)
    with (output / "scene.bin").open("wb") as stream:
        for data in messages:
            stream.write(struct.pack("<I", len(data)))
            stream.write(data)

    leftmost = min(h.x for h in houses)
    rightmost = max(h.x for h in houses)
    view = lambda point: [round(v / MM_PER_VIEW_UNIT, 5) for v in point]
    info = {
        "background": BACKGROUND,
        "darkWindow": DARK_WINDOW.hex,
        "explodeSeconds": EXPLODE_SECONDS,
        "houses": {
            str(h.id): {"reveal": order.index(h.id) + 1, "position": (h.x - leftmost) / (rightmost - leftmost)}
            for h in houses
        },
        "windows": [{"guid": str(pane.guid), "house": house.id, "pixel": pixel}
                    for house, pixel, _, pane in scene["windows"]],
        "moving": [{"guid": str(mesh.guid), "offset": view(offset)} for mesh, offset in scene["moving"]],
        "cameras": {name: {"position": view(position), "target": view(target)}
                    for name, (position, target) in scene["cameras"].items()},
        "explodeCamera": {"position": view(scene["explode_camera"][0]),
                          "target": view(scene["explode_camera"][1])},
        # The browser's copy of study/lighting.py checks these against its own.
        "lighting": {"finalePeriod": FINALE_PERIOD, "warmWhite": WARM_WHITE, "ember": EMBER,
                     "finaleGold": FINALE_GOLD, "finaleCranberry": FINALE_CRANBERRY,
                     "finalePine": FINALE_PINE, "christmasCycle": CHRISTMAS_CYCLE},
    }
    (output / "scene.json").write_text(json.dumps(info, indent=1) + "\n")
    return messages, info


def lighting_samples():
    """Reference values from study/lighting.py and calendar.py for the browser's copy."""
    seconds = (0, .4, 1.3, 2.05, 3.7, 5.3, 7.91, 9.2, 11.99, 12.5, 25.3, 47.2, 100.75, 3601.1)
    daily = [[advent, reveal, house, pixel, t, daily_light(advent, reveal, house, pixel, t)]
             for advent, reveal in ((0, 1), (5, 1), (5, 5), (5, 9), (24, 24), (24, 3))
             for house in (1, 17) for pixel in range(3) for t in seconds]
    finale = [[position, pixel, t, finale_light(position, pixel, t)]
              for position in (0, .3, .5, .97) for pixel in range(3)
              for t in (*seconds, 36, 41.5, 52, 70, 72.2, 86.4)]
    instants = ("2026-11-30T23:00:00Z", "2026-12-01T05:59:59Z", "2026-12-01T06:00:00Z",
                "2026-12-10T12:34:56Z", "2026-12-24T05:59:00Z", "2026-12-24T20:59:59Z",
                "2026-12-24T21:00:00Z", "2026-12-31T23:30:00Z", "2027-06-15T10:00:00Z",
                "2027-11-30T22:59:59Z", "2027-11-30T23:00:00Z", "2025-12-05T10:00:00Z")
    calendar = [[instant, list(scheduled_lighting(datetime.fromisoformat(instant).astimezone(timezone.utc)))]
                for instant in instants]
    return {"daily": daily, "finale": finale, "calendar": calendar}


def write_lighting_samples(path=SAMPLES):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(lighting_samples()) + "\n")


def main():
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    messages, info = export(output)
    write_lighting_samples()
    size = (output / "scene.bin").stat().st_size
    print(f"{len(messages)} messages, {size / 1e6:.1f} MB, {len(info['windows'])} windows -> {output}")


if __name__ == "__main__":
    main()
