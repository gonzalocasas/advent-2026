"""One hollow proof-of-concept house; mechanical/optical fit requires a test print."""
from dataclasses import asdict
import json
import math
from pathlib import Path

import compas
import trimesh

from .geometry import box, gable, to_trimesh, from_trimesh
from .facade import hollow_body, light_ports, side_window, star_window
from .lamp import export_lamp
from .materials import FILAMENTS, house_body_filename, part_record
from .model import House, Parameters

ROOF_SHELL = 1.6
COLLAR_WALL = 1.2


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
    blank = trimesh.boolean.union([outer, collar_blank], engine="manifold")
    return trimesh.boolean.difference([blank, cavity], engine="manifold")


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


if __name__ == "__main__":
    export_house_roofs(Path("outputs/clusters/layout.json"), Path("outputs/house-roofs"))
