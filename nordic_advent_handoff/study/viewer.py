"""COMPAS ThreeJS 2.0.0, using its bundled TypeScript frontend."""
from pathlib import Path
from uuid import uuid4

from compas.colors import Color
from compas.geometry import Point, Scale
from compas_threejs.viewer import App
from compas_threejs.materials import Material
from compas_threejs.ui import Button, Slider
from fastapi.responses import HTMLResponse, PlainTextResponse, Response

from .geometry import box,fence_mesh,parts,terrace_mesh
from .model import fence_runs,reveal_order,square_bounds,validate
from .facade import detailed_parts
from .materials import preview_color
from .scenery import LANTERN_GLOW, batch, scenery
from .render_jobs import install_render_routes


# The bundled frontend clips at 1000 world units and exposes no clip-plane setting.
# Use 100 mm per viewer unit, leaving all fabrication geometry in millimetres.
MM_PER_VIEW_UNIT = 100


def light_state(house_id,day,order):
    assigned = order.index(house_id)+1
    return "future" if assigned > day else "today" if assigned == day else "past"


def install_viewer_page(app):
    """Keep the bundled viewer while isolating scenes across process restarts."""
    generation = uuid4().hex
    frontend = Path(__file__).with_name("reload_scene.js").read_text()
    render_panel = Path(__file__).with_name("render_panel.js").read_text()
    from compas_threejs.viewer import server

    index = (Path(server.__file__).with_name("frontend") / "index.html").read_text()
    head = ('<meta name="village-scene" content="' + generation + '">\n'
            '<script defer src="/reload-scene.js"></script>\n'
            '<script defer src="/render-panel.js"></script>\n'
            '<style>'
            '#village-render{position:fixed;right:16px;bottom:16px;z-index:20;'
            'max-width:calc(100vw - 32px);background:#202830;color:#fbf5eb;'
            'padding:12px;border:1px solid #59626a;border-radius:9px;'
            'font:13px system-ui;box-sizing:border-box}'
            '#village-render [role=status]{display:block}'
            '#village-render [role=status]:empty{display:none}'
            '#village-render nav{display:flex;gap:10px;flex-wrap:wrap}'
            '#village-render a{color:#f1e1c7;margin-top:7px}'
            '</style>')
    html = index.replace("</head>", head + "\n</head>", 1)
    panel=('<aside id="village-render" aria-label="Blender rendering" hidden>'
           '<span role="status"></span><nav aria-label="Rendered views"></nav></aside>')
    html=html.replace("</body>",panel+"\n</body>",1)
    no_cache = {"Cache-Control": "no-store"}

    app.add_route("/", lambda: HTMLResponse(html,headers=no_cache))
    app.add_route("/scene-generation", lambda: PlainTextResponse(generation,headers=no_cache))
    app.add_route("/reload-scene.js",
                  lambda: Response(frontend,media_type="text/javascript",headers=no_cache))
    app.add_route("/render-panel.js",
                  lambda: Response(render_panel,media_type="text/javascript",headers=no_cache))


def create_app(layouts,p,day_order=None,port=9001,render_output=None):
    order = reveal_order() if day_order is None else list(day_order)
    for items in layouts.values(): validate(items,p,order)
    app=App(host="127.0.0.1",websocket_port=port)
    install_viewer_page(app)
    selection=("clusters" if "clusters" in layouts else next(iter(layouts)),12)
    render_output=render_output or Path(__file__).resolve().parents[1]/"outputs"/"renders"
    render_scene=install_render_routes(app,layouts,p,order,lambda:selection,render_output)
    app.background_color=Color.from_hex("#293643")
    app.world_axis=False
    app.show_edges=False
    scale = Scale.from_factors([1/MM_PER_VIEW_UNIT]*3)

    def add_mesh(mesh,material):
        mesh.transform(scale)
        material.flat_shading = True
        app.add_geometry(mesh,material=material)

    def set_camera(position,target):
        app.set_view(Point(*(v/MM_PER_VIEW_UNIT for v in position)),
                     Point(*(v/MM_PER_VIEW_UNIT for v in target)))

    add_mesh(box(0,0,0,p.width,p.depth,p.base_height),Material(color=Color.from_hex("#f4f3ed")))
    groups={}; lights=[]
    for name,items in layouts.items():
        groups[name]=[]
        detailed = name == "clusters"
        terrace = terrace_mesh(items,p)
        if terrace is not None:
            add_mesh(terrace,Material(color=Color.from_hex("#f4f3ed")))
            groups[name].append(terrace)
        for run in fence_runs(items,p,name):
            fence=fence_mesh(run,p)
            add_mesh(fence,Material(color=Color.from_hex("#d9c29e")))
            groups[name].append(fence)
        for h in items:
            body,roof,windows=detailed_parts(h,p) if detailed else parts(h,p)
            for mesh,filament in ((body,h.body_filament),(roof,h.roof_filament)):
                color=preview_color(filament)
                add_mesh(mesh,Material(color=Color.from_hex(color)))
                groups[name].append(mesh)
            for mesh in windows:
                mat=Material(color=Color.from_hex("#302c27"))
                add_mesh(mesh,mat)
                groups[name].append(mesh); lights.append((h.id,mat))
        if detailed:
            for mesh,color in batch(scenery(items,p)):
                tone=Color.from_hex(color)
                material=Material(color=tone)
                if color==LANTERN_GLOW:
                    material.emissive=tone
                    material.emissive_intensity=.8
                add_mesh(mesh,material)
                groups[name].append(mesh)
    def select(name):
        nonlocal selection
        selection=(name,selection[1])
        for group,meshes in groups.items():
            for mesh in meshes:
                (app.show_geometry if group == name else app.hide_geometry)(mesh)
    def set_day(value):
        nonlocal selection
        day=max(0,min(24,int(float(value))))
        selection=(selection[0],day)
        for house_id,mat in lights:
            state=light_state(house_id,day,order)
            mat.color=Color.from_hex({"future":"#302c27","past":"#d9b36d","today":"#ffe4ad"}[state])
            mat.emissive=Color.from_hex("#ffca78")
            mat.emissive_intensity={"future":0,"past":.25,"today":1.0}[state]
            app.update_material(mat)
    for name in layouts:
        app.add_ui_element(Button(name.title(),action=lambda name=name:select(name)))
    app.add_ui_element(Slider(min=0,max=24,step=1,default_value=12,action=set_day,label="Advent day (0 = house windows dark)"))
    for day in (1,12,24):
        app.add_ui_element(Button(f"December {day}",action=lambda day=day:set_day(day)))
    def front():
        set_camera((p.width/2,-p.width,130),(p.width/2,p.depth/2,90))
    def orbit():
        set_camera((p.width*.55,-p.width*.82,p.width*.48),(p.width/2,p.depth/2,65))
    def close_up():
        square=square_bounds(layouts.get("clusters",[]),p)
        center=(square[0]+square[2])/2 if square else p.width*.5
        set_camera((center+105,-245,160),(center,98,50))
    app.add_ui_element(Button("Shelf eye level",action=front))
    app.add_ui_element(Button("Overview",action=orbit))
    app.add_ui_element(Button("Village close-up",action=close_up))
    app.add_ui_element(Button("Render in Blender",action=render_scene))
    select(selection[0])
    orbit()
    set_day(12)
    return app
