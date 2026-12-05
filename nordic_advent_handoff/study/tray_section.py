"""Draw the House 01 section through the nested tray and side LEDs."""

from pathlib import Path

from .facade import hollow_body
from .model import Parameters, TRAY_HEIGHT, make_layout
from .topside_tray import led_centres, make_tray


OUTPUT = Path("outputs/base")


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
    fig.savefig(OUTPUT/"house-01-tray-section.png",dpi=160)
    plt.close(fig)


def main():
    p = Parameters()
    house = make_layout(p)[0]
    OUTPUT.mkdir(parents=True,exist_ok=True)
    draw_section(house,p,hollow_body(house,p),make_tray(house,p),led_centres(house,p))


if __name__ == "__main__":
    main()
