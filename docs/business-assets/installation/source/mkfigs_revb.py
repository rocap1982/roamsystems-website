"""Revision B version of figure 4 (7 December 2026).

Revision A's figure 4 said "move the seat forward for more head clearance".
The measured T6 LWB roof (17/11/2026) has a roof rib above the seat that is the
lowest point over the head, and moving forward does not increase clearance to
it. Figure 4 is redrawn from the Revision A schematic with a roof rib added and
the arrow note limited to the D pillar. Figure 3 is unchanged from Revision A.

Run: python mkfigs_revb.py   (writes into ../figures)
"""
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'figures')
F = os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSans.ttf')
FB = os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSans-Bold.ttf')
def font(sz, b=False): return ImageFont.truetype(FB if b else F, sz)

# ---------- figure 4: schematic side view ----------
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
ax.set_xlim(0, 180); ax.set_ylim(-12, 110); ax.axis('off'); ax.set_aspect('equal')
lw = 1.6
ax.plot([0, 150], [10, 10], 'k', lw=lw * 1.4)                      # floor
ax.plot([150, 150], [10, 4], 'k', lw=lw * 1.4)                     # lip drop
ax.plot([152, 156, 158], [4, 55, 92], 'k', lw=lw)                  # rear door outer
ax.plot([0, 150, 158], [96, 96, 92], 'k', lw=lw * 1.4)             # roof
ax.add_patch(Polygon([[142, 96], [149.5, 96], [151.5, 40], [146, 40]], closed=True, fc='0.88', ec='k', lw=1, ls='--'))  # D pillar
ax.text(112, 101, 'D pillar (rear structural pillar,\nat each side of the van)', ha='center', va='bottom', fontsize=8)
ax.annotate('', xy=(145, 90), xytext=(126, 101), arrowprops=dict(arrowstyle='-', lw=0.8))
# roof rib above the seated head
ax.add_patch(Rectangle((116, 92.2), 12, 3.8, fc='0.75', ec='k', lw=1))
ax.text(48, 99.5, 'Roof rib: can be the lowest\npoint above the head', fontsize=8, ha='center', va='bottom')
ax.annotate('', xy=(117, 94.5), xytext=(70, 101.5), arrowprops=dict(arrowstyle='-', lw=0.8))
ax.add_patch(Rectangle((152.5, 58), 3, 26, fc='white', ec='k', lw=1))   # rear window
ax.text(164, 71, 'Rear\nwindow', fontsize=8, va='center')
ax.add_patch(Rectangle((92, 10), 44, 2.2, fc='0.6', ec='k', lw=1))      # ski
ax.text(100, 5.2, 'Ski base', fontsize=8, ha='center')
ax.plot([98, 98], [12.2, 38], 'k', lw=lw); ax.plot([132, 132], [12.2, 38], 'k', lw=lw)
ax.add_patch(Rectangle((94, 38), 40, 4, fc='0.9', ec='k', lw=1))        # seat base
ax.plot([132, 137], [42, 84], 'k', lw=lw * 1.5)                          # seat back
ax.add_patch(Rectangle((136.6, 68), 4, 7, fc='0.3', ec='k', lw=0.8, zorder=5))
ax.text(118, 60, 'Seat belt\nreel', fontsize=8, ha='right', va='center'); ax.annotate('', xy=(136.6, 70.5), xytext=(119, 61), arrowprops=dict(arrowstyle='-', lw=0.8))
ax.add_patch(Circle((128, 82), 5.2, fc='white', ec='k', lw=1.2))         # occupant
ax.plot([127, 124], [77, 46], 'k', lw=1.2); ax.plot([124, 104], [46, 45], 'k', lw=1.2); ax.plot([104, 102], [45, 14], 'k', lw=1.2)
ax.text(96, 84, 'Head must be clear of the D pillar,\nroof, roof rib and fittings', fontsize=8, ha='right', va='center')
ax.annotate('', xy=(123, 83), xytext=(97, 84), arrowprops=dict(arrowstyle='->', lw=0.9))
ax.plot([136, 136], [10, -4], 'k', lw=0.7); ax.plot([150, 150], [4, -4], 'k', lw=0.7)
ax.annotate('', xy=(136, -2), xytext=(150, -2), arrowprops=dict(arrowstyle='<->', lw=0.9))
ax.text(143, -9, 'Seat position: heel to lip,\nnot less than 80mm', fontsize=8, ha='center', va='center')
ax.text(136, 14.5, 'Heel', fontsize=8, ha='center'); ax.text(159, 1, 'Lip of van', fontsize=8, va='center')
ax.annotate('', xy=(140.6, 71.5), xytext=(152.5, 71.5), arrowprops=dict(arrowstyle='<->', lw=0.9), zorder=6)
ax.text(170, 52, 'Reel to window:\nat least 20mm,\ndoors closed', fontsize=8, va='center'); ax.annotate('', xy=(149, 71), xytext=(169, 54), arrowprops=dict(arrowstyle='-', lw=0.8))
ax.annotate('', xy=(26, 24), xytext=(70, 24), arrowprops=dict(arrowstyle='->', lw=1.6))
ax.text(48, 29, 'Moving the seat forward gives more clearance\nfrom the D pillar, not necessarily from the roof', fontsize=8.5, ha='center')
ax.text(8, 14, 'Van floor', fontsize=8); ax.text(8, 90, 'Roof', fontsize=8)
ax.text(0, -10.5, 'Schematic side view. Not to scale.', fontsize=8, style='italic')
fig.savefig(os.path.join(OUT, 'fig4_side_view_revB.png'), bbox_inches='tight', pad_inches=0.1); plt.close(fig)
print('revB figs ok')
