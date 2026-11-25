# Current design and build state

The Nordic Advent Village is a reusable Christmas scene with 24 visibly
unnumbered houses on a black IKEA bookshelf. Each house contains a small gift,
often a figure or object that can be added to the scene. The mood is pale wood,
snowy ground and warm windows. See the [visual reference](reference_inspiration.png)
and the [current village at dusk](outputs/clusters/village-at-dusk.png).

## Layout and interaction

- The user approved **1100 × 320 × 250 mm** (width × depth × clear height).
  The absolute available depth is 400 mm.
- **Four quiet clusters**, with **11 houses in front and 13 behind**. The
  entrance to the public square occupies the former two central front-row
  sites. The rear street rises **18 mm** above a **12 mm** modeled base.
- The square is about 151 × 160 mm. Furniture, firs, figures, a market stall,
  and four lamps frame the open area. Three short picket-fence runs sit in
  the clusters. Their modeled height is 22 mm pending a measurement.
- Every day from December 1 through 24, the controller should reveal one
  house at **07:00 Europe/Zurich**. Earlier houses remain softly lit and
  the current house is brighter. The default recorded sequence shuffles
  within four-day blocks and avoids immediate cluster repeats.
- Coordinates, stable house IDs, `day_order`, filament IDs and part
  quantities live in the [cluster layout](outputs/clusters/layout.json).
  The model reserves at least **52.2 × 56.8 × 68 mm** for gifts and has
  **44 mm** minimum modeled overhead clearance after the lift and hand
  allowances. Actual wrapped gifts, rear reach and sightlines need testing.

## Fabrication

The houses have carved facades, side-wall flutes, shaped windows on three
sides and a U-shaped light channel. Six front walls also have a star opening.
The removable roofs use a **6 mm collar with 0.35 mm nominal clearance per
side**. The user printed a House 01 body and started its roof before the
current three-sided-window revision. Evaluate fit with the current matching
body and roof files.

House 01 has a **65 × 68 × 80 mm** body, **1.6 mm** walls and a **2 mm**
floor. The front pickup is **20 × 5 mm** and each side pickup is **3 × 8 mm**.
Try one **59.8 × 24 mm** front diffuser, two **15 × 20 mm** side diffusers,
and a **16 × 16 mm** insert behind the star. Seat the LEDs below the
pickups so the house lifts free without wiring attached. The
[prototype record](outputs/prototype/prototype.json) contains the dimensions
and checks.

The [print plates](outputs/print-plates/manifest.json) cover 62 assigned
parts across 11 A1 mini beds. The four lamp diffusers need a translucent
material. The lamp post has a 2.2 mm wire bore. Test it with the actual
warm-white LED before committing to the glazing material or printing all four.

## Current electrical and base plan

The user placed orders for the **RS PRO 5 V / 8 A adapter and Delock 90174
inlet setup**. The design uses a **XIAO ESP32S3**, **72 SK6812 RGBW pixels**
and four separate fused cluster feeds. Each house has front, left and right
emitters. Four two-lead street lamps share a switched branch. The
[electrical guide](ELECTRICAL.md) documents the schematic, power budget
and bench checks. The [base routing plan](wiring/BASE.md) has connector
labels, cable lanes, route lengths and all 72 pickup coordinates.

The selected construction uses a plywood deck and timber supports, with
printed LED carriers and cable clips. The [deck and test station](wiring/DECK.md)
defines the House 01 coupon, pilot carrier and proposed deck stack. Check
wire and service-bay clearance with the actual components before cutting the
full deck. Keep the snow finish shallow at the house seats and light pickups.
The [PlatformIO/Arduino starter](../firmware/README.md) targets the XIAO
ESP32S3 and has passed a build check. It blinks the onboard LED and reports
serial uptime; village lighting logic and electrical measurements are pending.
Pixel data uses D2/GPIO3, lamp PWM D3/GPIO4, and the optional I²C clock
module uses D4/GPIO5 (SDA) and D5/GPIO6 (SCL).

## Next physical checks

1. Check a current House 01 body and roof together with a wrapped gift.
2. Connect three cut pixels and the diffusers. Check window brightness,
   leakage and the longest intended controller-to-pixel cable.
3. Mock up a rear house at the 18 mm rise under the actual shelf, with a
   front house in place. Check reach, roof withdrawal and sightlines.
4. Fit the adapter plug to the Delock inlet before drilling, then mock up
   the base service bay and verify supply loading and fuse selection.
