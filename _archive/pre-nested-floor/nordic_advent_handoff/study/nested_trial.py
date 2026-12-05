"""Export the House 01 trial with a tray nested beneath a raised floor."""

from pathlib import Path

from .facade import hollow_body
from .model import Parameters, TRAY_HEIGHT, make_layout
from .topside_tray import HALF_SEAT_WIDTH, led_centres, make_tray


SIDE_CLEARANCE = .35
FRONT_WELL_EXTENSION = 4.0
OUTPUT = Path("outputs/base/house-01-nested-trial")


def make_trial(house, params):
    inset = params.wall + SIDE_CLEARANCE
    rail_depth = HALF_SEAT_WIDTH + 1.2
    # Tuck the full 12 mm tape and both retaining rails inside the lower walls.
    x_side = house.w/2-inset-rail_depth-.05
    y_front = -house.d/2+inset+rail_depth+.05
    centres = [("left",-x_side,y) if name == "left" else
               ("right",x_side,y) if name == "right" else ("front",0,y_front)
               for name,_,y in led_centres(house,params)]
    ports = []
    for name,x,y in centres:
        rx,ry = (10,2.5) if name == "front" else (1.5,4)
        ports.append((x-rx,y-ry,x+rx,y+ry))
    body = hollow_body(house,params,floor_lift=TRAY_HEIGHT,pickup_ports=ports,
                       front_well_extension=FRONT_WELL_EXTENSION)
    tray = make_tray(house,params,inset=inset,centres=centres)
    return body,tray,centres


def draw_section(house, params, body, tray, centres):
    from .render import plt
    from matplotlib.patches import Rectangle

    side_y = centres[0][2]
    fig,ax = plt.subplots(figsize=(10,3.6),layout="constrained")
    for mesh,color,name in ((body,"#ad7847","House section"),
                            (tray,"#526974","Tray section")):
        section = mesh.section(plane_origin=(0,side_y,0),plane_normal=(0,1,0))
        for index,loop in enumerate(section.discrete):
            ax.plot(loop[:,0],loop[:,2],color=color,lw=2,
                    label=name if index == 0 else None)
    for name,x,_ in centres:
        if name != "front":
            ax.add_patch(Rectangle((x-6,2.4),12,1,color="#547359"))
            ax.add_patch(Rectangle((x-1.4,3.4),2.8,1.4,color="#e6a84e"))
    ax.axhline(0,color="#322b24",lw=1,label="Wood surface")
    ax.annotate("Raised floor",(-6,TRAY_HEIGHT+params.floor),(-13,12),
                arrowprops={"arrowstyle":"->","color":"#ad7847"},color="#85552d")
    ax.annotate("6 mm pocket",(2,3),(-7,3),va="center",color="#526974")
    ax.annotate("Outer walls reach wood",(house.w/2,0),(13,13),
                arrowprops={"arrowstyle":"->","color":"#ad7847"},color="#85552d")
    ax.set(xlim=(-36,36),ylim=(-1,16),aspect="equal",xlabel="Width (mm)",
           ylabel="Height (mm)",title="House 01 · section through both side LEDs")
    ax.legend(loc="lower center",bbox_to_anchor=(.5,-.5),ncol=3,frameon=False)
    fig.savefig(OUTPUT/"house-01-nested-section.png",dpi=160)
    plt.close(fig)


def main():
    p = Parameters()
    house = make_layout(p)[0]
    body,tray,centres = make_trial(house,p)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    body.export(OUTPUT/"house-01-nested-body.stl")
    tray.export(OUTPUT/"house-01-nested-tray.stl")
    draw_section(house,p,body,tray,centres)


if __name__ == "__main__":
    main()
