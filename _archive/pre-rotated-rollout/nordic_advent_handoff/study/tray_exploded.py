"""Draw the current House 01 body, trial tray and nominal LED tape pieces."""
from pathlib import Path
import argparse

import numpy as np
import trimesh

from .render import plt, rasterize
from matplotlib.patches import Rectangle
from .base_station import station_pickups
from .geometry import box, from_trimesh
from .model import Parameters, make_layout
from .topside_tray import FEED_X, RETURN_X, ROTATED_RETURN_Y, ROTATED_SIDE_X


PAPER = "#f6f3ea"
INK = "#232b2c"
GREEN = "#456c59"
COPPER = "#db9e65"
PITCH = 6.94
HALF_TAPE_WIDTH = 6


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rotated", action="store_true", help="Show the rotated-side prototype")
    rotated = parser.parse_args().rotated
    p = Parameters()
    house = make_layout(p)[0]
    locations = []
    for label, x, y, _ in station_pickups(house,p):
        turned = rotated and x != 0
        locations.append((label, np.copysign(ROTATED_SIDE_X,x) if turned else x,y,turned))
    tray = trimesh.load_mesh("outputs/base/house-01-rotated-side-tray.stl" if rotated
                            else "outputs/base/house-01-topside-trial-tray.stl")
    body = trimesh.load_mesh("outputs/base/house-01-rotated-side-body.stl" if rotated
                            else "outputs/prototype/body.stl")
    body.apply_translation((0, 0, 55))
    scene = [(box(-43,-45,-18,43,42,-10), "#b99368"),
             (from_trimesh(tray), "#9daeb5"), (from_trimesh(body), "#d6c0a3")]
    for _, x, y, turned in locations:
        rx,ry = (HALF_TAPE_WIDTH,PITCH/2) if turned else (PITCH/2,HALF_TAPE_WIDTH)
        scene.append((box(x-rx,y-ry,24,x+rx,y+ry,25), GREEN))
        scene.append((box(x-1.4,y-1.4,25,x+1.4,y+1.4,26.4), "#ffdc7c"))
        for side in (-1,1):
            for offset in (-3.8,0,3.8):
                px,py = (x+offset,y+side*2.8) if turned else (x+side*2.8,y+offset)
                hx,hy = (.75,.42) if turned else (.42,.75)
                scene.append((box(px-hx,py-hy,25,px+hx,py+hy,25.12), COPPER))

    fig = plt.figure(figsize=(12,8), facecolor=PAPER)
    fig.text(.055,.935,"House 01 · exploded LED tray",size=25,weight="bold",color=INK)
    subtitle = ("Rotated-side trial · data flows IN → Left → Front → Right → OUT"
                if rotated else "Original trial. The side LED pads reach the edges of the tray.")
    fig.text(.055,.893,subtitle,size=11,color=INK)
    ax = fig.add_axes([.042,.10,.46,.74])
    ax.imshow(rasterize(scene,width=720,height=900,direction=(.57,-1,.75)))
    ax.axis("off")
    ax.text(.06,.96,"HOUSE BODY",transform=ax.transAxes,size=10,weight="bold",color=INK)
    ax.text(.03,.29,"3 LED PIECES",transform=ax.transAxes,size=10,weight="bold",color=GREEN)
    ax.text(.04,.15,"TRAY",transform=ax.transAxes,size=10,weight="bold",color=INK)
    ax.text(.76,.07,"WOOD",transform=ax.transAxes,size=10,weight="bold",color=INK)

    top = fig.add_axes([.52,.12,.43,.68],facecolor=PAPER)
    top.set(xlim=(-43,43),ylim=(-45,41),aspect="equal")
    top.axis("off")
    for path in tray.section(plane_origin=(0,0,2.35),plane_normal=(0,0,1)).discrete:
        top.plot(path[:,0],path[:,1],color="#697a82",lw=1.05)
    for path in tray.section(plane_origin=(0,0,3.1),plane_normal=(0,0,1)).discrete:
        top.fill(path[:,0],path[:,1],color="#c2cdd0",zorder=1)
    top.add_patch(Rectangle((-32.5,-34),65,68,fill=False,ls=(0,(4,3)),lw=.8,ec="#8d7560"))
    top.text(0,37,"Top view · body lifted off",ha="center",size=15,weight="bold",color=INK)
    for label,x,y,turned in locations:
        rx,ry = (HALF_TAPE_WIDTH,PITCH/2) if turned else (PITCH/2,HALF_TAPE_WIDTH)
        top.add_patch(Rectangle((x-rx,y-ry),2*rx,2*ry,fc=GREEN,ec="none",zorder=3))
        for side in (-1,1):
            for dy in (-3.8,0,3.8):
                px,py = (x+dy,y+side*2.8) if turned else (x+side*2.8,y+dy)
                hx,hy = (.75,.43) if turned else (.43,.75)
                top.add_patch(Rectangle((px-hx,py-hy),2*hx,2*hy,fc=COPPER,zorder=4))
        top.scatter(x,y,s=30,color="#ffdc7c",zorder=5)
        label_x = x-11 if turned and label == "Right" else x
        top.text(label_x,y+9,label,ha="center",size=10,color=INK)
        start,end = ((x-10,y-6),(x-10,y+6)) if turned else ((x-6,y-8),(x+6,y-8))
        top.annotate("",end,start,arrowprops={"arrowstyle":"<->","color":GREEN,"lw":1.1})
    out_x,out_y = (ROTATED_SIDE_X,ROTATED_RETURN_Y) if rotated else (RETURN_X,-6.8)
    in_slot = (("IN slot",-ROTATED_SIDE_X,ROTATED_RETURN_Y,-23,22) if rotated
               else ("IN slot",FEED_X,-28.9,-19,-25))
    pad_label = ("Pads face front",25,-9.6,29,-22) if rotated else ("Pads at edge",31.9,-6.8,32,-22)
    for label,x,y,tx,ty in (in_slot, ("OUT slot",out_x,out_y,23,22), pad_label):
        top.annotate(label,(x,y),(tx,ty),ha="center",size=9,color=INK,
                     arrowprops={"arrowstyle":"-","color":INK,"lw":.85})
    top.text(0,-43,"FRONT OF HOUSE",ha="center",size=9,weight="bold",color=INK)
    fig.text(.055,.046,"Green = LED tape  ·  Copper = solder pads  ·  Double arrows show how the tape runs.",
             size=10,color=INK)
    name = "house-01-rotated-tray-exploded.png" if rotated else "house-01-tray-exploded.png"
    fig.savefig(Path("outputs/base") / name,dpi=170,facecolor=PAPER)
    plt.close(fig)


if __name__ == "__main__":
    main()
