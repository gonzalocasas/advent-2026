"""Parameters, deterministic compositions and conservative envelope checks."""
from dataclasses import asdict, dataclass, replace
import math
import random

from .materials import (BEIGE, BEIGE_HOUSES, FILAMENTS, IVORY_WHITE, LAMP_FILAMENTS, PAVING_FILAMENT,
                        SCENERY_FILAMENTS, STALL_FILAMENTS, WHITE_OAK, part_record)

TRAY_HEIGHT = 6.0
TRAY_CLEARANCE = .35
LED_SEAT_HALF_WIDTH = 6.3
LED_RAIL_WIDTH = 1.2
LED_EDGE_CLEARANCE = .05
FRONT_WELL_EXTENSION = 4.0
SIDE_PICKUP_SIZE = (8, 10)
WIRE_SLOT_Y = 1.7
WIRE_HOLE_DIAMETER = 5.0

# v2 house board (nordic_advent_handoff/v2/house_board): one outline for all
# houses. Wider houses centre it with ribs and move their side pickups inward.
PCB_SIZE = (61.1, 64.1)
PCB_SIDE_LED_X = 23.0
PCB_CLEARANCE = .35

# House 23 opens on December 24 and gets a taller body, a star window and a
# separately printed lantern tower with a spire on its ridge.
FINALE_HOUSE = 23
SPIRE_HEIGHT = 53.0


def tray_inset(p):
    return p.wall + TRAY_CLEARANCE


def front_light_depth(house, p):
    return p.light_channel + (FRONT_WELL_EXTENSION if house.tray_height else 0)


def side_led_x(house, p):
    return house.w/2 - tray_inset(p) - LED_SEAT_HALF_WIDTH - LED_RAIL_WIDTH - LED_EDGE_CLEARANCE


def front_led_y(house, p):
    if not house.tray_height:
        return -house.d/2 + p.wall + 3.5
    return -house.d/2 + tray_inset(p) + LED_SEAT_HALF_WIDTH + LED_RAIL_WIDTH + LED_EDGE_CLEARANCE


def wire_slots(house):
    # Retain the existing wood bore coordinates for the smaller nested tray.
    x = house.w/2 - 7.5
    return ((-x, WIRE_SLOT_Y), (x, WIRE_SLOT_Y))


# West to east, with the public square between groups two and three.
FRONT_GROUPS = ((1,2,6),(3,4,5),(8,9),(10,11,12))
REAR_GROUPS = ((13,14,15),(16,17,18),(7,19,20,21),(22,23,24))


# Width, depth, wall height, roof height and form, indexed by house ID.
HOUSE_PROFILES = (
    (56, 57, 72, 25, "gable"),  # 01
    (62, 65, 78, 16, "gable"),  # 02
    (52, 61, 78, 25, "gable"),  # 03
    (68, 63, 84, 5, "flat"),  # 04
    (59, 58, 84, 16, "gable"),  # 05
    (64, 66, 78, 25, "gable"),  # 06
    (54, 59, 72, 21, "gable"),  # 07
    (61, 64, 84, 21, "gable"),  # 08
    (69, 62, 84, 5, "flat"),  # 09
    (55, 60, 78, 16, "gable"),  # 10
    (62, 65, 58, 21, "gable"),  # 11
    (58, 58, 78, 29, "gable"),  # 12
    (56, 57, 88, 21, "gable"),  # 13
    (62, 65, 94, 21, "gable"),  # 14
    (52, 61, 94, 21, "gable"),  # 15
    (68, 63, 88, 5, "flat"),  # 16
    (59, 58, 112, 30, "gable"),  # 17
    (64, 66, 94, 29, "gable"),  # 18
    (54, 59, 68, 21, "gable"),  # 19
    (61, 64, 82, 25, "gable"),  # 20
    (69, 62, 82, 5, "flat"),  # 21
    (55, 60, 112, 30, "gable"),  # 22
    (62, 65, 96, 30, "gable"),  # 23, the December 24 finale house
    (58, 58, 68, 29, "gable"),  # 24
)

