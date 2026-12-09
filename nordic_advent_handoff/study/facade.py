"""Facade profiles shared by the hollow print geometry and the detailed view."""

from math import cos, pi, sin

from compas.datastructures import Mesh
from compas.geometry import Rotation, Translation

from .geometry import box, from_trimesh, to_trimesh
from .model import (FINALE_HOUSE, PCB_CLEARANCE, PCB_SIDE_LED_X, PCB_SIZE, SIDE_PICKUP_SIZE,
                    front_led_y, front_light_depth, side_led_x)

BAFFLE_WALL = 1.2
STAR_HOUSES = frozenset((1,5,8,15,21,24))


def profile_prism(profile, y0, y1):
    """Extrude a counterclockwise outline in the XZ plane along Y."""
    n = len(profile)
    vertices = [(x,y,z) for y in (y0,y1) for x,z in profile]
    # Each profile has a visible centre. Triangulate the caps there so a
    # concave star won't get filled by a fan from one of its tip vertices.
    cx=sum(x for x,_ in profile)/n
    cz=sum(z for _,z in profile)/n
    vertices.extend(((cx,y0,cz),(cx,y1,cz)))
    faces = [[2*n,i,(i+1)%n] for i in range(n)]
    faces.extend([2*n+1,(i+1)%n+n,i+n] for i in range(n))
    faces.extend([i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n))
    return Mesh.from_vertices_and_faces(vertices,faces)


def arch(x, bottom, width, height, crown, tip):
    left,right = x-width/2,x+width/2
    top = bottom+height
    return [(left,bottom),(right,bottom),(right,top-crown),
            (x+tip/2,top),(x-tip/2,top),(left,top-crown)]


def window_half_height(h):
    return 13 if h.id == FINALE_HOUSE else 9


def door_wreath(h,p):
    """A raised wreath on the finale house's door."""
    import trimesh
    if h.id != FINALE_HOUSE:
        return None
    wreath = trimesh.creation.annulus(r_min=2.4,r_max=4.2,height=1.3,sections=40)
    wreath.apply_transform(trimesh.transformations.rotation_matrix(pi/2,[1,0,0]))
    wreath.apply_translation([0,-h.d/2+.05,21])
    return wreath


def window_profiles(h, surround=False):
    """A family of narrow roofs above the openings, with short top bridges."""
    margin = .65 if surround else 0
    for offset in (-h.w*.2,h.w*.2):
        if h.id == FINALE_HOUSE:
            # Tall chapel lancets.
            yield arch(offset,h.window_center_z-12-margin,11+2*margin,24+2*margin,5.5,1.5)
        elif h.id % 4 == 0:
            # The two lancets share an integral 1.6 mm pier at the face.
            # Keep at least 1.1 mm at the bottom of the shallow surround.
            margin = .25 if surround else 0
            for step in (-2.45,2.45):
                yield arch(offset+step,h.window_center_z-8-margin,3.3+2*margin,
                           16+2*margin,2.2,.8)
        else:
            crown,tip = (5.3,1.7) if h.id%4 in (1,2) else (3.8,3.2)
            yield arch(offset,h.window_center_z-8-margin,10+2*margin,
                       16+2*margin,crown,tip)


def side_window(h,p):
    """Centered arched side window, with room for more uninterrupted flutes behind it."""
    return -.10*h.d,13,h.window_center_z


def star_points(h):
    """Five-pointed stars on ordinary houses, the Nordic eight-pointed star on the finale."""
    return (8,.45) if h.id == FINALE_HOUSE else (5,.52)


def star_window(h,p):
    """A front-wall star below the lift-off roof collar."""
    if h.id not in STAR_HOUSES and h.id != FINALE_HOUSE:
        return None
    radius=8.5 if h.id == FINALE_HOUSE else 6.8
    center=h.wall_h-p.collar-2-radius-.6
    if center-radius<28:
        return None
    return center,radius


