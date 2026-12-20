"""Purchased-board layout and assembly diagram (millimetres)."""
from pathlib import Path


CROSSPIECE_COLOR = "#cfab79"


def boards(p):
    """Physical stock arrangement; support height remains a bench-fit allowance."""
    if (p.width, p.depth) != (1097, 291):
        return []
    z = p.base_height - 9
    result = [dict(name=f'B{i+1}', stock=i+1, origin=[0,97*i,z], size=[1000,97,9])
              for i in range(3)]
    result += [dict(name='B5a', stock=5, origin=[1000,0,z], size=[97,291,9])]
    if p.rear_rise:
        result += [dict(name='B4', stock=4, origin=[0,194,p.base_height], size=[1000,97,p.rear_rise]),
                   dict(name='B5b', stock=5, origin=[1000,194,p.base_height], size=[97,97,p.rear_rise])]
    result += [dict(name='B5c', stock=5, origin=[0,0,z-9], size=[97,291,9], role='crosspiece'),
               dict(name='B5d', stock=5, origin=[951.5,0,z-9], size=[97,291,9], role='crosspiece')]
    return result


def render_construction(p, output):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    from .model import WIRE_HOLE_DIAMETER, make_layout, wire_slots

    output.mkdir(parents=True,exist_ok=True)
    stock=boards(p)
    crosspieces=[b for b in stock if b.get('role')=='crosspiece']
    houses=make_layout(p)
    fig, axes = plt.subplots(4,1,figsize=(13,11.8),height_ratios=[3,3,1.45,2],layout='constrained')
    fig.suptitle('NORDIC ADVENT / 1097 × 291 mm modular wood base',fontsize=18)
    ax=axes[0]
    for board in stock:
        if board.get('role')=='crosspiece':
            continue
        x,y,z=board['origin']; w,d,t=board['size']
        raised=z==p.base_height
        ax.add_patch(Rectangle((x,y),w,d,facecolor='#e7c898' if raised else '#f3e7d3',edgecolor='#846c4f',lw=1.3))
        if board['name'] != 'B3':
            label = 'B4 over B3' if board['name']=='B4' else board['name']
            ax.text(x+w/2,y+5,label,ha='center',fontsize=8)
    for h in houses:
        x0,y0,x1,y1=h.bounds(p)
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,facecolor='white',alpha=.8,edgecolor='#8b9296'))
        ax.text(h.x,h.y,str(h.id),ha='center',va='center',fontsize=8)
    ax.set(xlim=(-8,1105),ylim=(-8,299),aspect='equal',xlabel='Width / mm',ylabel='Depth / mm · front below',title='Top view · roof outlines; numbers are drawing references only')
    ax=axes[1]
    ax.add_patch(Rectangle((0,0),p.width,p.depth,facecolor='#f3e7d3',edgecolor='#846c4f'))
    ax.hlines((97,194),0,1000,color='#846c4f',linestyle='--',lw=1)
    for board in crosspieces:
        x,y,_=board['origin']; w,d,_=board['size']
        ax.add_patch(Rectangle((x,y),w,d,facecolor=CROSSPIECE_COLOR,edgecolor='#846c4f'))
        ax.text(x+w/2,149,board['name'],ha='center',va='center',weight='bold')
    ax.axvline(1000,color='#846c4f',linestyle='--',lw=1)
    ax.text(500,150,'Open service space',ha='center',va='center',color='#594c40')
    ax.text(500,114,'Blue holes pass through a crosspiece',ha='center',va='center',color='#236d80')
    for h in houses:
        for dx,dy in wire_slots(h):
            x,y=h.x+dx,h.y+dy
            through_crosspiece=any(b['origin'][0]<x<b['origin'][0]+b['size'][0] for b in crosspieces)
            color='#236d80' if through_crosspiece else '#a79e90'
            ax.add_patch(Circle((x,y),WIRE_HOLE_DIAMETER/2,facecolor=color,edgecolor='none'))
    ax.set(xlim=(-8,1105),ylim=(-8,299),aspect='equal',xlabel='Width / mm',ylabel='Depth / mm · front below',
           title='Crosspieces below the deck · same orientation as top view')
    ax=axes[2]
    ax.add_patch(Rectangle((0,p.base_height-18),291,9,facecolor=CROSSPIECE_COLOR,edgecolor='#846c4f'))
    ax.add_patch(Rectangle((0,p.base_height-9),291,9,facecolor='#f3e7d3',edgecolor='#846c4f'))
    if p.rear_rise:
        ax.add_patch(Rectangle((194,p.base_height),97,p.rear_rise,facecolor='#e7c898',edgecolor='#846c4f'))
        ax.text(240,p.base_height+p.rear_rise+4,f'Rear surface: {p.base_height+p.rear_rise:g} mm',ha='center',fontsize=10)
    ax.axhline(0,color='#444',lw=1)
    ax.text(145.5,p.base_height-13.5,'9 mm crosspiece',ha='center',va='center',fontsize=9)
    ax.text(145.5,(p.base_height-18)/2,f'{p.base_height-18:g} mm modeled space below',ha='center',va='center',fontsize=8)
    ax.text(79,p.base_height+4,f'Main surface: {p.base_height:g} mm',ha='center',fontsize=10)
    ax.set(xlim=(-8,299),ylim=(-2,p.base_height+p.rear_rise+12),aspect='equal',xlabel='Front → back / mm',
           title='Side section through a crosspiece')
    ax=axes[3]; ax.axis('off')
    ax.text(.01,.98,'CUT LIST · five purchased 1000 × 97 × 9 mm boards',weight='bold',fontsize=12,va='top')
    ax.text(.01,.78,'B1–B3: full-length main deck     B4: full-length rear step\n'
            'B5: cut 291 mm (B5a), 97 mm (B5b), then two 291 mm lengths (B5c and B5d). Allow for saw kerf.\n'
            'Rotate B5a across the right end. Fit B5b above it at the rear.',fontsize=10,va='top',linespacing=1.5)
    ax.text(.01,.36,'B5c sits flush with the left end. B5d is centered on the X = 1000 mm seam.\n'
            'Use 3 × 14 mm wood screws from below. Mark wire holes before placing screws.\n'
            'Drill overlapping wire holes through the crosspiece too. Leave clearance below for the wires.',
            fontsize=10,va='top',linespacing=1.5,color='#555')
    for ext in ('png','svg'):
        fig.savefig(output/f'board-assembly.{ext}',dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    from .model import Parameters
    render_construction(Parameters(),Path('outputs/base'))
