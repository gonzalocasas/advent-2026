"""Creates standalone PNG diagrams from layout.json (matplotlib only)."""
import json
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
P=Path(__file__).resolve().parent
data=json.loads((P/'layout.json').read_text())
houses=data['houses']
fig,ax=plt.subplots(figsize=(15,5.1));fig.patch.set_facecolor('#f6f5f1');ax.set_facecolor('#f6f5f1')
ax.add_patch(Rectangle((0,0),1100,320,facecolor='#eeeeea',edgecolor='#9e9f9d',lw=2))
for h in houses:
 x,y,w,d=h['x'],h['y'],h['w'],h['d']
 ax.add_patch(Rectangle((x-w/2,y-d/2),w,d,facecolor='#ccb590' if h['tint']=='oak' else '#faf9f5',edgecolor='#77674f',lw=1.2))
 ax.plot([x,x],[y-d/2,y+d/2],color='#a88e6e',lw=1.25) if h['roof']=='gable' else None
 ax.text(x,y,str(h['id']).zfill(2),fontsize=9,ha='center',va='center',color='#313131',fontweight='bold')
ax.set_xlim(-25,1125);ax.set_ylim(-20,345);ax.set_aspect('equal');ax.set_xticks(range(0,1101,100));ax.set_yticks(range(0,321,40));ax.grid(alpha=.12)
ax.set_title('NORDIC ADVENT VILLAGE  /  V0.1  /  PLAN — 24 HOUSES',loc='left',fontsize=14,fontweight='bold',pad=17)
ax.set_xlabel('Shelf width (mm)'); ax.set_ylabel('Depth (mm)  ·  front at bottom');fig.tight_layout();fig.savefig(P/'plan.png',dpi=180);plt.close(fig)

fig=plt.figure(figsize=(15,6.3),facecolor='#22272b');ax=fig.add_subplot(111,projection='3d',computed_zorder=False)
ax.set_facecolor('#22272b')
base=[[0,0,0],[1100,0,0],[1100,320,0],[0,320,0]]
ax.add_collection3d(Poly3DCollection([base],facecolors='#f5f4f0',edgecolors='#d3d2cd',linewidths=.5))
for h in houses:
 x,y,w,d=h['x'],h['y'],h['w'],h['d']; z0=12; z1=z0+h['wall_h'];z2=z1+h['roof_h'];a=x-w/2;b=x+w/2;c=y-d/2;e=y+d/2
 faces=[[(a,c,z0),(b,c,z0),(b,c,z1),(a,c,z1)],[(b,c,z0),(b,e,z0),(b,e,z1),(b,c,z1)],[(a,e,z0),(a,c,z0),(a,c,z1),(a,e,z1)],[(b,e,z0),(a,e,z0),(a,e,z1),(b,e,z1)]]
 col='#c5a981' if h['tint']=='oak' else '#f5f1e8'
 ax.add_collection3d(Poly3DCollection(faces,facecolors=col,edgecolors='#aa967d',linewidths=.24,zorder=5))
 if h['roof']=='gable':
  m=(a+b)/2
  roof=[[(a,c,z1),(m,c,z2),(m,e,z2),(a,e,z1)],[(b,c,z1),(b,e,z1),(m,e,z2),(m,c,z2)],[(a,c,z1),(b,c,z1),(m,c,z2)],[(a,e,z1),(m,e,z2),(b,e,z1)]]
 else:roof=[[(a,c,z2),(b,c,z2),(b,e,z2),(a,e,z2)]]
 ax.add_collection3d(Poly3DCollection(roof,facecolors='#e8e4dc',edgecolors='#c6bfb4',linewidths=.4,zorder=6))
 # front facade window
 for xx in ([x-w*.2,x+w*.2] if w>55 else [x]):
  zz=z0+h['wall_h']*.40
  v=[(xx-5,c-.9,zz),(xx+5,c-.9,zz),(xx+5,c-.9,zz+16),(xx-5,c-.9,zz+16)]
  ax.add_collection3d(Poly3DCollection([v],facecolors='#ffd991',edgecolors='none',zorder=7))
ax.set(xlim=(0,1100),ylim=(-5,320),zlim=(0,230));ax.set_box_aspect((1100,360,235),zoom=.94)
ax.view_init(elev=23,azim=-72);ax.set_axis_off();fig.subplots_adjust(0,0,1,1)
fig.savefig(P/'massing.png',dpi=180,facecolor=fig.get_facecolor());plt.close(fig)
print('rendered previews')
