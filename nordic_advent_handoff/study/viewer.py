"""COMPAS ThreeJS 2.0.0, using its bundled TypeScript frontend."""
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from time import monotonic
from uuid import uuid4

from compas.colors import Color
from compas.geometry import Point, Scale, Translation
from compas_threejs.viewer import App
from compas_threejs.materials import Material
from compas_threejs.ui import Button, Slider
from fastapi.responses import HTMLResponse, PlainTextResponse, Response

from .geometry import fence_mesh
from .calendar import scheduled_lighting
from .lighting import clamp, daily_light, finale_light
from .base_station import scene_stations
from .construction import CROSSPIECE_COLOR
from .topside_tray import scene_pixels
from .model import fence_runs,reveal_order,square_bounds,validate
from .facade import detailed_parts
from .materials import preview_color
from .scenery import batch, scenery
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


def mix(a,b,weight):
    return Color(*(left+(right-left)*weight for left,right in zip(a.rgb,b.rgb,strict=True)))


def create_app(houses,p,day_order=None,port=9001,render_output=None):
    order = reveal_order() if day_order is None else list(day_order)
    validate(houses,p,order)
    reveal_days = {number:day for day,number in enumerate(order,1)}
    leftmost = min(house.x for house in houses)
    rightmost = max(house.x for house in houses)
    positions = {house.id:(house.x-leftmost)/(rightmost-leftmost) for house in houses}
    app=App(host="127.0.0.1",websocket_port=port)
    install_viewer_page(app)
    day=0
    render_output=render_output or Path(__file__).resolve().parents[1]/"outputs"/"renders"
    render_scene=install_render_routes(app,{"clusters":houses},p,order,lambda:("clusters",day),render_output)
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

    boards,trays = scene_stations(houses,p)
    for board in boards:
        color=CROSSPIECE_COLOR if board.attributes.get("board_role")=="crosspiece" else "#f4f3ed"
        add_mesh(board,Material(color=Color.from_hex(color)))
    for _,tray in trays:
        add_mesh(tray,Material(color=Color.from_hex("#bba47c")))
    for mesh,color in scene_pixels(houses,p):
        add_mesh(mesh,Material(color=Color.from_hex(color)))
    for run in fence_runs(houses,p,"clusters"):
        add_mesh(fence_mesh(run),Material(color=Color.from_hex("#d9c29e")))
    window_materials=[]
    house_meshes=[]
    roofs=[]
    dark=Color.from_hex("#302c27")
    for house in houses:
        body,roof,panes=detailed_parts(house,p)
        for mesh,filament in ((body,house.body_filament),(roof,house.roof_filament)):
            add_mesh(mesh,Material(color=Color.from_hex(preview_color(filament))))
            house_meshes.append(mesh)
        # Move roofs toward the nearest outer edge so neither row covers the other.
        roof_shift=(0,-110,75) if house.band == "row-1" else (0,90,90)
        roofs.append((roof,roof_shift))
        for pixel,pane in enumerate(panes):
            material=Material(color=dark)
            add_mesh(pane,material)
            window_materials.append((house,pixel,material))
            house_meshes.append(pane)

    for mesh,color in batch(scenery(houses,p)):
        add_mesh(mesh,Material(color=Color.from_hex(color)))

    square=square_bounds(houses,p)
    square_x=(square[0]+square[2])/2 if square else p.width/2
    view_mode="assembled"

    def use_view(mode):
        nonlocal view_mode
        if mode == view_mode:
            return
        with app.outbox.batch():
            if (view_mode == "exploded") != (mode == "exploded"):
                direction=1 if mode == "exploded" else -1
                for roof,offset in roofs:
                    roof.transform(Translation.from_vector([direction*v/MM_PER_VIEW_UNIT for v in offset]))
                    # An absolute mesh snapshot also restores cleanly when a tab reconnects.
                    app.update_geometry(roof)
            if (view_mode == "trays") != (mode == "trays"):
                visibility = app.hide_geometry if mode == "trays" else app.show_geometry
                for mesh in house_meshes:
                    visibility(mesh)
        view_mode=mode

    def front():
        use_view("assembled")
        set_camera((p.width/2,-p.width,130),(p.width/2,p.depth/2,90))

    def overview():
        use_view("assembled")
        set_camera((p.width*.55,-p.width*.82,p.width*.48),(p.width/2,p.depth/2,65))

    def close_up():
        use_view("assembled")
        set_camera((square_x+105,-245,160),(square_x,98,50))

    def explode():
        use_view("exploded")
        set_camera((p.width/2+80,-p.depth*.82,p.width*1.13),(p.width/2,p.depth/2,60))

    def show_trays():
        use_view("trays")
        set_camera((p.width/2,-p.depth*.85,p.width*.8),(p.width/2,p.depth/2,p.base_height))

    def show_underside():
        use_view("trays")
        set_camera((p.width*.56,-p.depth*.55,-p.width*.93),(p.width/2,p.depth/2,p.base_height-9))

    light_lock=Lock()
    lighting="daily"
    live=True
    started=None
    cached={}

    def paint_lights(seconds, force=False):
        with app.outbox.batch():
            for house,pixel,material in window_materials:
                if lighting == "finale":
                    effect=finale_light(positions[house.id],pixel,seconds)
                else:
                    effect=daily_light(day,reveal_days[house.id],house.id,pixel,seconds)
                value=tuple(round(component,3) for component in effect)
                if not force and cached.get(material.guid) == value:
                    continue
                cached[material.guid]=value
                level,*rgb=value
                tone=Color(*rgb)
                material.color=mix(dark,tone,clamp(level))
                material.emissive=tone
                material.emissive_intensity=level
                app.update_material(material)

    def set_day(value):
        nonlocal day,lighting,live,started
        with light_lock:
            day=max(0,min(24,int(float(value))))
            keep_playing=lighting=="daily" and started is not None and day>0
            live=False
            lighting="daily"
            started=monotonic() if keep_playing else None
            paint_lights(0,force=True)

    def play(mode):
        nonlocal lighting,live,started
        with light_lock:
            live=False
            lighting=mode
            started=monotonic() if mode=="finale" or day>0 else None
            paint_lights(0)

    def pause():
        nonlocal live,started
        with light_lock:
            live=False
            started=None

    def paint_calendar():
        nonlocal day,lighting
        day,lighting,elapsed=scheduled_lighting(datetime.now(timezone.utc))
        paint_lights(elapsed)

    def follow_calendar():
        nonlocal live,started
        with light_lock:
            live=True
            started=None
            paint_calendar()

    def tick(_):
        with light_lock:
            if live:
                paint_calendar()
            elif started is not None:
                paint_lights(monotonic()-started)

    app.loop_interval=1/24
    app.loop=tick
    app.add_ui_element(Slider(min=0,max=24,step=1,default_value=0,action=set_day,label="Preview Advent day (0 = dark)"))
    for preset in (1,12,24):
        app.add_ui_element(Button(f"December {preset}",action=lambda preset=preset:set_day(preset)))
    for label,action in (
        ("Shelf eye level",front),("Overview",overview),("Village close-up",close_up),
        ("Explode houses",explode),("Show LED trays",show_trays),
        ("Play daily lights",lambda:play("daily")),("Pause lights",pause),
        ("Christmas finale",lambda:play("finale")),("Render in Blender",render_scene),
        ("Live calendar",follow_calendar),
        ("Base underside",show_underside),
    ):
        app.add_ui_element(Button(label,action=action))
    overview()
    follow_calendar()
    return app
