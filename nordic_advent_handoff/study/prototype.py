"""One hollow proof-of-concept house; mechanical/optical fit requires a test print."""
from dataclasses import asdict
import json
import math
from pathlib import Path

import compas
import numpy as np
import trimesh

from .geometry import box, gable, radial, to_trimesh, from_trimesh
from .facade import arch, hollow_body, light_ports, profile_prism, side_window, star_profile, star_window
from .lamp import export_lamp
from .ornament import fish_scales
from .materials import FILAMENTS, house_body_filename, part_record
from .model import House, Parameters

ROOF_SHELL = 1.6
COLLAR_WALL = 1.2

# Finale lantern tower, printed upright; a spigot seats it in the ridge opening.
TOWER_HALF = 10.0
TOWER_WALL = 1.6
TOWER_RISE = 18.0      # Straight walls above the ridge.
CORNICE = 1.2          # 45° flare under the spire.
SPIRE_RISE = 21.0
FINIAL_RADIUS = 5.5
LIGHT_SHAFT_HALF = 7.0
SPIGOT_FIT = .3        # Clearance per side in the ridge opening.
SPIGOT_WALL = 1.6
SPIGOT_DEPTH = 4.0     # Below the roof's underside at the opening's sides.
KICK_RISE = 2.6        # Flared skirt at the foot of the spire.
KICK_HALF = 8.2
PILASTER = .6          # Corner pilasters stand this far proud of the tower walls.
TOWER_PAD = TOWER_HALF + 1.2  # Shingle-free seat for the tower on the ridge.
VERGE = 1.6            # Plain strip along the front gable under the crossed boards.


def solid_box(*bounds):
    return to_trimesh(box(*bounds))


def make_prototype(h,p,fit=0.35):
    if h.roof != "gable":
        raise ValueError("The first mechanical prototype requires a gable roof")
    return make_house_parts(h, p, fit)


def make_house_parts(h, p, fit=0.35):
    if fit <= 0 or fit >= 1:
        raise ValueError("Prototype collar clearance must be between 0 and 1 mm per side")
    body = hollow_body(h,p)
    roof = make_hollow_roof(h, p, fit)
    for name,mesh in (("body",body),("roof",roof)):
        if not mesh.is_watertight or not mesh.is_volume or len(mesh.split()) != 1:
            raise ValueError(f"{name}: not a single closed, consistently oriented volume")
        if max(mesh.extents) > 180:
            raise ValueError(f"{name}: exceeds A1 mini nominal build volume")
    intersection = trimesh.boolean.intersection([body,roof],engine="manifold")
    if len(intersection.faces) and min(intersection.extents)>1e-6 and abs(intersection.volume) > 1e-4:
        raise ValueError("Seated body and roof interfere")
    return body,roof


