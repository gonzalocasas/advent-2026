from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

import compas
import trimesh

from study.model import (FRONT_GROUPS, REAR_GROUPS, Parameters, fence_bounds, fence_runs,
                         make_layout, rear_terrace, reveal_order, serialize,
                         square_bounds, validate)
from study.geometry import fence_mesh, parts, terrace_mesh, to_trimesh
from study.prototype import make_house_parts, make_prototype, export_prototype, solid_box
from study.viewer import MM_PER_VIEW_UNIT, light_state, create_app
from study.facade import hollow_body, light_ports, side_window, star_window
from study.lamp import make_lamp
from study.materials import BEIGE, IVORY_WHITE, OCHRE_YELLOW, WHITE_OAK
from study.stall import make_stall
from study.paving import HOLE_BOTTOM, HOLE_FLOOR, HOLE_TOP, PLANTER_TOP, make_paving, planter_center


class SpatialChecks(unittest.TestCase):
    def setUp(self):
        self.p=Parameters()
        self.items=make_layout(self.p)

    def test_variants_stable_ids_and_fit(self):
        coordinates=[]
        for name in ("street","clusters","terraces"):
            items=make_layout(self.p,name)
            validate(items,self.p)
            self.assertEqual(items,make_layout(self.p,name))
            self.assertEqual([h.id for h in items],list(range(1,25)))
            for h in items:
                self.assertTrue(all(c>=g+2 for c,g in zip(h.cavity(self.p),self.p.gift)))
            coordinates.append([(h.x,h.y) for h in items])
        self.assertNotEqual(coordinates[0],coordinates[1])
        self.assertNotEqual(coordinates[1],coordinates[2])

    def test_purchased_boards_and_rear_roof_support(self):
        from study.construction import boards
        p=self.p
        stock=boards(p)
        self.assertEqual((p.width,p.depth,p.rear_rise),(1097,291,9))
        lower=[b for b in stock if b['origin'][2]==p.base_height-9]
        self.assertEqual(sum(b['size'][0]*b['size'][1] for b in lower),p.width*p.depth)
        self.assertEqual(rear_terrace(self.items,p)['deck_start_y'],194)
        for h in self.items:
            if h.band=='row-2':
                self.assertGreaterEqual(h.bounds(p)[1],194)
                self.assertLessEqual(h.bounds(p)[3],291-p.setback)
        pieces=[b for b in stock if b['stock']==5]
        self.assertEqual(sum(max(b['size'][:2]) for b in pieces),970)
        crosspieces=[b for b in pieces if b.get('role')=='crosspiece']
        self.assertEqual([(b['name'],b['origin'],b['size']) for b in crosspieces],[
            ('B5c',[0,0,6],[97,291,9]), ('B5d',[951.5,0,6],[97,291,9]),
        ])

    def test_invalid_count_and_ids(self):
        for items in (self.items[:-1], [replace(self.items[0],id=2)]+self.items[1:]):
            with self.assertRaisesRegex(ValueError,"24 unique"): validate(items,self.p)

    def test_eaves_outside_with_body_inside(self):
        h=self.items[0]
        altered=[replace(h,x=self.p.setback+h.w/2)]+self.items[1:]
        with self.assertRaisesRegex(ValueError,"roof crosses"): validate(altered,self.p)

    def test_roof_gap_not_just_body_gap(self):
        a=self.items[0]; b=self.items[1]
        b=replace(b,x=a.x+(a.w+b.w)/2+self.p.gap,y=a.y)
        with self.assertRaisesRegex(ValueError,"roof envelopes"):
            validate([a,b]+self.items[2:],self.p)

    def test_lift_clearance_rejected(self):
        with self.assertRaisesRegex(ValueError,"lifting"):
            validate(self.items,replace(self.p,height=170))

    def test_too_shallow_and_too_narrow(self):
        for p in (replace(self.p,depth=180),replace(self.p,width=700)):
            with self.assertRaises(ValueError): make_layout(p)
        with self.assertRaises(ValueError): make_layout(self.p,rows=1)

    def test_bad_parameters(self):
        for p in (replace(self.p,depth=float("nan")),replace(self.p,wall=-1),replace(self.p,lift=2)):
            with self.assertRaises(ValueError): make_layout(p)

    def test_gift_too_big(self):
        with self.assertRaisesRegex(ValueError,"gift"):
            validate(self.items,replace(self.p,gift=(60,60,70)))

    def test_day_order_independent_of_ids(self):
        order=list(reversed(range(1,25)))
        data=serialize(self.items,self.p,"clusters",order)
        self.assertEqual(data["day_order"],order)
        self.assertEqual(data["houses"][0]["id"],1)
        self.assertEqual(light_state(24,1,order),"today")
        self.assertEqual(light_state(24,12,order),"past")
        self.assertEqual(light_state(1,12,order),"future")
        self.assertTrue(all(light_state(i,0,order)=="future" for i in order))
        self.assertEqual(light_state(1,24,order),"today")
        with self.assertRaises(ValueError): validate(self.items,self.p,[1]*24)

    def test_square_paving_print_carries_the_square_props(self):
        data = serialize(self.items, self.p, "clusters")
        parts = {part["part_id"]: part for part in data["print_parts"]}
        self.assertEqual(parts["public-square-paving"]["filament_id"], IVORY_WHITE)
        px0, py0, px1, py1 = data["public_square_paving_mm"]
        sx0, sy0, sx1, sy1 = data["public_square_bounds_mm"]
        self.assertTrue(sx0 < px0 < px1 < sx1 and sy0 < py0 < py1 < sy1)
        tile = make_paving(data["public_square_paving_mm"])
        self.assertTrue(tile.is_volume)
        self.assertEqual(len(tile.split()), 1)
        self.assertAlmostEqual(tile.extents[2], PLANTER_TOP)
        # The planter hole tapers from HOLE_TOP down to HOLE_BOTTOM above a solid floor.
        px, py = planter_center(data["public_square_paving_mm"])
        radius = ((tile.vertices[:, 0]-px)**2+(tile.vertices[:, 1]-py)**2)**.5
        hole = tile.vertices[radius < HOLE_TOP/2+.3]
        self.assertAlmostEqual(hole[:, 2].min(), HOLE_FLOOR, places=4)
        self.assertAlmostEqual(2*radius[radius < HOLE_TOP/2+.3][hole[:, 2] > PLANTER_TOP-.01].mean(), HOLE_TOP, places=2)
        self.assertAlmostEqual(2*radius[radius < HOLE_TOP/2+.3][hole[:, 2] < HOLE_FLOOR+.01].mean(), HOLE_BOTTOM, places=2)
        self.assertLessEqual(max(tile.extents[:2]), 170)  # A1 mini bed less its 5 mm margins
        # The stall and both square lamps stand wholly on the tile, not across its edge.
        x, y = data["market_stall_xy_mm"]
        stall = make_stall()["body"].bounds
        lamp = make_lamp()["post"].bounds
        footprints = [(x, y, stall), (sx0+12, 28, lamp), (sx1-12, 28, lamp)]
        for cx, cy, bounds in footprints:
            self.assertGreater(cx + bounds[0, 0], px0)
            self.assertLess(cx + bounds[1, 0], px1)
            self.assertGreater(cy + bounds[0, 1], py0)
            self.assertLess(cy + bounds[1, 1], py1)

    def test_cluster_filaments_and_stall(self):
        data = serialize(self.items, self.p, "clusters")
        parts = {part["part_id"]: part for part in data["print_parts"]}
        body_ids = {h["id"] for h in data["houses"] if h["body_filament"] == BEIGE}
        self.assertEqual(body_ids, {6, 9, 17, 23})
        for front, rear in zip(FRONT_GROUPS, REAR_GROUPS, strict=True):
            self.assertEqual(len(body_ids.intersection(front + rear)), 1)
        self.assertEqual(parts["house-01-body"]["filament_id"], WHITE_OAK)
        self.assertTrue(all(h["roof_filament"] == IVORY_WHITE for h in data["houses"]))
        self.assertEqual(parts["market-stall-body"]["filament_id"], OCHRE_YELLOW)
        self.assertEqual(parts["market-stall-roof"]["filament_id"], IVORY_WHITE)
        self.assertIsNone(parts["street-lamp-diffuser"]["filament_id"])
        x, y = data["market_stall_xy_mm"]
        x0, y0, x1, y1 = data["public_square_bounds_mm"]
        body, roof = make_stall().values()
        for mesh in (body, roof):
            self.assertTrue(mesh.is_volume)
            self.assertEqual(len(mesh.split()), 1)
            self.assertGreater(x + mesh.bounds[0, 0], x0)
            self.assertLess(x + mesh.bounds[1, 0], x1)
            self.assertGreater(y + mesh.bounds[0, 1], y0)
            self.assertLess(y + mesh.bounds[1, 1], y1)

    def test_default_reveals_match_the_build_schedule(self):
        order=serialize(self.items,self.p,"clusters")["day_order"]
        self.assertEqual(order[:2],[9,19])
        self.assertEqual(order[15],1)
        self.assertEqual(sorted(order),list(range(1,25)))
        self.assertEqual(order,reveal_order())
        self.assertNotEqual(order,reveal_order(52))

    def test_seeded_reveals_visit_each_cluster_before_repeating(self):
        order=reveal_order(2026)
        membership={house_id:index for index,(front,rear) in enumerate(zip(FRONT_GROUPS,REAR_GROUPS))
                    for house_id in front+rear}
        clusters=[membership[house_id] for house_id in order]
        self.assertEqual(sorted(order),list(range(1,25)))
        for i in range(0,24,4):
            self.assertEqual(set(clusters[i:i+4]),{0,1,2,3})
        self.assertTrue(all(a!=b for a,b in zip(clusters,clusters[1:])))

    def test_terrace_support_and_clearance(self):
        p=self.p
        terrace=rear_terrace(self.items,p)
        mesh=to_trimesh(terrace_mesh(self.items,p))
        self.assertTrue(mesh.is_volume)
        self.assertEqual(mesh.bounds[1,2],p.base_height+p.rear_rise)
        for h in (h for h in self.items if h.band=="row-1"):
            self.assertLess(h.bounds(p)[3],terrace["slope_start_y"])
        for h in (h for h in self.items if h.band=="row-2"):
            self.assertGreater(h.bounds(p)[1],terrace["deck_start_y"])
            body,_,windows=parts(h,p)
            self.assertEqual(to_trimesh(body).bounds[0,2],mesh.bounds[1,2])
            self.assertAlmostEqual(to_trimesh(windows[0]).centroid[2],h.body_z(p)+h.window_center_z)
        flat=replace(p,rear_rise=0)
        validate(make_layout(flat),replace(flat,height=235))
        with self.assertRaisesRegex(ValueError,"lifting/headroom"):
            validate(self.items,replace(p,height=235))

    def test_fence_wraps_three_edges_and_follows_the_rear_step(self):
        p=self.p
        runs=fence_runs(self.items,p,"clusters")
        step=rear_terrace(self.items,p)["deck_start_y"]
        self.assertEqual(len(runs),6)
        for x,front,back in ((3,runs[2],runs[3]),(p.width-3,runs[4],runs[5])):
            self.assertEqual(front["start"],[x,3,p.base_height])
            self.assertEqual(front["end"],[x,step,p.base_height])
            self.assertEqual(back["start"],[x,step,p.base_height+p.rear_rise])
            self.assertEqual(back["end"],[x,p.depth-3,p.base_height+p.rear_rise])
        for run in runs:
            left,front,right,back=fence_bounds(run)
            self.assertTrue(0<=left<right<=p.width and 0<=front<back<=p.depth)
            self.assertAlmostEqual(min(fence_mesh(run).vertices_attribute("z")),run["start"][2])
            for h in self.items:
                x0,y0,x1,y1=h.bounds(p)
                self.assertFalse(left<x1 and right>x0 and front<y1 and back>y0)

    def test_public_square_clear_with_all_24_houses(self):
        p=self.p
        x0,y0,x1,y1=square_bounds(self.items,p)
        self.assertGreater(x1-x0,140)
        self.assertEqual(y0,0)
        self.assertEqual(sum(h.band=="row-1" for h in self.items),11)
        self.assertEqual(sum(h.band=="row-2" for h in self.items),13)
        for h in self.items:
            left,front,right,back=h.bounds(p)
            self.assertFalse(left<x1 and right>x0 and front<y1 and back>y0)
        west,east,*sides=fence_runs(self.items,p,"clusters")
        self.assertEqual(west["end"][:2],[x0,3])
        self.assertEqual(east["start"][:2],[x1,3])
        self.assertTrue(all(run["start"][0]==run["end"][0] for run in sides))


    def test_facade_families_remain_single_watertight_bodies(self):
        p=self.p
        for h in self.items[:4]:
            body=hollow_body(h,p)
            self.assertTrue(body.is_volume)
            self.assertEqual(len(body.split()),1)
            self.assertAlmostEqual(body.extents[1],h.d)


class MechanicalChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=Parameters(); cls.h=make_layout(cls.p)[0]
        cls.body,cls.roof=make_prototype(cls.h,cls.p)

    def test_meshes_single_watertight_and_print_envelope(self):
        for mesh in (self.body,self.roof):
            self.assertTrue(mesh.is_watertight)
            self.assertTrue(mesh.is_volume)
            self.assertEqual(len(mesh.split()),1)
            self.assertLess(max(mesh.extents),180)

    def test_gift_has_no_solid_intersection(self):
        p,h=self.p,self.h
        from study.model import front_light_depth
        y=-h.d/2+p.wall+front_light_depth(h,p)+2
        z=p.floor+h.tray_height+.1
        gift=solid_box(-25,y,z,25,y+50,z+60)
        for solid in (self.body,self.roof):
            intersection=trimesh.boolean.intersection([gift,solid],engine="manifold")
            self.assertEqual(len(intersection.faces),0)

    def test_roof_lift_path_clear(self):
        for dz in (0,1,3,6,12):
            lifted=self.roof.copy(); lifted.apply_translation([0,0,dz])
            intersection=trimesh.boolean.intersection([self.body,lifted],engine="manifold")
            if len(intersection.faces):
                # At z=0 the roof intentionally rests on the wall: a zero-thickness
                # contact surface may survive the boolean, but no solid may overlap.
                self.assertAlmostEqual(min(intersection.extents),0,places=6)
                self.assertEqual(dz,0)

    def test_both_roof_shapes_have_an_open_cavity_and_closed_top(self):
        p = self.p
        flat = next(h for h in make_layout(p) if h.roof == "flat")
        _, flat_roof = make_house_parts(flat, p)
        for house, roof in ((self.h, self.roof), (flat, flat_roof)):
            z = house.wall_h
            ceiling = z + house.roof_h
            opening = solid_box(-1, -1, z - p.collar - 1, 1, 1, z + 2)
            cap = solid_box(-.25, -.25, ceiling - .5, .25, .25, ceiling)
            self.assertEqual(len(trimesh.boolean.intersection([roof, opening], engine="manifold").faces), 0)
            self.assertGreater(trimesh.boolean.intersection([roof, cap], engine="manifold").volume, .1)

    def test_real_window_and_light_port(self):
        h,p=self.h,self.p
        x0,y0,x1,y1=next(light_ports(h,p))
        probes=[solid_box(-h.w*.2-4,-h.d/2-.1,31,-h.w*.2+4,-h.d/2+p.wall+.1,40),
                solid_box(x0+.2,y0+.2,h.tray_height-.1,x1-.2,y1-.2,h.tray_height+p.floor+.1)]
        for probe in probes:
            self.assertEqual(len(trimesh.boolean.intersection([probe,self.body],engine="manifold").faces),0)
        crown_corner=solid_box(-h.w*.2+3.6,-h.d/2+.45,44.5,
                               -h.w*.2+4.2,-h.d/2+p.wall-.1,45)
        self.assertGreater(trimesh.boolean.intersection([crown_corner,self.body],engine="manifold").volume,0)
        door_back=solid_box(-2,-h.d/2+.7,8,2,-h.d/2+p.wall-.1,12)
        self.assertAlmostEqual(trimesh.boolean.intersection([door_back,self.body],engine="manifold").volume,
                               door_back.volume,places=4)

    def test_export_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)
            export_prototype(self.h,self.p,out)
            for path in out.glob("*.stl"):
                mesh=trimesh.load_mesh(path)
                self.assertTrue(mesh.is_watertight)
                self.assertLess(max(mesh.extents),180)
                self.assertAlmostEqual(mesh.bounds[0,2],0,places=4)
            assembly=compas.json_load(out/"assembly.compas.json")
            self.assertEqual(set(assembly),{"body","roof"})
            self.assertTrue(assembly["body"].is_closed())

    def test_side_windows_and_floor_pickups_open_into_the_house(self):
        p,h=self.p,self.h
        y,_,z=side_window(h,p)
        for direction in (-1,1):
            inside=direction*(h.w/2-p.wall-.15)
            outside=direction*(h.w/2+.1)
            x0,x1=sorted((inside,outside))
            aperture=solid_box(x0,y-5,z-7,x1,y+5,z+2)
            self.assertEqual(len(trimesh.boolean.intersection([self.body,aperture],
                                                              engine="manifold").faces),0)
            gift_edge=h.w/2-p.wall-p.side_light_channel
            x0,x1=sorted((direction*(gift_edge+.15),direction*(gift_edge+1)))
            baffle=solid_box(x0,y-4,z-6,x1,y+4,z+2)
            self.assertEqual(len(trimesh.boolean.intersection([self.body,baffle],engine="manifold").faces),0)
        ports=list(light_ports(h,p))
        self.assertEqual(len(ports),3)
        for x0,y0,x1,y1 in ports:
            probe=solid_box(x0+.15,y0+.15,h.tray_height-.1,x1-.15,y1-.15,h.tray_height+p.floor+.1)
            self.assertEqual(len(trimesh.boolean.intersection([self.body,probe],
                                                              engine="manifold").faces),0)

    def test_star_opens_through_wall_and_retains_concave_notches(self):
        h,p=self.h,self.p
        z,_=star_window(h,p)
        front=-h.d/2
        opening=solid_box(-1,front-.1,z-1,1,front+p.wall+.1,z+1)
        self.assertEqual(len(trimesh.boolean.intersection([self.body,opening],
                                                           engine="manifold").faces),0)
        notch=solid_box(5.5,front+.6,z-.2,6,front+p.wall-.1,z+.2)
        self.assertAlmostEqual(trimesh.boolean.intersection([self.body,notch],
                                   engine="manifold").volume,notch.volume,places=4)

    def test_led_lamp_has_open_wire_path_and_clear_assembly(self):
        from itertools import combinations
        pieces=make_lamp()
        for first,second in combinations(pieces.values(),2):
            overlap=trimesh.boolean.intersection([first,second],engine="manifold")
            if len(overlap.faces):
                self.assertLess(min(overlap.extents),1e-5)
        wire=solid_box(-.5,-.5,-.1,.5,.5,24.1)
        self.assertEqual(len(trimesh.boolean.intersection([pieces["post"],wire],
                                                          engine="manifold").faces),0)