def star_profile(center,radius,tips=5,inner=.52):
    points=[]
    for i in range(2*tips):
        angle=pi/2+i*pi/tips
        r=radius if i%2==0 else radius*inner
        points.append((r*cos(angle),center+r*sin(angle)))
    return points


def facade_cuts(h,p):
    front = -h.d/2
    relief = min(.34,p.wall*.22)
    for profile in window_profiles(h):
        yield profile_prism(profile,front-1,front+p.wall+1)
    for profile in window_profiles(h,surround=True):
        yield profile_prism(profile,front-.1,front+relief)
    star=star_window(h,p)
    if star is not None:
        center,radius=star
        tips,inner=star_points(h)
        yield profile_prism(star_profile(center,radius,tips,inner),front-1,front+p.wall+.25)
        yield profile_prism(star_profile(center,radius+.45,tips,inner),front-.1,front+relief)

    # The blind door has a nested panel. Its back stays opaque to the LED.
    # The finale house gets a taller double door with a transom arch.
    door = (((18,31,2,relief,6,2),(13,25,4,relief*1.55,6,2),(1.2,21,4,relief*2.2,.6,1.2))
            if h.id == FINALE_HOUSE else ((13,22,2,relief,6,2),(8,15,4,relief*1.55,6,2)))
    for width,height,bottom,depth,crown,tip in door:
        yield profile_prism(arch(0,bottom,width,height,crown,tip),front-.1,front+depth)

    # Narrow vertical flutes cast shadows without adding material or footprint.
    for x in (-h.w/2+3,h.w/2-3):
        yield profile_prism(arch(x,4,1.4,h.wall_h-8,1,.5),front-.1,front+relief)
    side=side_window(h,p)
    rotate=Rotation.from_axis_and_angle([0,0,1],pi/2)
    for sign in (-1,1):
        outer = sign*h.w/2
        x0,x1 = sorted((outer+sign*.1,outer-sign*relief))
        center,width,z=side
        for step in range(-4,5):
            y = step*h.d/13
            if abs(y-center)<width/2+1.6:
                yield box(x0,y-.65,5,x1,y+.65,z-10)
                yield box(x0,y-.65,z+10,x1,y+.65,h.wall_h-5)
            else:
                yield box(x0,y-.65,5,x1,y+.65,h.wall_h-5)
        for margin,depth in ((0,p.wall+.25),(.55,relief)):
            profile=arch(center,z-9-margin,width+2*margin,18+2*margin,6.4,1.6)
            start,end=sorted((-(outer+sign*.1),-(outer-sign*depth)))
            cut=profile_prism(profile,start,end)
            cut.transform(rotate)
            yield cut


def light_ports(h,p,pcb=False):
    """Floor openings over the front, left and right LEDs.

    With pcb=True the side openings sit over the v2 house board's LEDs, which
    are at the same place in every house."""
    front_y=front_led_y(h,p)
    yield -10,front_y-2.5,10,front_y+2.5
    side_y,_,_=side_window(h,p)
    width,depth = SIDE_PICKUP_SIZE if h.tray_height else (min(3,p.side_light_channel-BAFFLE_WALL-.4),8)
    if width<=0:
        return
    for sign in (-1,1):
        if pcb and h.tray_height:
            x=sign*PCB_SIDE_LED_X
        else:
            x=sign*(side_led_x(h,p) if h.tray_height else h.w/2-p.wall-(p.side_light_channel-BAFFLE_WALL)/2)
        yield x-width/2,side_y-depth/2,x+width/2,side_y+depth/2


def front_divider_half_width(h,p):
    """Overlap each supporting wall so the divider prints as part of the shell."""
    side_offset = 0 if h.tray_height else p.side_light_channel
    return h.w/2-p.wall-side_offset+.2


def pcb_ribs(h,p):
    """Ribs on the pocket walls that centre the v2 house board in wider houses."""
    gap=(h.w/2-p.wall)-(PCB_SIZE[0]/2+PCB_CLEARANCE)
    if not h.tray_height or gap<.2:
        return []
    inner=h.w/2-p.wall+.2  # Overlap the wall so the ribs fuse with it.
    return [box(sign*inner if sign<0 else inner-gap-.2,y0,0,
                -(inner-gap-.2) if sign<0 else inner,y0+6,h.tray_height)
            for sign in (-1,1) for y0 in (-24,17)]


