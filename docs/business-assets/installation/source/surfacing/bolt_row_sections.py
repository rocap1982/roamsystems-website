# Section through the T6 LWB underside model along each seat bolt row (X +/-557), holes as fitted and 35mm further back.
# Run: python bolt_row_sections.py <out.png>   (expects the closed2 read-back meshes in ../scan2)
import numpy as np, trimesh, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
D='../scan2'; out=sys.argv[1]
ms=[trimesh.load(f'{D}/T6_LWB_underside_closed2_readback_{i}.stl') for i in (1,2,3,4,5)]
HEEL=11.0; HOLES=[19,55,169,301,431,625]
fig,axs=plt.subplots(2,1,figsize=(15,9.5),dpi=110,sharex=True)
for ax,x,ttl in ((axs[0],557.0,'Bolt row opposite the exhaust (X +557)'),(axs[1],-557.0,'Bolt row on the exhaust side (X -557)')):
    for m in ms:
        seg=trimesh.intersections.mesh_plane(m,[1,0,0],[x,0,0])
        if len(seg): ax.add_collection(LineCollection(seg[:,:,[2,1]],colors='0.2',linewidths=1.3))
    ax.axhline(0,color='0.75',lw=0.6,ls=':')
    for k,h in enumerate(HOLES,1):
        z=HEEL+h; ax.plot([z,z],[-185,45],color='r',lw=1.4); ax.text(z,50,str(k),color='r',ha='center',fontsize=10,fontweight='bold')
        z2=z-35; ax.plot([z2,z2],[-185,25],color='b',lw=1,ls='--')
    ax.plot([HEEL,HEEL],[0,40],color='m',lw=2); ax.text(HEEL-4,30,'heel',color='m',ha='right',fontsize=9)
    ax.text(-110,-120,'Rear chassis\nsection',ha='center',fontsize=9)
    ax.text(270,-105,'Crossmember\n(about 65mm deep)',ha='center',fontsize=9)
    ax.text(660,-190,'Rear shock\nabsorber',ha='center',fontsize=9)
    ax.text(120,-35,'Floor panel',ha='center',fontsize=9); ax.text(500,-35,'Floor panel',ha='center',fontsize=9)
    ax.set_ylim(-215,70); ax.set_aspect('equal'); ax.grid(True,lw=0.25); ax.set_title(ttl,fontsize=11,loc='left')
    ax.set_ylabel('mm above floor\npanel underside')
axs[1].set_xlim(-235,720); axs[1].set_xlabel('mm forward (0 = scan datum; seat heel at 11)')
fig.suptitle('VW T6 LWB test van, underbody scan: section along each row of seat bolts\nRed = holes 1-6 as fitted (from the bolt ends in the scan).  Blue dashed = the same holes with the seat 35mm further back.',fontsize=11)
fig.savefig(out,bbox_inches='tight')