def make_hollow_roof(h, p, fit):
    """Open the roof interior through the existing lift-off collar."""
    z = h.wall_h
    x, y = h.w / 2 + p.eave, h.d / 2 + p.eave
    collar_x, collar_y = h.w / 2 - p.wall - fit, h.d / 2 - p.wall - fit
    inner_x, inner_y = collar_x - COLLAR_WALL, collar_y - COLLAR_WALL
    bottom = z - p.collar
    collar_blank = solid_box(-collar_x, -collar_y, bottom, collar_x, collar_y, z + .5)
    if h.roof == "gable":
        outer = to_trimesh(gable(-x, -y, z, x, y, h.roof_h))
        slope = h.roof_h / x
        peak = z + h.roof_h - ROOF_SHELL * math.hypot(1, slope)
        shoulder = peak - slope * inner_x
        profile = [(-inner_x, bottom - 1), (inner_x, bottom - 1),
                   (inner_x, z), (inner_x, shoulder), (0, peak),
                   (-inner_x, shoulder), (-inner_x, z)]
        # The gable at +Y prints last. Taper the cavity into it at 45° so
        # closing the shell does not create a bridge across the roof interior.
        cavity = trimesh.convex.convex_hull(
            [(px, py, pz) for px, pz in profile
             for py in (-inner_y, inner_y - max(0, pz - z))]
        )
    elif h.roof == "flat":
        outer = solid_box(-x, -y, z, x, y, z + h.roof_h)
        cavity = solid_box(-inner_x, -inner_y, bottom - 1,
                           inner_x, inner_y, z + h.roof_h - ROOF_SHELL)
    else:
        raise ValueError(f"Unknown roof shape: {h.roof}")
    pieces = [outer, collar_blank]
    cutters = [cavity]
    if h.spire_h:
        if h.roof != "gable":
            raise ValueError("The lantern tower sits on a gable ridge")
        pieces.extend(gable_crosses(h, p))
        pieces.append(chapel_roof_ornament(h, p))
        # Let the house light up into the tower; the tower hides the opening.
        ridge = z + h.roof_h
        cutters.append(solid_box(-LIGHT_SHAFT_HALF, -LIGHT_SHAFT_HALF, ridge - 12,
                                 LIGHT_SHAFT_HALF, LIGHT_SHAFT_HALF, ridge + 1))
        cutters.extend(rose_window(h, p))
    blank = trimesh.boolean.union(pieces, engine="manifold")
    return trimesh.boolean.difference([blank, *cutters], engine="manifold")


def roof_slope(h, p):
    return h.roof_h / (h.w / 2 + p.eave)


def gable_crosses(h, p):
    """Crossed bargeboards that rise past the front gable apex, Nordic style.

    They lie in the front gable plane, which is the face printed on the plate."""
    angle = math.atan(roof_slope(h, p))
    apex = h.wall_h + h.roof_h
    front = -(h.d / 2 + p.eave)
    boards = []
    for direction in (1, -1):
        ux, uz = direction * math.cos(angle), math.sin(angle)
        nx, nz = -uz, ux
        below, beyond, half = 14.0, 9.0, 1.2
        a = (-below * ux, apex - below * uz)
        b = (beyond * ux, apex + beyond * uz)
        corners = [(a[0] + nx * half, a[1] + nz * half), (b[0] + nx * half, b[1] + nz * half),
                   (b[0] - nx * half, b[1] - nz * half), (a[0] - nx * half, a[1] - nz * half)]
        # profile_prism wants a counterclockwise outline in XZ.
        area = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(corners, corners[1:] + corners[:1]))
        if area < 0:
            corners.reverse()
        boards.append(to_trimesh(profile_prism(corners, front, front + 1.6)))
    return boards


def chapel_roof_ornament(h, p):
    """Fish-scale shingles and a rolled ridge, clear of the tower seat and the front verge."""
    x, y = h.w / 2 + p.eave, h.d / 2 + p.eave
    apex = h.wall_h + h.roof_h
    angle = math.atan(roof_slope(h, p))
    c, s = math.cos(angle), math.sin(angle)
    slope_length = math.hypot(x, h.roof_h)
    sides = []
    for sign in (1, -1):
        tiles = fish_scales((0, 0, apex), (0, 1, 0), (sign * c, 0, -s), (sign * s, 0, c),
                            (-y, y), slope_length, width=5.0, course=4.0, t0=.2, t1=1.0)
        keep = solid_box(min(0, sign * (x + 3)), -y + VERGE, h.wall_h,
                         max(0, sign * (x + 3)), y, apex + 5)
        sides.append(trimesh.boolean.intersection(
            [trimesh.boolean.union(tiles, engine="manifold"), keep], engine="manifold"))
    ridge_roll = [(1.5 * math.cos(a), apex - .5 + 1.5 * math.sin(a))
                  for a in (i * math.pi / 4 for i in range(8))]
    sides.append(to_trimesh(profile_prism(ridge_roll, -y + VERGE, y)))
    pad = solid_box(-TOWER_PAD, -TOWER_PAD, h.wall_h, TOWER_PAD, TOWER_PAD, apex + 10)
    return trimesh.boolean.difference(
        [trimesh.boolean.union(sides, engine="manifold"), pad], engine="manifold")


