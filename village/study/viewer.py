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
from compas_threejs.ui import Button, Checkbox, Slider
from fastapi.responses import HTMLResponse, PlainTextResponse, Response

from .geometry import fence_mesh
from .calendar import scheduled_lighting
from .lighting import clamp, daily_light, finale_light
from .deck import drilled_deck
from .construction import CROSSPIECE_COLOR
from .electronics_scene import (EXPLODE_BASE_BOARD, EXPLODE_BOARD, EXPLODE_BODY, EXPLODE_LID, EXPLODE_ROOF,
                       base_station, chain_cables, house_boards)
from .model import fence_runs,reveal_order,square_bounds,validate
from .facade import detailed_parts
from .materials import preview_color
from .scenery import batch, scenery
from .render_jobs import install_render_routes


# The bundled frontend clips at 1000 world units and exposes no clip-plane setting.
# Use 100 mm per viewer unit, leaving all fabrication geometry in millimetres.
MM_PER_VIEW_UNIT = 100
BACKGROUND = "#293643"
DARK_WINDOW = Color.from_hex("#302c27")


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


EXPLODE_SECONDS = .9


def ease(t):
    return t*t*(3-2*t)


def mix(a,b,weight):
    return Color(*(left+(right-left)*weight for left,right in zip(a.rgb,b.rgb,strict=True)))


def build_scene(app,houses,p):
    """Add the village to `app` and return what the controls need.

    The live viewer and the static site (study/site_export.py) share it, so both
    show the same geometry. All returned positions and offsets are millimetres."""
    app.background_color=Color.from_hex(BACKGROUND)
    app.world_axis=False
    app.show_edges=False
    scale = Scale.from_factors([1/MM_PER_VIEW_UNIT]*3)

    def add_mesh(mesh,material):
        mesh.transform(scale)
        material.flat_shading = True
        app.add_geometry(mesh,material=material)

    boards = drilled_deck(houses,p)
    for board in boards:
        color=CROSSPIECE_COLOR if board.attributes.get("board_role")=="crosspiece" else "#f4f3ed"
        add_mesh(board,Material(color=Color.from_hex(color)))
    # Moving parts for the explode animation: (mesh, offset in mm).
    moving=[]

    def add_part(mesh,color,offset=None):
        add_mesh(mesh,Material(color=Color.from_hex(color)))
        if offset:
            moving.append((mesh,offset))

    for mesh,color in house_boards(houses,p):
        add_part(mesh,color,EXPLODE_BOARD)
    box,base_board,lid=base_station(p.depth)
    for mesh,color in box:
        add_part(mesh,color)
    for mesh,color in base_board:
        add_part(mesh,color,EXPLODE_BASE_BOARD)
    for mesh,color in lid:
        add_part(mesh,color,EXPLODE_LID)
    for mesh,color in chain_cables(houses,p):
        add_part(mesh,color)
    for run in fence_runs(houses,p,"clusters"):
        add_mesh(fence_mesh(run),Material(color=Color.from_hex("#d9c29e")))
    windows=[]
    for house in houses:
        body,roof,panes=detailed_parts(house,p)
        add_part(body,preview_color(house.body_filament),EXPLODE_BODY)
        # Roofs move toward the nearest outer edge so neither row covers the other.
        add_part(roof,preview_color(house.roof_filament),EXPLODE_ROOF[house.band])
        for pixel,pane in enumerate(panes):
            material=Material(color=DARK_WINDOW)
            add_mesh(pane,material)
            moving.append((pane,EXPLODE_BODY))
            windows.append((house,pixel,material,pane))

    for mesh,color in batch(scenery(houses,p)):
        add_mesh(mesh,Material(color=Color.from_hex(color)))

    square=square_bounds(houses,p)
    square_x=(square[0]+square[2])/2 if square else p.width/2
    finale=next(h for h in houses if h.spire_h) if any(h.spire_h for h in houses) else houses[-1]
    bx,by,_=(v*MM_PER_VIEW_UNIT for v in box[0][0].centroid())
    cameras={
        "Overview":((p.width*.55,-p.width*.82,p.width*.48),(p.width/2,p.depth/2,65)),
        "Shelf eye level":((p.width/2,-p.width,130),(p.width/2,p.depth/2,90)),
        "Village square":((square_x+105,-245,160),(square_x,98,50)),
        "December 24 house":((finale.x+40,finale.y-470,640),(finale.x,finale.y,120)),
        "Base board box":((bx+150,by+190,190),(bx,by,15)),
        "Wiring underneath":((p.width*.56,-p.depth*.4,-p.width*.62),(p.width/2,p.depth/2+20,0)),
    }
    explode_camera=((p.width/2,-p.width*.62,p.width*.6),(p.width/2,p.depth/2,60))
    return {"moving":moving,"windows":windows,"cameras":cameras,"explode_camera":explode_camera}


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

    def set_camera(position,target):
        app.set_view(Point(*(v/MM_PER_VIEW_UNIT for v in position)),
                     Point(*(v/MM_PER_VIEW_UNIT for v in target)))

    scene=build_scene(app,houses,p)
    moving=scene["moving"]
    window_materials=[(house,pixel,material) for house,pixel,material,_ in scene["windows"]]
    dark=DARK_WINDOW
    explode_lock=Lock()
    explode_target=0.0
    explode_at=0.0

    def step_explode(final=False):
        """Move every exploding part to the next eased position."""
        nonlocal explode_at
        speed=1/(EXPLODE_SECONDS/app.loop_interval)
        target=explode_target if final else (
            min(explode_target,explode_at+speed) if explode_target>explode_at
            else max(explode_target,explode_at-speed))
        delta=ease(target)-ease(explode_at)
        explode_at=target
        if not delta:
            return
        done=explode_at==explode_target
        with app.outbox.batch():
            for mesh,offset in moving:
                move=Translation.from_vector([delta*v/MM_PER_VIEW_UNIT for v in offset])
                if done:
                    # Also refreshes the snapshot a reconnecting tab receives.
                    app.transform_geometry(mesh,move)
                else:
                    mesh.transform(move)
                    app.outbox.send_dict({"dispatch":"handle_geometry","type":"apply_transform",
                                          "guid":str(mesh.guid),"matrix":move.matrix})

    def set_explode(value):
        nonlocal explode_target
        with explode_lock:
            explode_target=1.0 if value else 0.0
        if value:
            set_camera(*scene["explode_camera"])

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
        with explode_lock:
            if explode_at != explode_target:
                step_explode()
        with light_lock:
            if live:
                paint_calendar()
            elif started is not None:
                paint_lights(monotonic()-started)

    app.loop_interval=1/24
    app.loop=tick
    app.add_ui_element(Slider(min=0,max=24,step=1,default_value=0,action=set_day,label="Advent day (0 = dark)"))
    app.add_ui_element(Checkbox("Explode",action=set_explode,label="Inside the village"))
    views=tuple((name,lambda view=view:set_camera(*view)) for name,view in scene["cameras"].items())
    sections=(
        ("Views",views),
        ("Lights",(("Live calendar",follow_calendar),("Play daily lights",lambda:play("daily")),
                   ("Christmas finale",lambda:play("finale")),("Pause lights",pause))),
        ("Export",(("Render in Blender",render_scene),)),
    )
    for heading,buttons in sections:
        for i,(text,action) in enumerate(buttons):
            app.add_ui_element(Button(text,action=action,label=heading if i == 0 else None))
    set_camera(*scene["cameras"]["Overview"])
    follow_calendar()
    return app