@dataclass(frozen=True)
class Parameters:
    width: float = 1097
    depth: float = 291  # Three 97 mm boards; confirmed 2026-11-28.
    height: float = 250
    base_height: float = 24  # 9 mm wood over provisional 15 mm cable clearance.
    setback: float = 12
    gap: float = 10
    eave: float = 3
    wall: float = 1.6
    floor: float = 2
    collar: float = 6
    lift: float = 12
    hand_above: float = 20
    diffuser_allowance: float = 1
    light_channel: float = 8
    side_light_channel: float = 4.8
    gift: tuple = (50, 50, 60)
    retrieval: float = 2
    rear_rise: float = 9
    rear_depth: float = 97

    def check(self):
        for name, value in asdict(self).items():
            if name == "rear_rise" and value == 0:
                continue
            values = value if isinstance(value, tuple) else (value,)
            if any(not math.isfinite(v) or v <= 0 for v in values):
                raise ValueError(f"{name} must contain positive finite dimensions")
        if self.lift < self.collar:
            raise ValueError("Roof lift must exceed collar engagement")
        if self.light_channel<7.2 or self.side_light_channel<3.6:
            raise ValueError("Light channels are too narrow for the partition and floor pickups")


@dataclass(frozen=True)
class House:
    id: int
    band: str
    x: float
    y: float
    w: float
    d: float
    wall_h: float
    roof_h: float
    roof: str
    tint: str
    elevation: float = 0
    window_center_z: float = 38
    body_filament: str = WHITE_OAK
    roof_filament: str = IVORY_WHITE
    tray_height: float = 0  # Height of the floor pocket above the wood.
    spire_h: float = 0  # Lantern tower and spire above the ridge.

    def body_z(self, p):
        return p.base_height + self.elevation

    def bounds(self, p):
        return (self.x-self.w/2-p.eave, self.y-self.d/2-p.eave,
                self.x+self.w/2+p.eave, self.y+self.d/2+p.eave)

    def cavity(self, p):
        # Clear rectangular bay inside the U-shaped partition, below the collar.
        return (self.w-2*p.wall-(0 if self.tray_height else 2*p.side_light_channel),
                self.d-2*p.wall-front_light_depth(self,p),
                self.wall_h-p.floor-p.collar-self.tray_height)