def hollow_body(h,p,pcb=False):
    """The closed solid of the printed house, including real window apertures.

    pcb=True places the side light openings over the v2 house board and adds
    centring ribs in wider houses."""
    import trimesh

    w,d,z,t = h.w,h.d,h.wall_h,p.wall
    floor_lift = h.tray_height
    floor_top = floor_lift + p.floor
    outer = box(-w/2,-d/2,0,w/2,d/2,z)
    cuts = [
        box(-w/2+t,-d/2+t,floor_top,w/2-t,d/2-t,z+1),
        *facade_cuts(h,p),
    ]
    if floor_lift:
        cuts.append(box(-w/2+t,-d/2+t,-1,w/2-t,d/2-t,floor_lift))
    cuts.extend(box(x0,y0,floor_lift-1,x1,y1,floor_top+1) for x0,y0,x1,y1 in light_ports(h,p,pcb))
    body = trimesh.boolean.difference([to_trimesh(outer),*(to_trimesh(c) for c in cuts)],
                                      engine="manifold")
    baffle_back = -d/2+t+front_light_depth(h,p)
    inner_x=w/2-t-p.side_light_channel
    baffle_top=z-p.collar-2
    front_half = front_divider_half_width(h,p)
    dividers=[box(-front_half,baffle_back-BAFFLE_WALL,floor_lift,front_half,baffle_back,baffle_top)]
    if not h.tray_height:
        dividers.extend([
            box(-inner_x-BAFFLE_WALL,baffle_back-BAFFLE_WALL,floor_lift,-inner_x,d/2-t+.2,baffle_top),
            box(inner_x,baffle_back-BAFFLE_WALL,floor_lift,inner_x+BAFFLE_WALL,d/2-t+.2,baffle_top),
        ])
    if pcb:
        dividers.extend(pcb_ribs(h,p))
    extras=[to_trimesh(divider) for divider in dividers]
    wreath=door_wreath(h,p)
    if wreath is not None:
        extras.append(wreath)
    return trimesh.boolean.union([body,*extras],engine="manifold")


def detailed_parts(h,p,pcb=False):
    """Place the true hollow body and recessed light panes on the shelf."""
    import trimesh
    transform=Translation.from_vector([h.x,h.y,h.body_z(p)])
    body=from_trimesh(hollow_body(h,p,pcb=pcb))
    body.transform(transform)
    from .prototype import make_hollow_roof
    roof=make_hollow_roof(h,p,fit=.35)
    if h.spire_h:
        from .prototype import make_spire
        roof=trimesh.util.concatenate([roof,make_spire(h,p)])
    roof=from_trimesh(roof)
    roof.transform(transform)
    # The two front apertures and star share the front pixel.
    front=-h.d/2
    half=window_half_height(h)
    pane=box(-h.w*.35,front+p.wall+.1,h.window_center_z-half,
             h.w*.35,front+p.wall+.35,h.window_center_z+half)
    star=star_window(h,p)
    if star is not None:
        center,radius=star
        # Use the same material as the other windows. Start the separate pane
        # beyond the front strip when the two backing rectangles are close.
        pane.join(box(-radius-1,front+p.wall+.45,center-radius-1,
                      radius+1,front+p.wall+.65,center+radius+1))
    center,width,z=side_window(h,p)
    sides=[]
    for sign in (-1,1):
        inner=sign*(h.w/2-p.wall)
        x0,x1=sorted((inner-sign*.1,inner-sign*.35))
        sides.append(box(x0,center-width/2-1,z-10,x1,center+width/2+1,z+10))
    panes=[sides[0],pane,sides[1]]  # Same order as the physical tray.
    for window in panes:
        window.transform(transform)
    return body,roof,panes
