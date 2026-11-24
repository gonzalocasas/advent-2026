"""One hollow proof-of-concept house; mechanical/optical fit requires a test print."""
from dataclasses import asdict
import json
import math

import compas
import trimesh

from .geometry import box, gable, to_trimesh, from_trimesh
from .facade import hollow_body, light_ports, side_window, star_window
from .lamp import export_lamp
from .materials import FILAMENTS, part_record


def solid_box(*bounds):
    return to_trimesh(box(*bounds))


def make_prototype(h,p,fit=0.35):
    if h.roof != "gable":
        raise ValueError("The first mechanical prototype requires a gable roof")
    return make_house_parts(h, p, fit)


def make_house_parts(h, p, fit=0.35):
    if fit <= 0 or fit >= 1:
        raise ValueError("Prototype collar clearance must be between 0 and 1 mm per side")
    w,d,z,t = h.w,h.d,h.wall_h,p.wall
    body = hollow_body(h,p)
    # Solid CAD roof: slicer infill controls weight. Flat underside and an open collar.
    roof_base = (-w/2-p.eave, -d/2-p.eave, z, w/2+p.eave, d/2+p.eave)
    if h.roof == "gable":
        roof = to_trimesh(gable(*roof_base, h.roof_h))
    elif h.roof == "flat":
        roof = solid_box(*roof_base, z+h.roof_h)
    else:
        raise ValueError(f"Unknown roof shape: {h.roof}")
    cw,cd = w-2*t-2*fit,d-2*t-2*fit
    collar = trimesh.boolean.difference([
        solid_box(-cw/2,-cd/2,z-p.collar,cw/2,cd/2,z+.5),
        solid_box(-cw/2+1.2,-cd/2+1.2,z-p.collar-1,cw/2-1.2,cd/2-1.2,z+1)
    ],engine="manifold")
    roof = trimesh.boolean.union([roof,collar],engine="manifold")
    for name,mesh in (("body",body),("roof",roof)):
        if not mesh.is_watertight or not mesh.is_volume or len(mesh.split()) != 1:
            raise ValueError(f"{name}: not a single closed, consistently oriented volume")
        if max(mesh.extents) > 180:
            raise ValueError(f"{name}: exceeds A1 mini nominal build volume")
    intersection = trimesh.boolean.intersection([body,roof],engine="manifold")
    if len(intersection.faces) and min(intersection.extents)>1e-6 and abs(intersection.volume) > 1e-4:
        raise ValueError("Seated body and roof interfere")
    return body,roof


def orient_house_roof(roof, roof_shape):
    mesh = roof.copy()
    angle = math.pi / 2 if roof_shape == "gable" else math.pi
    mesh.apply_transform(trimesh.transformations.rotation_matrix(angle, [1, 0, 0]))
    mesh.apply_translation(-mesh.bounds[0])
    return mesh


def export_prototype(h,p,out):
    out.mkdir(parents=True,exist_ok=True)
    body,roof = make_prototype(h,p)
    body.export(out/"body.stl")
    # Keep assembled coordinates in COMPAS; STL roof is placed on a gable end.
    print_roof = orient_house_roof(roof, h.roof)
    print_roof.export(out/"roof-gable-end-down.stl")
    export_lamp(out/"led-street-lamp")
    compas.json_dump({"body":from_trimesh(body),"roof":from_trimesh(roof)},out/"assembly.compas.json")
    info = {"house_id":h.id,"parameters":asdict(p),"house":asdict(h),
            "filaments":FILAMENTS,
            "print_parts":[part_record(f"house-{h.id:02}-body",h.body_filament,file="body.stl"),
                           part_record(f"house-{h.id:02}-roof",h.roof_filament,file="roof-gable-end-down.stl")],
            "collar_clearance_per_side_mm":.35,"collar_engagement_mm":p.collar,
            "reserved_gift_cavity_mm":h.cavity(p),
            "front_diffuser_cut_mm":[h.w-2*(p.wall+p.diffuser_allowance),24],
            "side_diffuser_cut_mm":[side_window(h,p)[1]+2,20],
            "star_diffuser_cut_mm":[16,16] if star_window(h,p) else None,
            "diffuser_placement":f"Inside front wall, bottom z={h.window_center_z-12:g} mm; tape clear of the shaped apertures.",
            "led_port_mm":[20,5],
            "led_pickup_bounds_mm":[list(port) for port in light_ports(h,p)],
            "body_extents_mm":body.extents.tolist(),"roof_print_extents_mm":print_roof.extents.tolist(),
            "checks":{"watertight":True,"positive_volume":True,"single_component_each":True,"seated_intersection_mm3":0},
            "status":"TEST PRINT ONLY: slice/inspect bridges, collar supports and adhesion; physical fit and optics unverified."}
    (out/"prototype.json").write_text(json.dumps(info,indent=2)+"\n")
    return body,roof,info
