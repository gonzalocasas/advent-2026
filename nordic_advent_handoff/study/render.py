"""Static study sheets rendered from the same COMPAS geometry as the viewer."""
from .geometry import base_meshes
import os
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR",str(Path(__file__).resolve().parents[2]/".mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle
import numpy as np

from .geometry import parts, box, terrace_mesh, fence_mesh
from .materials import LAMP_FILAMENTS, STALL_FILAMENTS, preview_color
from .stall import make_stall
from .model import rear_terrace, fence_runs, square_bounds, stall_position

SNOW = "#f6f3ea"
INK = "#383d3d"


def rasterize(scene,width=1500,height=650,direction=(.28,-1,.65),frame=None):
    """Orthographic triangle z-buffer: correct occlusion even for hollow thin walls.

    Matplotlib's painter sorting cannot reliably order a large ground face against
    many small houses. Keep its labels/layout, but rasterize the actual mesh depths.
    """
    normal=np.array(direction,dtype=float); normal/=np.linalg.norm(normal)
    right=np.cross([0,0,1],normal); right/=np.linalg.norm(right)
    up=np.cross(normal,right)
    basis=np.array([right,up,normal]).T
    data=[]
    for mesh,color in scene:
        vertices,faces=mesh.to_vertices_and_faces()
        vertices=np.asarray(vertices,dtype=float)
        triangles=np.array([[f[0],f[i],f[i+1]] for f in faces for i in range(1,len(f)-1)])
        data.append((vertices,vertices@basis,triangles,np.array(to_rgb(color))))
    all_points=np.concatenate([d[1] for d in data]) if frame is None else np.asarray(frame)@basis
    lower=all_points[:,:2].min(axis=0); upper=all_points[:,:2].max(axis=0)
    scale=min((width-60)/(upper[0]-lower[0]),(height-50)/(upper[1]-lower[1]))
    center=(lower+upper)/2
    pixels=np.empty((height,width,3)); pixels[:]=to_rgb(SNOW)
    depth=np.full((height,width),-np.inf)
    light=np.array([-.4,-.6,1.]); light/=np.linalg.norm(light)
    for vertices,points,triangles,color in data:
        points=points.copy()
        points[:,0]=(points[:,0]-center[0])*scale+width/2
        points[:,1]=height/2-(points[:,1]-center[1])*scale
        for indices in triangles:
            tri=points[indices]; a,b,c=tri
            x0=max(0,int(np.floor(tri[:,0].min()))); x1=min(width-1,int(np.ceil(tri[:,0].max())))
            y0=max(0,int(np.floor(tri[:,1].min()))); y1=min(height-1,int(np.ceil(tri[:,1].max())))
            denom=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(denom)<1e-9 or x0>x1 or y0>y1: continue
            yy,xx=np.mgrid[y0:y1+1,x0:x1+1]; xx=xx+.5; yy=yy+.5
            wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/denom
            wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/denom
            wc=1-wa-wb; zz=wa*a[2]+wb*b[2]+wc*c[2]
            region=depth[y0:y1+1,x0:x1+1]
            mask=(wa>=-1e-8)&(wb>=-1e-8)&(wc>=-1e-8)&(zz>region)
            n=np.cross(vertices[indices[1]]-vertices[indices[0]],vertices[indices[2]]-vertices[indices[0]])
            length=np.linalg.norm(n)
            shade=.72+.28*max(0,np.dot(n/length,light)) if length else .72
            pixels[y0:y1+1,x0:x1+1][mask]=color*shade
            region[mask]=zz[mask]
    return np.clip(pixels,0,1)


def plan(ax,items,p,labels=True,variant=None):
    ax.set_facecolor(SNOW)
    ax.add_patch(Rectangle((0,0),p.width,p.depth,facecolor="#efeee7",edgecolor="#b6b6aa"))
    if (p.width,p.depth)==(1097,291):
        for y in (97,194): ax.plot([0,1000],[y,y],color="#b6b6aa",lw=.6,ls=":")
        ax.plot([1000,1000],[0,p.depth],color="#b6b6aa",lw=.6,ls=":")
    terrace=rear_terrace(items,p)
    if terrace is not None:
        slope=terrace["slope_start_y"]
        deck=terrace["deck_start_y"]
        ax.add_patch(Rectangle((0,slope),p.width,deck-slope,facecolor="#e8e7dd"))
        ax.add_patch(Rectangle((0,deck),p.width,p.depth-deck,facecolor="#faf9f5"))
        ax.axhline(deck,color="#b6b6aa",lw=.6,ls="--")
    square=square_bounds(items,p) if variant=="clusters" else None
    if square is not None:
        x0,y0,x1,y1=square
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,facecolor="#dddcd2",
                               edgecolor="#b8b5a8",lw=.7,ls="--"))
        ax.text((x0+x1)/2,(y0+y1)/2,"Public\nsquare",ha="center",va="center",fontsize=8,color=INK)
    for h in items:
        x0,y0,x1,y1 = h.bounds(p)
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,facecolor=preview_color(h.body_filament),edgecolor="#95816a",lw=.6))
        if h.roof == "gable":
            ax.plot([h.x,h.x],[y0,y1],color="#95816a",lw=.7)
        if labels:
            ax.text(h.x,h.y,f"{h.id:02}",ha="center",va="center",fontsize=7,color=INK,
                    bbox=dict(facecolor=SNOW,edgecolor="none",pad=1,alpha=.8))
    for run in fence_runs(items,p,variant):
        x,y,_=zip(run["start"],run["end"])
        ax.plot(x,y,color="#8c7051",lw=2.5,solid_capstyle="butt")
    ax.set(xlim=(-12,p.width+12),ylim=(-12,p.depth+12),aspect="equal")
    ax.set_xlabel("Width / mm",fontsize=8)
    ax.set_ylabel("Depth / mm · front below",fontsize=8)
    ax.tick_params(labelsize=7)
    for spine in ax.spines.values(): spine.set_visible(False)