def rose_window(h, p):
    """A small flower of holes through the front gable that glows from inside."""
    front = -(h.d / 2 + p.eave)
    centre = h.wall_h + 11
    holes = [(0, 0, 1.5)] + [(3.4 * math.cos(a), 3.4 * math.sin(a), 1.15)
                              for a in (i * math.pi / 4 for i in range(8))]
    cutters = []
    for dx, dz, r in holes:
        circle = [(dx + r * math.cos(a), centre + dz + r * math.sin(a))
                  for a in (i * math.pi / 8 for i in range(16))]
        cutters.append(to_trimesh(profile_prism(circle, front - 1, front + 8)))
    return cutters


def tower_trim(low, top):
    """Pilasters, window frames, sills and a dentil band, for all four faces."""
    out = TOWER_HALF + PILASTER
    pieces = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (TOWER_HALF - .8), sx * out))
            y0, y1 = sorted((sy * (TOWER_HALF - .8), sy * out))
            pieces.append(solid_box(x0, y0, low, x1, y1, top))
    face = []
    face.append(to_trimesh(profile_prism(arch(0, top - 13.6, 7.4, 12.2, 3.6, 1.4),
                                         -TOWER_HALF - .7, -TOWER_HALF + .5)))
    face.append(solid_box(-4.2, -TOWER_HALF - 1.1, top - 14.6, 4.2, -TOWER_HALF + .5, top - 13.6))
    for i in range(8):
        dx = -7.7 + i * 2.2
        face.append(solid_box(dx - .45, -TOWER_HALF - .6, top - 1.2, dx + .45, -TOWER_HALF + .5, top))
    for quarter in range(4):
        turn = trimesh.transformations.rotation_matrix(quarter * math.pi / 2, [0, 0, 1])
        for part in face:
            turned = part.copy()
            turned.apply_transform(turn)
            pieces.append(turned)
    return pieces


def spire_skin(top, apex):
    """A flared skirt, a steep shingled spire, corner pinnacles and a bead under the star."""
    base = top + CORNICE
    flare = TOWER_HALF + CORNICE
    kick = base + KICK_RISE
    skirt = trimesh.convex.convex_hull(
        [(sx * r, sy * r, z) for r, z in ((flare, base), (KICK_HALF, kick))
         for sx in (-1, 1) for sy in (-1, 1)])
    spire = trimesh.convex.convex_hull(
        [(sx * KICK_HALF, sy * KICK_HALF, kick) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, apex)])
    slant = math.hypot(KICK_HALF, apex - kick)
    down = np.array((0, -KICK_HALF, -(apex - kick))) / slant
    out = np.array((0, -(apex - kick), KICK_HALF)) / slant
    wedge = trimesh.convex.convex_hull(
        [(0, 0, kick - .01), (0, 0, apex + 1)]
        # Slightly wider than a quarter, so neighbouring faces overlap at the hips.
        + [(sx * 31, -30, z) for sx in (-1, 1) for z in (kick - .01, apex + 1)])
    tiles = fish_scales((0, 0, apex), (1, 0, 0), down, out, (-KICK_HALF, KICK_HALF),
                        slant, width=2.8, course=2.2, t0=.15, t1=.7, min_tip=4.0)
    face = trimesh.boolean.intersection(
        [trimesh.boolean.union(tiles, engine="manifold"), wedge], engine="manifold")
    pieces = [skirt, spire]
    for quarter in range(4):
        turned = face.copy()
        turned.apply_transform(trimesh.transformations.rotation_matrix(quarter * math.pi / 2, [0, 0, 1]))
        pieces.append(turned)
    corner = flare - 1.1
    for sx in (-1, 1):
        for sy in (-1, 1):
            pieces.append(trimesh.convex.convex_hull(
                [(sx * corner + dx, sy * corner + dy, base - .2) for dx in (-1.1, 1.1) for dy in (-1.1, 1.1)]
                + [(sx * corner, sy * corner, base + 3.6)]))
    pieces.append(to_trimesh(radial(0, 0, [(apex - .8, .5, .5), (apex + 1.2, 1.9, 1.9),
                                           (apex + 3.0, .5, .5)], 12)))
    return pieces


