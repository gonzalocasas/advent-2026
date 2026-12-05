# Plywood deck and House 01 test station

The base is a plywood deck on wood battens, with printed LED carriers,
cable clips and a removable electronics tray. Start with one front station
before cutting the full deck or printing the remaining mounts.

## Build the sample

| Item | First sample |
| --- | --- |
| Plywood coupon | 97 × 97 × 9 mm offcut from the purchased wood |
| LED carrier | [78 × 56 × 6 mm STL](../outputs/base/house-01-led-carrier.stl), flat side on the print bed |
| Drill pattern | [Full-scale House 01 template](../outputs/base/house-01-drill-template.svg) |
| Mounting | Two Ø3.2 mm carrier clearance holes for nominal 3 mm screws |
| House | [Current House 01 body](../outputs/prototype/body.stl) and [matching roof](../outputs/prototype/roof-gable-end-down.stl) |

1. Print the template at 100% and measure the 50 mm reference line. Use the
   house outline to preview placement. Drill one 5 mm front opening and two
   4 mm side openings through the coupon. From the centre of the house,
   the hole offsets are (0, −28.9), (−29.1, −6.8) and (+29.1, −6.8) mm.
   X runs to the right and Y runs towards the back.
2. Print one carrier in Basic PLA Beige. The two tall screw bosses face up
   against the plywood, with the single front pixel seat towards the front
   of the shelf. Centre the tray left to right under the coupon and place its
   front edge 11.5 mm in from the coupon's front edge. Sight the hole centres
   from above to check alignment. Mark pilot positions from the underside
   through the carrier. Limit the screw-tip penetration into the coupon
   to 4–5 mm and use a drill depth stop for the pilot holes.
3. Check the widths and cut marks on the actual SK6812 tape. The open-ended
   12.6 mm seats accept nominal 12 mm tape, with the strip length running left
   to right. Cut one pixel per opening and centre the emitter under the hole.
   Secure each piece with removable electrically insulating tape clear of the
   emitter. The carrier leaves 3.4 mm from the tape seat to the plywood
   underside. Check the actual package and solder-joint height. Use a thin
   insulating shim under the PCB if the emitter sits too far below the deck.