def make_layout(p=Parameters(), variant="clusters", rows=None):
    p.check()
    if variant not in ("street", "clusters", "terraces"):
        raise ValueError(f"Unknown composition: {variant}")
    rows = rows if rows is not None else (3 if variant == "terraces" else 2)
    if not isinstance(rows, int) or rows < 1 or rows > 24:
        raise ValueError("rows must be an integer between 1 and 24")
    house_ids = list(range(1, len(HOUSE_PROFILES) + 1))
    items = []
    start = 0
    counts = [24//rows + (r < 24 % rows) for r in range(rows)]
    four_clusters = variant == "clusters" and rows == 2
    cluster_rows = [tuple(i for group in groups for i in group)
                    for groups in (FRONT_GROUPS,REAR_GROUPS)]
    if four_clusters:
        counts = [len(row) for row in cluster_rows]
    rng = random.Random(38)
    min_width=math.ceil(p.gift[0]+p.retrieval+2*(p.wall+p.side_light_channel))
    for row, count in enumerate(counts):
        band = []
        ids = cluster_rows[row] if four_clusters else house_ids[start:start+count]
        for house_id in ids:
            width, depth, wall_h, roof_h, roof = HOUSE_PROFILES[house_id - 1]
            # Keep the tint field compatible with earlier exported layouts.
            tint = "oak" if house_id % 6 else "white"
            band.append(House(house_id, f"row-{row+1}", 0, 0,
                              max(62, min_width, width), max(68, depth),
                              max(80, wall_h), roof_h, roof, tint,
                              body_filament=BEIGE if house_id in BEIGE_HOUSES else WHITE_OAK))
        # Width-weighted packing, then place remaining space in streets or courts.
        occupied = sum(h.w+2*p.eave for h in band) + p.gap*(count-1)
        spare = p.width-2*p.setback-occupied
        if spare < 0:
            raise ValueError(f"Row {row+1} needs {occupied+2*p.setback:.1f} mm width")
        weights = [1.0]*(count+1)
        if four_clusters:
            # Reserve most of the front row's free width for the public square.
            court_weights = {3: 2.2, 6: 25, 8: 2.5} if row == 0 else {3: 3, 6: 4, 10: 3}
            weights = [0.6] + [
                court_weights[i] if i in court_weights else rng.uniform(.12,.62)
                for i in range(1,count)
            ] + [0.45]
        elif variant == "clusters":
            weights = [0.4] + [5.0 if i % 3 == 0 else 0.15 for i in range(1,count)] + [0.4]
        elif variant == "street":
            weights[0], weights[-1] = ((0.4, 1.6) if row % 2 == 0 else (1.6, 0.4))
        total = sum(weights)
        x = p.setback + spare*weights[0]/total
        # Fixed-depth bands leave a foreground apron; check actual eaves afterwards.
        max_depth = max(h.d for h in band)+2*p.eave
        apron = min(24, p.depth-2*p.setback-4-rows*max_depth-(rows-1)*p.gap)
        y_min = p.setback+apron+max_depth/2
        y_max = p.depth-p.setback-max_depth/2-4
        y = (y_min+y_max)/2 if rows == 1 else y_min+(y_max-y_min)*row/(rows-1)
        if four_clusters and row == 0:
            y -= 8  # Keep LED-carrier mounting bosses clear of the Y97 board seam.
        if four_clusters and row == 1:
            y = p.depth - (p.rear_depth + p.setback) / 2
        for i, h in enumerate(band):
            offset = (4*math.sin((i+row*.65)*1.15) if variant != "terraces" else 0)
            if four_clusters:
                offset = rng.uniform(-12,12)
                if row == 1:
                    # Keep full roof envelopes on the purchased rear board.
                    room = (p.rear_depth - p.setback - max_depth) / 2 - 0.5
                    if room < 0:
                        raise ValueError("Rear board is too shallow for roof and setback")
                    offset *= min(1, room / 12)
                if h.id != 1:
                    height_variation = (-5,1,4,0,2,-4,3,-1,-5,2,-3,4)[(h.id-1)%12]
                    minimum_wall = p.gift[2]+p.floor+p.collar+p.retrieval
                    h = replace(h,wall_h=max(minimum_wall,h.wall_h+height_variation))
                if row == 1:
                    h = replace(h,window_center_z=round(h.wall_h*.65))
                if h.id == FINALE_HOUSE:
                    # Lower windows leave room for the star window under the collar.
                    h = replace(h,window_center_z=round(h.wall_h*.55),spire_h=SPIRE_HEIGHT)
            rise = p.rear_rise if four_clusters and row == 1 else 0
            items.append(replace(h, x=x+p.eave+h.w/2, y=y+offset, elevation=rise,
                                 tray_height=TRAY_HEIGHT if four_clusters else 0))
            x += h.w+2*p.eave+p.gap+spare*weights[i+1]/total
        start += count
    validate(items, p)
    return sorted(items,key=lambda h:h.id)


def rear_terrace(items, p):
    """Depth coordinates of the slope and deck, derived from the roof edges."""
    rear = [h for h in items if h.elevation > 0]
    if not rear:
        return None
    front = [h for h in items if h.elevation == 0]
    if not front or any(h.elevation != rear[0].elevation for h in rear):
        raise ValueError("Rear terrace requires a ground row and a single raised level")
    deck_start = p.depth - p.rear_depth
    if max(h.bounds(p)[3] for h in front) >= deck_start:
        raise ValueError("Rear terrace overlaps front row")
    if any(h.bounds(p)[1] < deck_start for h in rear):
        raise ValueError("Rear roof extends beyond terrace board")
    return {"slope_start_y": deck_start, "deck_start_y": deck_start,
            "rise": rear[0].elevation}



DEFAULT_REVEAL_ORDER = (
    9, 19, 17, 10, 8, 18, 22, 6, 20, 15, 16, 24,
    13, 12, 5, 1, 4, 21, 11, 2, 3, 14, 7, 23,
)


def reveal_order(seed=None):
    """Return the build schedule or generate a four-cluster shuffle from a seed."""
    if seed is None:
        return list(DEFAULT_REVEAL_ORDER)
    rng = random.Random(seed)
    clusters = [list(front+rear) for front,rear in zip(FRONT_GROUPS,REAR_GROUPS)]
    for houses in clusters:
        rng.shuffle(houses)
    order = []
    previous = None
    for _ in range(6):
        visit = rng.sample(range(4),4)
        if visit[0] == previous:
            visit[0],visit[1] = visit[1],visit[0]
        order.extend(clusters[i].pop() for i in visit)
        previous = visit[-1]
    return order


def square_bounds(items,p):
    """Roof-clear public space from the shelf front to the foot of the terrace."""
    front=sorted((h for h in items if h.band=="row-1"),key=lambda h:h.x)
    if [h.id for h in front] != [i for group in FRONT_GROUPS for i in group]:
        return None
    terrace=rear_terrace(items,p)
    rear_edge=min(h.bounds(p)[1] for h in items if h.band!="row-1")
    limit=terrace["slope_start_y"] if terrace else rear_edge
    return front[5].bounds(p)[2],0,front[6].bounds(p)[0],limit


def paving_bounds(square):
    """Printed paving inside the square: clear of the side houses and the terrace foot."""
    if square is None:
        return None
    x0, y0, x1, y1 = square
    return [x0 + 6, y0 + 21, x1 - 6, y1 - 4]


def fence_runs(items, p, variant):
    """Front and side pickets, with an open square entrance and back."""
    square = square_bounds(items,p) if variant=="clusters" else None
    if square is None:
        return []
    inset = 3
    east = p.width - inset
    back = p.depth - inset
    west_gate,_,east_gate,_ = square
    base = p.base_height
    terrace = rear_terrace(items,p)

    def run(start,end,z):
        return {"start":[*start,z],"end":[*end,z],"height":22}

    runs = [run((inset,inset),(west_gate,inset),base),
            run((east_gate,inset),(east,inset),base)]
    for x in (inset,east):
        if terrace is None:
            runs.append(run((x,inset),(x,back),base))
        else:
            step = terrace["deck_start_y"]
            runs.append(run((x,inset),(x,step),base))
            runs.append(run((x,step),(x,back),base+terrace["rise"]))
    return runs


def fence_bounds(run, half_width=2):
    """Return the plan footprint of an axis-aligned fence section."""
    x0,y0,_ = run["start"]
    x1,y1,_ = run["end"]
    if x0 == x1:
        return x0-half_width,y0,x1+half_width,y1
    return x0,y0-half_width,x1,y1+half_width


def validate(items, p, day_order=None):
    p.check()
    errors = []
    if len(items) != 24 or {h.id for h in items} != set(range(1,25)):
        errors.append("Exactly 24 unique stable house IDs (1–24) required")
    if day_order is not None and (
        len(day_order) != 24 or any(type(house_id) is not int for house_id in day_order)
        or set(day_order) != set(range(1,25))
    ):
        errors.append("Day order must be a permutation of house IDs 1–24")
    for h in items:
        if not all(math.isfinite(v) for v in (h.x,h.y,h.w,h.d,h.wall_h,h.roof_h,h.elevation)):
            errors.append(f"House {h.id}: nonfinite geometry")
            continue
        if min(h.w,h.d,h.wall_h,h.roof_h) <= 0 or h.roof not in ("gable","flat"):
            errors.append(f"House {h.id}: invalid dimensions or roof")
        x0,y0,x1,y1 = h.bounds(p)
        if min(x0,y0) < p.setback-1e-6 or x1 > p.width-p.setback+1e-6 or y1 > p.depth-p.setback+1e-6:
            errors.append(f"House {h.id}: roof crosses shelf setback")
        if h.elevation < 0:
            errors.append(f"House {h.id}: negative elevation")
        if not 8 < h.window_center_z < h.wall_h-8:
            errors.append(f"House {h.id}: windows must fit below the roof")
        top = h.body_z(p)+h.wall_h+h.roof_h+h.spire_h
        if top+p.lift+p.hand_above > p.height:
            errors.append(f"House {h.id}: insufficient roof lifting/headroom")
        if any(c < g+p.retrieval for c,g in zip(h.cavity(p),p.gift)):
            errors.append(f"House {h.id}: gift plus retrieval margin does not fit")
        if max(h.w+2*p.eave,h.d+2*p.eave,h.wall_h,h.roof_h+p.collar) > 180:
            errors.append(f"House {h.id}: component exceeds nominal 180 mm build envelope")
    for i,a in enumerate(items):
        for b in items[i+1:]:
            if (abs(a.x-b.x) < (a.w+b.w)/2+2*p.eave+p.gap-1e-6 and
                abs(a.y-b.y) < (a.d+b.d)/2+2*p.eave+p.gap-1e-6):
                errors.append(f"Houses {a.id}/{b.id}: roof envelopes violate {p.gap:g} mm gap")
    if errors:
        raise ValueError("\n".join(errors))
    rear_terrace(items,p)


def report(items,p):
    return {
        "house_count": len(items),
        "minimum_reserved_cavity_mm": [round(min(h.cavity(p)[i] for h in items),2) for i in range(3)],
        "minimum_headroom_after_lift_and_hand_mm": round(min(p.height-h.body_z(p)-h.wall_h-h.roof_h-h.spire_h-p.lift-p.hand_above for h in items),2),
        "roof_coverage_percent": round(100*sum((h.w+2*p.eave)*(h.d+2*p.eave) for h in items)/(p.width*p.depth),1),
        "maximum_reach_to_house_center_mm": round(max(h.y for h in items),1),
        "access_note": "Envelope checks pass; hand reach, rear visibility and removal path need physical validation.",
    }


def stall_position(square):
    if square is None:
        return None
    x0, y0, x1, y1 = square
    if x1 - x0 < 70 or y1 - y0 < 80:
        return None
    return x1 - 43, y1 - 26


def serialize(items,p,variant,day_order=None):
    order = reveal_order() if day_order is None else list(day_order)
    validate(items,p,order)
    square = square_bounds(items,p) if variant == "clusters" else None
    stall_xy = stall_position(square)
    parts = [
        part_record(f"house-{h.id:02}-{name}", filament, house_id=h.id, component=name)
        for h in sorted(items, key=lambda house: house.id)
        for name, filament in (("body", h.body_filament), ("roof", h.roof_filament))
    ]
    if square is not None:
        parts.extend(
            part_record(f"street-lamp-{name}", filament, quantity=4, component=name,
                        **({"material_note": "Translucent diffuser material to select"} if filament is None else {}))
            for name, filament in LAMP_FILAMENTS.items()
        )
    if square is not None:
        parts.append(part_record("public-square-paving", PAVING_FILAMENT))
    if stall_xy is not None:
        parts.extend(
            part_record(f"market-stall-{name}", filament, component=name)
            for name, filament in STALL_FILAMENTS.items()
        )
    from .construction import boards
    return {"wood_boards": boards(p), "schema_version": 6, "units":"mm", "variant":variant,
            "filaments":FILAMENTS, "print_parts":parts,
            "scenery_filaments":SCENERY_FILAMENTS if square is not None else {},
            "shelf":{"width":p.width,"depth":p.depth,"height":p.height},
            "base":{"width":p.width,"depth":p.depth,"height":p.base_height},
            "rear_terrace":rear_terrace(items,p),
            "public_square_bounds_mm":square,
            "public_square_paving_mm":paving_bounds(square),
            "market_stall_xy_mm":stall_xy,
            "fence_runs":fence_runs(items,p,variant),
            "parameters":asdict(p), "day_order":order,
            "side_floor_opening_mm": list(SIDE_PICKUP_SIZE) if square else None,
            "house_led_order": ["left", "front", "right"] if square else None,
            "tray_groups": {f"{w:g}x{d:g}": [h.id for h in items if h.w==w and h.d==d]
                            for w,d in sorted({(h.w,h.d) for h in items if h.tray_height})},
            "houses":[asdict(h) for h in items], "validation":report(items,p)}