class ViewerChecks(unittest.TestCase):
    def test_build_and_callbacks_use_installed_api(self):
        p=Parameters()
        app=create_app(make_layout(p),p)
        # Registered callbacks exercise actual COMPAS serialization, not mocked methods.
        callbacks=list(app.inbox.buttons.values())
        base_boards=list(app.inbox.geometry_registry.values())[:4]
        self.assertAlmostEqual(max(max(b.vertices_attribute("x")) for b in base_boards),p.width/MM_PER_VIEW_UNIT)
        # The bundled Three.js perspective camera clips depth outside [0.1, 1000].
        # Check the whole shelf in the opening view and both camera presets.
        def check_camera():
            forward=app.camera_target-app.camera_position
            forward.unitize()
            for x in (0,p.width):
                for y in (0,p.depth):
                    for z in (0,p.height):
                        point=compas.geometry.Point(x/MM_PER_VIEW_UNIT,y/MM_PER_VIEW_UNIT,z/MM_PER_VIEW_UNIT)
                        depth=(point-app.camera_position).dot(forward)
                        self.assertGreater(depth,.1)
                        self.assertLess(depth,1000)
        check_camera()
        # Slider, Explode checkbox, six views, four light controls and Blender.
        self.assertEqual(len(callbacks),13)
        for day in (0,1,12,24):
            callbacks[0](day)
        snapshots=lambda:{key:min(mesh.vertices_attribute("z"))
                          for key,mesh in app.inbox.geometry_registry.items()}
        seated=snapshots()

        def settle():
            for _ in range(60):
                app.loop(None)

        callbacks[1](True)  # Explode: animated over the next loop ticks.
        app.loop(None)
        partway=snapshots()
        settle()
        raised=snapshots()
        moved=[key for key,z in seated.items() if raised[key]>z+.01]
        # 24 bodies, 24 roofs, 72 window panes, house boards, LEDs, base board parts and lid.
        self.assertGreaterEqual(len(moved),24*5+3)
        self.assertTrue(any(seated[k]<partway[k]<raised[k]-.01 for k in moved))
        check_camera()
        settle()
        self.assertEqual(snapshots(),raised)
        callbacks[1](False)
        settle()
        for key,z in snapshots().items():
            self.assertAlmostEqual(z,seated[key])
        for i in range(2,7):
            callbacks[i]()
            if i in (2,3):  # Whole-village views; the others are close-ups.
                check_camera()
        callbacks[7]()  # Wiring underneath.
        self.assertLess(app.camera_position.z,0)
        check_camera()


if __name__ == "__main__": unittest.main()