4. Follow the [one-house wiring drawing](bench-wiring.svg) and
   [bench procedure](../ELECTRICAL.md#power-budget-and-bench-test).
   Test front, left and right separately, then together with the diffusers
   and a gift installed. Check for light leaking at floor level. Keep the
   seat clear of snow material and consider a thin opaque gasket around the
   pickups if there's a visible halo. Confirm the house can lift free and
   the carrier can be removed from below without disturbing adjacent wiring.

## Above-deck House 01 trial

The rotated-side trial uses a [matching tray STL](../outputs/base/house-01-rotated-side-tray.stl)
and [body STL](../outputs/base/house-01-rotated-side-body.stl). Both side pieces
run front to back, with their centers 4.1 mm inward from the first tray. The
front LED stays in place. Wire **IN → left → front → right → OUT**. The IN
and OUT slots sit directly behind the side LEDs. Point the left LED's data
arrow toward the front, the front LED's arrow toward the right, and the right
LED's arrow toward the rear. The body has straight openings above the side
LEDs and an open interior along both sides. Use the existing House 01 roof.
Check solder access and side-window brightness with a gift in place before
making more bodies.
See the [rotated exploded view](../outputs/base/house-01-rotated-tray-exploded.png).

### Original tray for the already printed body

The [trial tray STL](../outputs/base/house-01-topside-trial-tray.stl) sits on
the wood and lifts the already printed House 01 body 6 mm. Its small front
lip supports the front pixel's tape. Print it flat and try it on scrap wood.

- **Entry:** mark and drill the wood directly below the slot left of the
  front LED. Aim that pixel's data arrow to the right so DIN faces the slot.
- **Exit:** aim the right LED's arrow toward the center so DOUT is next to
  its inboard slot. Mark and drill the wood directly below that slot.
- **Edge pads:** tin the pads and solder short, fine insulated leads before
  inserting each pixel. The two side notches give those leads room to turn
  back along the top of the tray. Keep the leads clear of the emitters and
  the corner pads that support the house.
- **Between LEDs:** wire front → left → right. Run flat copper on a flat,
  insulating surface, with separate tracks for 5 V, ground and data. Use
  insulated jumpers where tracks cross or bend. Check with a meter for a
  short between 5 V and ground before applying power.
- **Mounting:** the two recessed Ø3.2 mm holes are optional. Keep screw
  heads and shafts clear of all copper tracks if you use them.

Test the copper tape, solder joints and wire clearance on this tray before
changing the house bodies or making trays for the rest of the village.

## Purchased-board base — November 28 revision

The printed House 01 carrier centers the LEDs for 20 houses. Houses 04 and 16 need side
seats at X ±30.6 mm relative to the house center, and houses 09 and 21 need
X ±31.1 mm. The other 20 use X ±29.1 mm. The front seat, mounting bosses
and carrier footprint are shared. The open rails on the House 01 carrier
allow a bare pixel to slide outward by either amount in CAD. Dry-fit with
the soldered wires before printing a full batch. The [underside view](../outputs/clusters/led-carriers-underneath.png)
uses rails centered on each house's pickups.
The modeled rear access openings are for checking assembly. Allow extra room
as needed for the actual solder joints, wire bends and removable board joints.

See the [assembly and section drawing](../outputs/base/board-assembly.png).
The finished footprint is **1097 × 291 mm**, not 1100 × 320 mm.

| Part | Cut / assembly |
| --- | --- |
| Main deck B1–B3 | Three uncut 1000 × 97 × 9 mm boards, side by side |
| Side extension B5a | Crosscut 291 mm from board 5; turn this 291 × 97 × 9 mm piece across the right end, X1000–1097 |
| Rear terrace B4 | One uncut 1000 × 97 × 9 mm board over Y194–291 |
| Terrace extension B5b | Crosscut another 97 mm from board 5; place the 97 × 97 × 9 mm piece over the rear of B5a |
| Under-deck allowance | Provisionally 15 mm for wiring and electronics; measure populated tray before sizing supports |
| Electronics bay | 137 × 70 mm footprint under the square; keep screws and connectors accessible |
| Delock inlet | Mock up X593 on the rear edge; verify plug and cable bend before drilling |

Allow for saw kerf between cuts. The main surface is modeled at 24 mm
above the shelf, with the rear surface at 33 mm. This leaves **41 mm modeled
headroom after the roof-lift and hand allowances**, assuming 250 mm shelf clearance.
The rear is a square 9 mm step at Y194, with no scenic slope.

The front houses move 8 mm forward to keep the existing carrier screw bosses
clear of the Y97 board seam. Rear staggering is reduced to keep the complete
roof envelopes on the 97 mm terrace. House shapes, roofs and gifts are unchanged.

Mount rear LED carriers directly below the **upper 9 mm board**. Cut access
openings in the lower board for carriers, connectors and wire access. Do not
shine through both layers. First test the existing carrier with a 9 mm coupon:
its light path is now 3 mm longer than the original 6 mm plywood proposal.
Keep screw-tip penetration controlled and check the actual light output.

Support both sides of seams, including the side extension. Removable printed
bridges and locking pins are the proposed joining method, but joint geometry,
screw locations and support placement require a physical mock-up and are **not
print-ready**. Plan unplugging connectors for wires crossing detachable joints.
Houses may bridge flat board seams; lift them off before disassembly.

Use the regenerated [routing drawing](base-harness.svg) and
[72 pickup centres](pixel-centres.csv). The cable rails remain Y114 and Y206.
Check carrier access cutouts and joints against the wiring before drilling.
The drawings do not yet specify these cutouts or joint fasteners.

Regenerate the sample files with `../.venv/bin/python -m study.base_station`
and the assembly drawing with `../.venv/bin/python -m study.construction`.