def make_spire(h, p):
    """Hollow lantern tower with arched windows, a spire and an eight-pointed star.

    Assembled coordinates match the roof. The foot follows the roof slopes, and
    a hollow spigot drops into the ridge opening, so the tower sits without glue."""
    ridge = h.wall_h + h.roof_h
    low = ridge - TOWER_HALF * roof_slope(h, p) - 1
    top = ridge + TOWER_RISE
    flare = TOWER_HALF + CORNICE
    apex = top + CORNICE + SPIRE_RISE
    inner = TOWER_HALF - TOWER_WALL
    tower = solid_box(-TOWER_HALF, -TOWER_HALF, low, TOWER_HALF, TOWER_HALF, top)
    cornice = trimesh.convex.convex_hull(
        [(sx * r, sy * r, z) for r, z in ((TOWER_HALF, top - .01), (flare, top + CORNICE))
         for sx in (-1, 1) for sy in (-1, 1)])
    star_center = apex + 6
    star = to_trimesh(profile_prism(star_profile(star_center, FINIAL_RADIUS, 8, .45), -.9, .9))
    stem = solid_box(-.9, -.9, apex - 3, .9, .9, star_center)
    spigot_half = LIGHT_SHAFT_HALF - SPIGOT_FIT
    spigot_bottom = spigot_floor(h, p)
    spigot = solid_box(-spigot_half, -spigot_half, spigot_bottom, spigot_half, spigot_half, ridge)
    solid = trimesh.boolean.union([tower, cornice, *spire_skin(top, apex), star, stem,
                                   *tower_trim(low, top)],
                                  engine="manifold")

    roof_outer = to_trimesh(gable(-(h.w / 2 + p.eave), -TOWER_HALF - 1, h.wall_h,
                                  h.w / 2 + p.eave, TOWER_HALF + 1, h.roof_h))
    cavity = trimesh.boolean.union([
        solid_box(-inner, -inner, low - 1, inner, inner, top),
        trimesh.convex.convex_hull(
            [(sx * inner, sy * inner, top - .01) for sx in (-1, 1) for sy in (-1, 1)]
            + [(0, 0, apex - 4)]),
    ], engine="manifold")
    windows = []
    for quarter in range(4):
        window = to_trimesh(profile_prism(arch(0, top - 13, 5, 10, 2.5, 1), -TOWER_HALF - 1, -inner + .5))
        window.apply_transform(trimesh.transformations.rotation_matrix(quarter * math.pi / 2, [0, 0, 1]))
        windows.append(window)
    bore = spigot_half - SPIGOT_WALL
    light = solid_box(-bore, -bore, spigot_bottom - 1, bore, bore, ridge + 1)
    spire_part = trimesh.boolean.difference([solid, roof_outer, cavity, *windows], engine="manifold")
    # A solid foot, 2 mm above the ridge, ties the spigot to the tower walls.
    foot = trimesh.boolean.difference(
        [solid_box(-inner - .1, -inner - .1, low - 1, inner + .1, inner + .1, ridge + 2), roof_outer],
        engine="manifold")
    spire_part = trimesh.boolean.difference(
        [trimesh.boolean.union([spire_part, foot, spigot], engine="manifold"), light], engine="manifold")
    if star_center + FINIAL_RADIUS - ridge > h.spire_h + 1e-6:
        raise ValueError("Spire is taller than the house's spire allowance")
    return spire_part


