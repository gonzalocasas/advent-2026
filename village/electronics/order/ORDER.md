# Ordering the electronics

There are three orders: the circuit boards from JLCPCB, the base board parts
from Mouser (or Digikey), and the plug-in leads.

## 1. JLCPCB: house boards, assembled

Upload `1_jlcpcb_house_boards/house_board_gerbers.zip` on jlcpcb.com.

| Setting | Value |
| --- | --- |
| Base material | FR-4 |
| Layers | 2 |
| Dimensions | 61.1 × 64.1 mm (read from the zip) |
| PCB qty | 30 |
| Product type | Industrial/Consumer electronics |
| Different design | 1 |
| Delivery format | Single PCB |
| PCB thickness | 1.6 mm |
| PCB color | **White** (silkscreen turns black) |
| Surface finish | HASL (lead-free) |
| Outer copper weight | 1 oz |
| Mark on PCB | **Remove Mark**. Otherwise JLCPCB prints an order number somewhere on the silkscreen |
| Everything else | Default |

Then switch on **PCB Assembly**:

| Setting | Value |
| --- | --- |
| PCBA type | Economic |
| Assembly side | Top side |
| PCBA qty | 30 (or 24 + 6 bare spares) |
| Tooling holes | Added by JLCPCB |
| Confirm parts placement | **Yes**. An engineer checks the LED rotation before assembly |

Next, upload `house_board_bom.csv` as the BOM and `house_board_cpl.csv` as
the CPL. In the parts list, all four lines should be matched:

| Part | LCSC | Per board |
| --- | --- | ---: |
| SKC6812RGBW-WS LED | C5378724 | 3 |
| 100 nF 0603 | C14663 | 3 |
| 10 µF 0805 | C15850 | 1 |
| 330 Ω 0603 | C23138 | 2 |

Stop and check before paying:

- **C5378724 stock**: you need 90 for 30 boards. If it is short, do not
  substitute: the fallback LED (SK6812 MINI RGBW-WS, C7423106) needs a
  different footprint and a board change. [jlc_stock.py](../jlc_stock.py)
  checks the stock through the JLCPCB API.
- **Placement preview**: on every LED, the chamfered corner of the part
  outline is on the pad nearest the small silkscreen dot (GND). LED2 (front)
  and LED3 (right) are turned 180°.

## 2. JLCPCB: base board, bare

Add a second PCB to the same cart:
`2_jlcpcb_base_board/base_board_gerbers.zip`.

110 × 70 mm, 2 layers, qty 5, 1.6 mm, **white**, HASL lead-free, Remove Mark.
**No assembly.**

## 3. Base board parts (Mouser / Digikey)

Upload [3_mouser_base_board.csv](3_mouser_base_board.csv) to Mouser's
BOM Tool (mouser.com/bom). Map *Mfr Part Number* and *Quantity*; the other
columns are notes. Check every matched line before adding it to the cart.

The quantities include spares where parts are cheap or easy to lose.

| Qty | Ref | Part |
| ---: | --- | --- |
| 1 | J1 | Phoenix Contact MKDS 1,5/ 2-5,08 (1715721), screw terminal, 2-pole, 5.08 mm |
| 1 | F1 | Schurter OGN 0031.8201 fuse holder, 5 × 20 mm, PCB |
| 5 | F1 | 5 × 20 mm fuse, **T5A** slow-blow, 250 V (1 + 4 spares) |
| 1 | D1 | Littelfuse **MBR1045**, two-lead TO-220AC. **Not** MBR1045CT |
| 1 | D2 | Littelfuse SA5.0A TVS diode, DO-15 |
| 2 | D3 | 1N5819 Schottky, DO-41 |
| 1 | C1 | Electrolytic 1000 µF, ≥ 10 V, radial, Ø10 mm, 5.0 mm pitch |
| 4 | C2–C5 | Electrolytic 470 µF, ≥ 10 V, radial, Ø8 mm, 3.5 mm pitch |
| 2 | C6 | Ceramic 100 nF, 50 V, 5.0 mm pitch |
| 2 | U1 | TI **SN74AHCT125N**, DIP-14 |
| 6 | R1–R4 | Resistor 10 kΩ, 0.25 W, axial |
| 6 | R5–R8 | Resistor 100 Ω, 0.25 W, axial |
| 5 | F2–F5 | Bourns **MF-RHT200**, resettable fuse, 2.0 A hold |
| 4 | J2–J5 | Phoenix Contact **PTSA 1,5/ 3-3,5-F (1984976)**, push-in, 3-pole |
| 2 | J7, J8 | Female header 1 × 7, 2.54 mm |
| 1 | J6 | Female header 1 × 4, 2.54 mm (optional) |

The XIAO ESP32S3 comes with its own male headers. The full list with
references is in [base_board_parts.csv](../base_board/fab/base_board_parts.csv).

## 4. Plug-in leads (in the Mouser order)

**30 × SparkFun CAB-14575** (Mouser 474-CAB-14575), LED Strip Pigtail
Connector: a JST SM 3-pin male/female pair on short leads. 24 go to the houses,
4 to the chain feeds and 2 are spares. Spare pairs plugged together make an
extension, for example for the 268 mm link from house 12 to 24.

Four female halves go on the chain feeds: each is spliced onto a length of
3-core cable whose other end goes into the base board's push-in terminal. See
[the wiring guide](../wiring/WIRING.md) for the cut lengths and steps.

The leads have red, green and yellow wires. Every board and feed in the
village uses this mapping, checked with a meter on a plugged-together pair:

| Board pad | Wire |
| --- | --- |
| 5V | Red |
| G | Green |
| D | Yellow |

## Order history

Both orders were placed on 2026-12-06. JLCPCB had all 90 LEDs in stock and
shipped 30 assembled house boards and 5 bare base boards. The Mouser basket
(base board parts and 30 lead pairs) came to 73.07 CHF with free shipping
(DDP).