def perspective(ax,items,p,day=None,order=None,direction=(.28,-1,.65),frame=None,variant=None):
    ax.set_facecolor(SNOW)
    scene=[(m,"#faf9f5") for m in base_meshes(p)]
    terrace=terrace_mesh(items,p)
    if terrace is not None:
        scene.append((terrace,"#faf9f5"))
    scene.extend((fence_mesh(run),"#d9c29e") for run in fence_runs(items,p,variant))
    stall_xy=stall_position(square_bounds(items,p)) if variant=="clusters" else None
    if stall_xy is not None:
        from .geometry import from_trimesh
        for name,part in make_stall().items():
            part.apply_translation([*stall_xy,p.base_height])
            scene.append((from_trimesh(part),preview_color(STALL_FILAMENTS[name])))
    for h in items:
        body,roof,windows=parts(h,p)
        scene.extend([(body,preview_color(h.body_filament)),(roof,preview_color(h.roof_filament))])
        color = "#f8d48a"
        if day is not None:
            assigned=order.index(h.id)+1
            color="#4c463e" if assigned>day else "#ffe9a8" if assigned==day else "#d3a970"
        scene.extend((window,color) for window in windows)
    ax.imshow(rasterize(scene,direction=direction,frame=frame))
    ax.set_axis_off()


def render_variants(layouts,p,out):
    out.mkdir(parents=True,exist_ok=True)
    titles={"street":"01 / Village street", "clusters":"02 / Four quiet clusters", "terraces":"03 / Three rows"}
    fig=plt.figure(figsize=(14,12),facecolor=SNOW,layout="constrained")
    grid=fig.add_gridspec(len(layouts),2,width_ratios=[1,1.1])
    for row,(name,items) in enumerate(layouts.items()):
        ax=fig.add_subplot(grid[row,0]); plan(ax,items,p,variant=name)
        ax.set_title(titles[name],loc="left",fontweight="bold",fontsize=13,pad=14,color=INK)
        ax=fig.add_subplot(grid[row,1]); perspective(ax,items,p,variant=name)
        folder=out/name; folder.mkdir(exist_ok=True)
        small,ax=plt.subplots(figsize=(14,4.5),facecolor=SNOW,layout="constrained")
        plan(ax,items,p,variant=name); ax.set_title(titles[name]+" · development IDs only",loc="left")
        small.savefig(folder/"plan.png",dpi=160); plt.close(small)
        small=plt.figure(figsize=(14,5),facecolor=SNOW,layout="constrained")
        ax=small.add_subplot(111); perspective(ax,items,p,variant=name)
        small.savefig(folder/"massing.png",dpi=160); plt.close(small)
    fig.suptitle(f"NORDIC ADVENT / SPATIAL STUDY 0.3\n{p.width:g} × {p.depth:g} × {p.height:g} mm shelf · 24 houses · {p.gift[0]:g} × {p.gift[1]:g} × {p.gift[2]:g} mm gift target",fontsize=17,color=INK)
    fig.savefig(out/"comparison.png",dpi=160); plt.close(fig)