def spigot_floor(h, p):
    """Bottom of the tower's spigot: below the roof shell at the opening's sides."""
    shell_side = (h.wall_h + h.roof_h - LIGHT_SHAFT_HALF * roof_slope(h, p)
                  - ROOF_SHELL * math.hypot(1, roof_slope(h, p)))
    return shell_side - SPIGOT_DEPTH


def orient_spire(spire):
    mesh = spire.copy()
    mesh.apply_translation(-mesh.bounds[0])
    return mesh


def orient_house_roof(roof, roof_shape):
    mesh = roof.copy()
    angle = math.pi / 2 if roof_shape == "gable" else math.pi
    mesh.apply_transform(trimesh.transformations.rotation_matrix(angle, [1, 0, 0]))
    mesh.apply_translation(-mesh.bounds[0])
    return mesh


def export_prototype(h,p,out):
    out.mkdir(parents=True,exist_ok=True)
    body,roof = make_prototype(h,p)
    body_file = house_body_filename(h.id,h.body_filament)
    body.export(out/body_file)
    # Keep assembled coordinates in COMPAS; STL roof is placed on a gable end.
    print_roof = orient_house_roof(roof, h.roof)
    print_roof.export(out/"roof-gable-end-down.stl")
    export_lamp(out/"led-street-lamp")
    compas.json_dump({"body":from_trimesh(body),"roof":from_trimesh(roof)},out/"assembly.compas.json")
    info = {"house_id":h.id,"parameters":asdict(p),"house":asdict(h),
            "filaments":FILAMENTS,
            "print_parts":[part_record(f"house-{h.id:02}-body",h.body_filament,file=body_file),
                           part_record(f"house-{h.id:02}-roof",h.roof_filament,file="roof-gable-end-down.stl")],
            "roof_shell_mm":ROOF_SHELL, "roof_cavity":"open underside",
            "collar_clearance_per_side_mm":.35,"collar_engagement_mm":p.collar,
            "reserved_gift_cavity_mm":h.cavity(p),
            "front_diffuser_cut_mm":[h.w-2*(p.wall+p.diffuser_allowance),24],
            "side_diffuser_cut_mm":[side_window(h,p)[1]+2,20],
            "star_diffuser_cut_mm":[16,16] if star_window(h,p) else None,
            "diffuser_placement":f"Inside front wall, bottom z={h.window_center_z-12:g} mm; tape clear of the shaped apertures.",
            "led_port_mm":[20,5],
            "floor_lift_mm":h.tray_height,
            "led_pickup_bounds_mm":[list(port) for port in light_ports(h,p)],
            "body_extents_mm":body.extents.tolist(),"roof_print_extents_mm":print_roof.extents.tolist(),
            "checks":{"watertight":True,"positive_volume":True,"single_component_each":True,"seated_intersection_mm3":0},
            "status":"TEST PRINT ONLY: slice/inspect bridges, collar supports and adhesion; physical fit and optics unverified."}
    (out/"prototype.json").write_text(json.dumps(info,indent=2)+"\n")
    (out/"body.stl").unlink(missing_ok=True)
    return body,roof,info


def export_house_roofs(layout_path, output):
    """Write one print-oriented STL per roof in the saved village layout."""
    layout = json.loads(layout_path.read_text())
    parameters = Parameters(**layout["parameters"])
    output.mkdir(parents=True, exist_ok=True)
    for values in layout["houses"]:
        house = House(**values)
        roof = make_hollow_roof(house, parameters, fit=.35)
        orient_house_roof(roof, house.roof).export(output / f"house-{house.id:02}-roof.stl")
        if house.spire_h:
            orient_spire(make_spire(house, parameters)).export(output / f"house-{house.id:02}-spire.stl")


if __name__ == "__main__":
    export_house_roofs(Path("outputs/clusters/layout.json"), Path("outputs/house-roofs"))
