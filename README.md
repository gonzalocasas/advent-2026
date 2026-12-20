# Nordic Advent Village

A 24-house Advent calendar that lights up. Each morning in December, one
house on the shelf starts to glow and hides that day's gift under its
lift-off roof. On Christmas Eve the little chapel opens and the whole village
plays a candlelit finale.

![The village at dusk](village/outputs/clusters/village-at-dusk.png)

- **24 printed houses** on a 1097 × 291 mm wooden base, in four clusters
  around a public square, sized for a shelf with 250 mm of clearance.
- **72 RGBW LEDs**, three per house, on identical circuit boards hidden
  under each house's floor. The houses plug together under the base in
  four chains.
- **A XIAO ESP32S3 controller** keeps internet time, reveals a house at
  07:00 Zurich time from December 1 to 24, and serves a test page on the
  local network.
- **Fully generated.** A Python model produces every STL, drawing, drill
  template and wiring plan, and a 3D viewer previews the village and its
  lights on any day.

**[Open the village in 3D in your browser](https://gonzalocasas.github.io/advent-2026/)**

## Where to start

| I want to… | Start here |
| --- | --- |
| See it in 3D | The [web viewer](https://gonzalocasas.github.io/advent-2026/), or the live [Python viewer](village/README.md#viewer) |
| Build one | [Build guide](village/BUILD.md): shopping list, printing, base, soldering, wiring |
| Understand the design | [Design](village/DESIGN.md) · [Circuit boards](village/electronics/PCB.md) · [Wiring](village/electronics/wiring/WIRING.md) |
| Flash the controller | [Firmware](firmware/README.md) |
| Find which house opens when | [Date-to-house key](village/outputs/advent-dates.png) |
| Change the model | [Workspace guide](village/README.md) |

## Quick start

The quickest look is the [web viewer](https://gonzalocasas.github.io/advent-2026/).
To run the live Python viewer, which reloads as you change the model, you need
[uv](https://docs.astral.sh/uv/):

```bash
uv venv --python 3.13 --seed .venv
uv pip install --python .venv/bin/python -r village/requirements-study.lock.txt
cd village
../.venv/bin/python -m study --view
```

Open [127.0.0.1:9001](http://127.0.0.1:9001/), then try **Explode** and
**Play daily lights**.

Flash the controller. It needs [PlatformIO](https://platformio.org/):

```bash
cp -n firmware/src/village_wifi.example.h firmware/src/village_wifi.local.h
# put your Wi-Fi name and password in village_wifi.local.h
pio run -t upload
```

## Repository

```
village/                   the village model and everything generated from it
  BUILD.md, DESIGN.md      build guide and design overview
  study/                   parametric model, print files, viewer and renders
  outputs/
    house-bodies/          24 house bodies (STL)
    house-roofs/           24 roofs and the chapel's tower (STL)
    base-box/              enclosure for the base board (STL)
    base/                  wooden base drawing and A4 drill templates
    clusters/              layout.json, plans, renders, paving tile
  electronics/
    house_board/           KiCad project for the 24 identical house boards
    base_board/            KiCad project for the controller board
    wiring/                chain plan, connection diagram and cable list
    order/                 JLCPCB and Mouser order files
  tests/                   geometry, fit and lighting checks
firmware/                  PlatformIO firmware for the XIAO ESP32S3
web/                       browser viewer published to GitHub Pages
media/                     footage of the finished village
platformio.ini             firmware build configuration
```

## Gallery

| | |
| --- | --- |
| ![Public square](village/outputs/clusters/village-close-up.png) | ![Facade detail](village/outputs/clusters/facade-detail.png) |
| The public square | Facade detail |
| ![House 23 chapel](village/outputs/clusters/chapel-preview.png) | ![House board](village/electronics/house_board/top.png) |
| House 23, the Christmas Eve chapel | The house board: three RGBW LEDs, one board per house |
| ![Base board assembly](village/electronics/base_board/assembly.png) | ![Connections](village/electronics/wiring/connections.svg) |
| Base board soldering guide | From the adapter to the four chains of house boards |

## The finished village

The real one, on the shelf, during the Christmas finale.

![The finished village](media/village.gif)