def render_clusters(items,p,order,out):
    """Compare the terrace from one viewpoint and preview three Advent days."""
    fig,axes=plt.subplots(3,2,figsize=(15,10),facecolor=SNOW,layout="constrained")
    level=[replace(h,elevation=0) for h in items]
    rise=max(h.elevation for h in items)
    low_view=(.21,-1,.16)
    frame=[(x,y,z) for x in (0,p.width) for y in (0,p.depth) for z in (0,p.height)]
    for ax,layout,title in (
        (axes[0,0],level,"Level base"),
        (axes[0,1],items,f"Rear street +{rise:g} mm"),
    ):
        perspective(ax,layout,p,12,order,direction=low_view,frame=frame,variant="clusters")
        ax.set_title(title,loc="left",color=INK)
    plan(axes[1,0],items,p,labels=False,variant="clusters")
    axes[1,0].set_title("Four clusters around the public square",loc="left",color=INK)
    for ax,day in zip((axes[1,1],axes[2,0],axes[2,1]),(1,12,24)):
        perspective(ax,items,p,day,order,variant="clusters")
        ax.set_title(f"December {day}",loc="left",color=INK)
    fig.suptitle("NORDIC ADVENT / FOUR QUIET CLUSTERS",fontsize=17,color=INK)
    fig.savefig(out/"terrace-and-reveals.png",dpi=160)
    plt.close(fig)


def render_prototype(body,roof,h,p,out):
    from .geometry import from_trimesh
    from .facade import BAFFLE_WALL, front_divider_half_width, light_ports
    body_color=preview_color(h.body_filament)
    roof_color=preview_color(h.roof_filament)
    fig=plt.figure(figsize=(12,6),facecolor=SNOW,layout="constrained")
    ax=fig.add_subplot(121); ax.set_facecolor(SNOW)
    lifted=roof.copy(); lifted.apply_translation([0,0,25])
    ax.imshow(rasterize([(from_trimesh(body),body_color),(from_trimesh(lifted),roof_color)],900,1000))
    ax.set_axis_off(); ax.set_title("Hollow body + lift-off roof",loc="left",color=INK)
    ax=fig.add_subplot(122); ax.set_aspect("equal"); ax.set_facecolor(SNOW)
    # Horizontal section through the gift bay, dimensions in local coordinates.
    ax.add_patch(Rectangle((-h.w/2,-h.d/2),h.w,h.d,facecolor=body_color))
    ax.add_patch(Rectangle((-h.w/2+p.wall,-h.d/2+p.wall),h.w-2*p.wall,h.d-2*p.wall,facecolor=SNOW))
    from .model import front_light_depth
    y=-h.d/2+p.wall+front_light_depth(h,p)
    inner_x=h.w/2-p.wall-p.side_light_channel
    front_half=front_divider_half_width(h,p)
    ax.add_patch(Rectangle((-front_half,y-BAFFLE_WALL),
                           2*front_half,BAFFLE_WALL,facecolor=body_color))
    if not h.tray_height:
        for x in (-inner_x-BAFFLE_WALL,inner_x):
            ax.add_patch(Rectangle((x,y),BAFFLE_WALL,h.d/2-p.wall-y,facecolor=body_color))
    for x0,y0,x1,y1 in light_ports(h,p):
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,facecolor="#f4ca89"))
    ax.add_patch(Rectangle((-p.gift[0]/2,y+2),p.gift[0],p.gift[1],facecolor="#bad0c2",edgecolor="#648573"))
    ax.text(0,y+2+p.gift[1]/2,f"Gift\n{p.gift[0]:g} × {p.gift[1]:g} × {p.gift[2]:g}",ha="center",va="center",fontsize=11)
    ax.text(-13,-h.d/2+p.wall+3,"Light well",ha="right",va="center",fontsize=7)
    ax.set(xlim=(-43,43),ylim=(-43,43),xlabel="Width / mm",ylabel="Depth / mm · front below")
    ax.set_title(f"Body {h.w:g} × {h.d:g} × {h.wall_h:g} mm",loc="left",color=INK)
    fig.suptitle("FIRST HOUSE / test-print geometry\n1.6 mm walls · 6 mm collar · 0.35 mm clearance per side",fontsize=15,color=INK)
    fig.savefig(out/"prototype.png",dpi=160); plt.close(fig)


def render_lamp(parts,out):
    from .geometry import from_trimesh
    fig,axes=plt.subplots(1,2,figsize=(8,5),facecolor=SNOW,layout="constrained")
    colors={name:preview_color(filament) if filament else "#f4ca89"
            for name,filament in LAMP_FILAMENTS.items()}
    for ax,exploded in zip(axes,(False,True)):
        scene=[]
        for index,(name,part) in enumerate(parts.items()):
            mesh=part.copy()
            if exploded:
                mesh.apply_translation([0,0,index*8])
            scene.append((from_trimesh(mesh),colors[name]))
        ax.imshow(rasterize(scene,450,600,frame=[(x,y,z) for x in (-5,5)
                                                  for y in (-5,5) for z in (0,64)],
                            direction=(.55,-1,.35)))
        ax.set_axis_off()
        ax.set_title("Exploded parts" if exploded else "Assembled",color=INK)
    fig.suptitle("STREET LAMP / 38 mm test print\nCap · lantern frame · diffuser · hollow post",color=INK)
    fig.savefig(out/"assembly.png",dpi=160)
    plt.close(fig)
