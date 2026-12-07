"""Printable check sheet (PDF, one A4 landscape page per section) drawn from the delivered DXF files.

python dxf_check_sheet.py <dxf dir> <out.pdf>
"""
import sys, glob, os, numpy as np, ezdxf, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
d, outp = sys.argv[1:3]
col = {'SCAN_measured': ('k', '-', 0.9), 'INFILL_inferred': ('r', '--', 0.9), 'FIXINGS': ('g', '-', 1.1), 'REFERENCE': ('0.55', ':', 0.7)}
files = sorted(glob.glob(os.path.join(d, '*.dxf')), key=lambda f: (not os.path.basename(f).startswith('LONG'), f))
with PdfPages(outp) as pdf:
    for f in files:
        doc = ezdxf.readfile(f); msp = doc.modelspace()
        fig = plt.figure(figsize=(11.69, 8.27)); ax = fig.add_axes([0.06, 0.08, 0.92, 0.78])
        for e in msp:
            L = e.dxf.layer
            if e.dxftype() == 'LWPOLYLINE': P = np.array([(p[0], p[1]) for p in e.get_points()])
            elif e.dxftype() == 'LINE': P = np.array([[e.dxf.start.x, e.dxf.start.y], [e.dxf.end.x, e.dxf.end.y]])
            elif e.dxftype() == 'TEXT' and len(e.dxf.text) < 30:
                ax.text(e.dxf.insert.x, e.dxf.insert.y, e.dxf.text, fontsize=7, color='0.3'); continue
            else: continue
            c, ls, lw = col[L]; ax.plot(P[:, 0], P[:, 1], color=c, ls=ls, lw=lw)
        long_ = os.path.basename(f).startswith('LONG')
        ax.set_aspect('equal'); ax.grid(lw=0.3)
        ax.set_xticks(np.arange(-1300, 1001, 100)); ax.set_yticks(np.arange(-300, 401, 50))
        ax.set_xlim(-1260 if long_ else -960, 320 if long_ else 960); ax.set_ylim(-310, 140)
        ax.tick_params(labelsize=6)
        ax.set_xlabel('DXF x = -Z mm (FORWARD IS TO THE LEFT; heel at x -11)' if long_ else 'DXF x = X mm across the van (exhaust side is -X)', fontsize=8)
        ax.set_ylabel('DXF y = Y mm (0 = floor panel underside)', fontsize=8)
        t = [e.dxf.text for e in msp if e.dxftype() == 'TEXT' and len(e.dxf.text) > 40][:2]
        fig.suptitle(os.path.basename(f) + '\n' + t[0] + '\n' + t[1], fontsize=8.5, y=0.97)
        ax.legend([Line2D([], [], color='k'), Line2D([], [], color='r', ls='--'), Line2D([], [], color='g'), Line2D([], [], color='0.55', ls=':')],
                  ['scan (measured)', 'infill (inferred, not measured)', 'seat fixing centreline and 12.5 hole edges', 'reference lines'], fontsize=7, loc='lower left')
        pdf.savefig(fig); plt.close(fig)
print('pages', len(files))
