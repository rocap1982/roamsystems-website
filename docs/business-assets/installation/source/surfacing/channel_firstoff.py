"""First-off spreader channels (T6 LWB scan): laser flat DXF, folded STEP, checks, brake sheet, 472 template.

python channel_firstoff.py <SCANNED_mesh.stl> <_legs.npy> <fixings.json> <out dir>
       --bd 10.5 --ri 8.33 --hmin 36 [--vee 50] [--t 5] [--ref RJTBC] [--cap1 H]

Inputs:
- _legs.npy is the as-cut leg top edges from leg_profiles.py (issue 2: 5mm band, Z 5..570, lowered 0.3mm).
- fixings.json gives the bolt row X and hole Z.
- --bd is the bend deduction per 90 deg. The flat is sum of outside flanges - 2 x BD.
- --ri is the inside radius, used for the folded model only.
- --hmin is the shortest leg allowed (the die's minimum flange). It sets the web: web outside face Y =
  lowest leg top edge on that channel - hmin.
- --cap1 optionally caps the leg folded FIRST: the leg with the lower maximum height. That leg stands next
  to the punch on the second bend.

Frame: X across, Y up (0 = floor panel underside), Z forward.
Flat DXF axes: DXF x = Z - Z0 (forward to the right), DXF y = X across. It is seen from above, with the
channel inside face towards the viewer: fold both legs UP to make the part. The holes are on the bolt
row. The DXF holds the outline and holes only, with no bend lines.
"""
import argparse, os, json, numpy as np, trimesh, ezdxf
import cadquery as cq
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ap = argparse.ArgumentParser()
for a in ('scan', 'legs', 'fix', 'out'): ap.add_argument(a)
ap.add_argument('--bd', type=float, required=True)
ap.add_argument('--ri', type=float, required=True)
ap.add_argument('--hmin', type=float, required=True)
ap.add_argument('--vee', type=float, default=50.0)
ap.add_argument('--t', type=float, default=5.0)
ap.add_argument('--width', type=float, default=100.0)
ap.add_argument('--hole', type=float, default=14.0)
ap.add_argument('--ref', default='RJTBC')
ap.add_argument('--cap1', type=float, default=None)
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
T, BD, RI, HMIN, WID = A.t, A.bd, A.ri, A.hmin, A.width
legs = np.load(A.legs, allow_pickle=True).item()
fx = json.load(open(A.fix))
mesh = trimesh.load(A.scan)
SIDES = [('minusX_exhaust_side', 'EXHside', -1), ('plusX', 'OPPside', +1)]
report = {}


def edge(key):
    p = legs[key]['poly']
    z, y = -p[:, 0], p[:, 1]
    o = np.argsort(z)
    return z[o], y[o]


SUB = {}
def surface_pts(xlo, xhi, zlo, zhi, ylo=-135.0, yhi=20.0, step=1.0):
    """Scanned surface points in a box, from planes of constant X every `step` mm."""
    key = (np.sign(xlo + xhi))
    if key not in SUB:
        c = mesh.triangles_center
        k = (np.abs(c[:, 0]) > 470) & (np.abs(c[:, 0]) < 640) & (np.sign(c[:, 0]) == key) & (c[:, 2] > -30) & (c[:, 2] < 600)
        SUB[key] = mesh.submesh([np.where(k)[0]], append=True)
    m = SUB[key]
    out = []
    for x in np.arange(xlo, xhi + 1e-6, step):
        for a, b in trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0]):
            n = max(2, int(np.ceil(np.linalg.norm(b - a) / 0.25)) + 1)
            p = a + (b - a) * np.linspace(0, 1, n)[:, None]
            k = (p[:, 1] >= ylo) & (p[:, 1] <= yhi) & (p[:, 2] >= zlo) & (p[:, 2] <= zhi)
            if k.any(): out.append(p[k])
    return np.vstack(out) if out else np.zeros((0, 3))


for side, tag, s in SIDES:
    xc = s * fx['row_half_spacing']
    holes = sorted(z for sd, n, d, x, z in fx['fixings'] if np.sign(x) == s)
    zi, yi = edge(f'{side}_inboard'); zo, yo = edge(f'{side}_outboard')
    Z0, Z1 = zi[0], zi[-1]
    holes = [z for z in holes if Z0 + 15 < z < Z1 - 15]
    W = min(yi.min(), yo.min()) - HMIN                      # web outside face
    Hi, Ho = yi - W, yo - W                                  # outside leg heights
    first = 'inboard' if Hi.max() <= Ho.max() else 'outboard'
    if A.cap1 is not None:
        if first == 'inboard': Hi = np.minimum(Hi, A.cap1)
        else: Ho = np.minimum(Ho, A.cap1)
    # inboard leg lies towards X 0: in the flat its edge is at y = xc - s*(...)
    xin, xout = xc - s * WID / 2, xc + s * WID / 2          # outer faces
    ui = xc - s * (WID / 2 + Hi - BD)
    uo = xc + s * (WID / 2 + Ho - BD)
    outline = [(z, u) for z, u in zip(zi, ui)] + [(z, u) for z, u in zip(zo[::-1], uo[::-1])]
    ys = [u for _, u in outline]; ymin = min(ys)
    flat = [(z - Z0, u - ymin) for z, u in outline]
    hole_xy = [(z - Z0, xc - ymin) for z in holes]
    name = f"{int(T)}mm-MS-{A.ref}-sprdr-{tag}-1no"
    assert len(name) <= 32, name
    doc = ezdxf.new('R2010'); doc.header['$INSUNITS'] = 4
    msp = doc.modelspace()
    msp.add_lwpolyline(flat, close=True)
    for p in hole_xy: msp.add_circle(p, A.hole / 2)
    doc.saveas(os.path.join(A.out, name + '.dxf'))

    # read the flat back and recover the leg heights it will fold to
    d2 = ezdxf.readfile(os.path.join(A.out, name + '.dxf'))
    pl = [e for e in d2.modelspace() if e.dxftype() == 'LWPOLYLINE'][0]
    pts = np.array([(p[0], p[1]) for p in pl.get_points()])
    nI = len(zi)
    back_i = np.abs(pts[:nI, 1] + ymin - xc) - WID / 2 + BD + W
    back_o = np.abs(pts[nI:, 1] + ymin - xc) - WID / 2 + BD + W
    err = max(np.abs(back_i - (Hi + W)).max(), np.abs(back_o - (Ho + W)[::-1]).max())

    # folded model: U with bend radii, legs cut to the profile
    a, b = sorted([xin, xout]); ytop = 40.0
    box = lambda x0, x1, y0, y1, z0, z1: cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    U = box(a, b, W, ytop, Z0, Z1).cut(box(a + T, b - T, W + T, ytop + 5, Z0 - 1, Z1 + 1))
    U = cq.Solid(U.wrapped) if not isinstance(U, cq.Solid) else U
    def zedges(x, y):
        return [e for e in U.Edges() if abs(e.Center().x - x) < 1e-3 and abs(e.Center().y - y) < 1e-3]
    U = U.fillet(RI + T, zedges(a, W) + zedges(b, W))
    U = U.fillet(RI, zedges(a + T, W + T) + zedges(b - T, W + T))
    for key, H, xface in ((f'{side}_inboard', Hi, xin), (f'{side}_outboard', Ho, xout)):
        zz = zi if 'inboard' in key else zo
        prof = [(W + h, z) for z, h in zip(zz, H)]
        prof = [(prof[0][0], Z0 - 1)] + prof + [(prof[-1][0], Z1 + 1), (ytop + 10, Z1 + 1), (ytop + 10, Z0 - 1)]
        x0 = min(xface, xface + np.sign(xc - xface) * T) - 1
        cut = cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(prof).close().extrude(T + 2).val()
        U = U.cut(cut)
    for z in holes:
        U = U.cut(cq.Solid.makeCylinder(A.hole / 2, T + 2, cq.Vector(xc, W - 1, z), cq.Vector(0, 1, 0)))
    cq.exporters.export(cq.Workplane().add(U), os.path.join(A.out, name + '_FOLDED.step'))
    vol = U.Volume()

    # clash check: anything scanned inside the channel footprint, above Y -135, lower than the web inside
    P = surface_pts(a + T + 0.5, b - T - 0.5, Z0, Z1, ylo=-135, yhi=20, step=2.0)
    old = np.array([[e[0], e[1]] for e in fx['bolt_ends'] if np.sign(e[0]) == s])
    far = np.ones(len(P), bool)
    for ox, oz in old: far &= np.hypot(P[:, 0] - ox, P[:, 2] - oz) > 15
    gap_int = float(P[far, 1].min() - (W + T))
    gap_old = float(P[~far, 1].min() - (W + T)) if (~far).any() else None
    under = surface_pts(a, b, Z0, Z1, ylo=W - 30, yhi=W + T, step=2.0)

    # crush tubes: web inside face up to the floor. Old nuts hide the floor right at holes 1-2, so the floor
    # is read as the median of a ring r 11..16 round the hole (p10-p90 spread reported). Cut to suit.
    tubes = []
    for z in holes:
        Q = surface_pts(xc - 17, xc + 17, z - 17, z + 17, ylo=-135, yhi=20, step=1.0)
        r = np.hypot(Q[:, 0] - xc, Q[:, 2] - z); R = Q[(r >= 11) & (r <= 16), 1]
        fl = float(np.median(R))
        tubes.append(dict(z=z, floor=fl, p10=float(np.percentile(R, 10)), p90=float(np.percentile(R, 90)),
                          tube=fl - (W + T)))
    # back-gauge points: where the leg edge stays within 0.6mm over +/-10mm of Z, nearest each end
    def gauge(z, H):
        zz = np.arange(np.ceil(z[0]) + 10, np.floor(z[-1]) - 10 + 1e-6, 1.0)
        hh = np.interp(zz, z, H); out = []
        ok = [i for i in range(len(zz)) if np.ptp(np.interp(np.arange(zz[i] - 10, zz[i] + 10.01, 1.0), z, H)) <= 0.6]
        for target in (z[0] + 50, z[-1] - 50):
            if ok:
                i = min(ok, key=lambda j: abs(zz[j] - target))
                out.append((float(zz[i]), float(hh[i]), float(hh[i] - BD / 2)))
        return out
    report[tag] = dict(name=name, web_outside_Y=round(W, 2), web_inside_Y=round(W + T, 2),
                       Z=(float(Z0), float(Z1)), holes_Z=holes, folded_first=first,
                       H_inboard=(round(float(Hi.min()), 1), round(float(Hi.max()), 1)),
                       H_outboard=(round(float(Ho.min()), 1), round(float(Ho.max()), 1)),
                       flat_width_max=round(max(ys) - ymin, 2), flat_length=round(Z1 - Z0, 2),
                       readback_err=round(float(err), 4), folded_volume_mm3=round(vol, 0),
                       clash_gap_interior=round(gap_int, 1),
                       clash_gap_old_bolt_ends=None if gap_old is None else round(gap_old, 1),
                       pts_below_web_inside=int(len(under)), tubes=tubes,
                       gauge_inboard=gauge(zi, Hi), gauge_outboard=gauge(zo, Ho),
                       fold_line_from_centre=round(WID / 2 - BD / 2, 2))
    report[tag]['_plot'] = dict(zi=zi, Hi=Hi, zo=zo, Ho=Ho, W=W, flat=flat, holes=hole_xy, xc=xc, ymin=ymin,
                                Z0=Z0, yi=yi, yo=yo)

# ---------- check sheet + brake sheet (PDF, A4 landscape pages) ----------
pdf = PdfPages(os.path.join(A.out, '0_check_and_brake_sheet.pdf'))
for tag, R in report.items():
    p = R['_plot']
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.suptitle(f"{R['name']}   FIRST-OFF, PROVISIONAL   5mm mild steel, {int(A.vee)} vee, BD {BD} per 90 deg, "
                 f"shortest leg {HMIN}", fontsize=10, x=0.02, ha='left')
    ax = fig.add_axes([0.05, 0.52, 0.9, 0.38])
    f = np.array(p['flat'] + [p['flat'][0]]); ax.plot(f[:, 0], f[:, 1], 'k-', lw=1)
    for hx, hy in p['holes']: ax.add_patch(plt.Circle((hx, hy), A.hole / 2, fill=False, color='k', lw=0.8))
    cy = p['xc'] - p['ymin']
    for sgn in (-1, 1):
        ax.axhline(cy + sgn * R['fold_line_from_centre'], color='r', ls='--', lw=0.7)
    ax.axhline(cy, color='0.6', ls='-.', lw=0.5)
    ax.text(2, cy + R['fold_line_from_centre'] + 2, f"fold lines (red, NOT in the laser DXF): "
            f"{R['fold_line_from_centre']} each side of the hole centreline", fontsize=7, color='r')
    for hx, hy in p['holes']: ax.text(hx, hy - 14, f"Z{hx + p['Z0']:.0f}", fontsize=6, ha='center')
    ax.set_aspect('equal'); ax.set_title('Flat blank, seen from the inside face (fold both legs UP). '
                                         'x = along the van, forward to the right; y = across', fontsize=8)
    ax.tick_params(labelsize=6); ax.grid(alpha=0.2)
    ax2 = fig.add_axes([0.05, 0.08, 0.55, 0.36])
    ax2.plot(p['zi'], p['Hi'], 'b-', lw=1, label=f"inboard leg (X {p['xc'] - np.sign(p['xc']) * 50:+.0f})")
    ax2.plot(p['zo'], p['Ho'], 'g-', lw=1, label=f"outboard leg (X {p['xc'] + np.sign(p['xc']) * 50:+.0f})")
    ax2.axhline(HMIN, color='r', lw=0.6, ls=':'); ax2.text(p['Z0'], HMIN + 1, f'shortest leg {HMIN}', fontsize=6, color='r')
    for z in R['holes_Z']: ax2.axvline(z, color='0.5', lw=0.5, ls='--')
    ax2.set_xlabel('Z (mm forward of datum)', fontsize=7); ax2.set_ylabel('outside leg height above web underside', fontsize=7)
    ax2.legend(fontsize=6); ax2.tick_params(labelsize=6); ax2.grid(alpha=0.2)
    ax2.set_title(f"Leg heights. Web underside at Y {R['web_outside_Y']} (floor panel underside = 0)", fontsize=8)
    tx = fig.add_axes([0.63, 0.04, 0.36, 0.44]); tx.axis('off')
    lines = [f"Fold FIRST: {R['folded_first']} leg (it stands by the 472 on bend 2)",
             f"Outside leg heights: inboard {R['H_inboard'][0]}-{R['H_inboard'][1]}",
             f"                     outboard {R['H_outboard'][0]}-{R['H_outboard'][1]}",
             f"Flat {R['flat_length']} long x {R['flat_width_max']} max; holes {A.hole:.0f} dia",
             f"Fold lines {R['fold_line_from_centre']} each side of the hole line",
             f"DXF read back vs design: {R['readback_err']} mm",
             f"Lowest scan inside the channel: {R['clash_gap_interior']} above web",
             (f"  old bolt ends (removed): {R['clash_gap_old_bolt_ends']} above" if R['clash_gap_old_bolt_ends'] is not None else ''),
             f"Scan within 30mm below the web: {R['pts_below_web_inside']} points",
             "Crush tubes, web inside to floor (ring r11-16 median):"]
    lines += [f"  Z{tb['z']:.0f}: {tb['tube']:.1f}  (floor {tb['p10']:.1f}..{tb['p90']:.1f})"
              + ('  STEPPED, cut to suit' if tb['p90'] - tb['p10'] > 5 else '') for tb in R['tubes']]
    lines += ["Back gauge points (edge level +/-0.3 over 20mm):",
              "  leg       Z     height  edge-to-fold"]
    for nm in ('gauge_inboard', 'gauge_outboard'):
        for z, h, g in R[nm]:
            lines.append(f"  {nm[6:]:9s} {z:4.0f}  {h:6.1f}  {g:6.1f}")
    lines += ["After folding measure: web outside width, and",
              "each leg's height at its gauge points.",
              "Those numbers give the true BD for 5mm/50 vee."]
    tx.text(0, 1, '\n'.join(l for l in lines if l), va='top', fontsize=7, family='monospace')
    pdf.savefig(fig); fig.savefig(os.path.join(A.out, f'0_check_{tag}.png'), dpi=130); plt.close(fig)
pdf.close()

# ---------- 1:1 template for the 472 punch, end of bend 2 ----------
def section(H1, H2, ang=90.0):
    """Channel at the end of bend 2. Origin = punch tip on the inside of the bend. Returns inner/outer lines."""
    half = np.radians((180 - ang) / 2)                       # each side rises by this from horizontal
    s0 = -(1 / np.sin(np.radians(ang / 2)) - 1) * RI          # inner virtual sharp below the tip
    S = np.array([0, s0])
    dw = np.array([np.cos(half), np.sin(half)])              # web direction (to the first leg)
    d2 = np.array([-np.cos(half), np.sin(half)])             # second flange direction
    n_in_w = np.array([-dw[1], dw[0]])                       # web normal, into the channel
    bi = WID - 2 * T
    P = S + bi * dw                                          # inner sharp, bend 1
    dl = n_in_w                                              # first leg direction (towards the punch)
    lines = {}
    lines['leg1_in'] = np.array([P, P + (H1 - T) * dl])
    lines['leg1_out'] = lines['leg1_in'] + T * dw
    lines['web_in'] = np.array([S, P]); lines['web_out'] = lines['web_in'] - T * n_in_w
    lines['fl2_in'] = np.array([S, S + (H2 - T) * d2])
    lines['fl2_out'] = lines['fl2_in'] + T * np.array([-d2[1], d2[0]])   # away from the punch
    return lines

def template(ax, mir):
    X0, Y0 = -110, -95
    ax.set_xlim(X0, X0 + 210); ax.set_ylim(Y0, Y0 + 297); ax.axis('off')
    f = -1 if mir else 1
    Hs = [100, 105, 110, 115, 120]
    for ang, ls, lw in ((90.0, '-', 0.9), (87.0, ':', 0.6)):
        L = section(max(Hs), 120, ang)
        for k, v in L.items():
            ax.plot(f * v[:, 0], v[:, 1], 'k', ls=ls, lw=lw)
        if ang == 90.0:
            P, dl = L['leg1_in'][0], (L['leg1_in'][1] - L['leg1_in'][0]) / (max(Hs) - T)
            for H in Hs:
                q = P + (H - T) * dl; q2 = q + T * np.array([dl[1], -dl[0]])
                ax.plot([f * q[0], f * q2[0]], [q[1], q2[1]], 'r', lw=0.8)
                ax.text(f * (q2[0] + 1.5) - (6 if mir else 0), q2[1] - 1, f'{H}', fontsize=6, color='r')
    ax.plot([0, 0], [-8, 150], color='b', lw=0.5, ls='-.')
    ax.plot([-6, 6], [0, 0], 'b', lw=0.8); ax.plot([0, 0], [-6, 6], 'b', lw=0.8)
    ax.text(2, -9, 'PUNCH TIP HERE', fontsize=7, color='b')
    ax.text(1.5 * f - (4 if mir else 0), 20, 'vertical: parallel to the tang / ram stroke', fontsize=6, color='b',
            rotation=90, va='bottom')
    for x0, y0, dx, dy in ((X0 + 10, Y0 + 12, 100, 0), (X0 + 10, Y0 + 12, 0, 100)):
        ax.plot([x0, x0 + dx], [y0, y0 + dy], 'k', lw=1.2)
    ax.text(X0 + 14, Y0 + 15, '100mm: check this measures 100 both ways (print at 100%, "actual size")', fontsize=6)
    need = {k: (v['H_inboard'][1] if v['folded_first'] == 'inboard' else v['H_outboard'][1]) for k, v in report.items()}
    txt = (f"472 GOOSENECK CLEARANCE TEMPLATE  1:1  (A4 portrait)  {'PAGE 2: MIRRORED' if mir else 'PAGE 1'}\n"
           f"5mm mild steel, {int(A.vee)} vee, channel 100 outside, inside radius {RI}\n"
           "Section at the END of bend 2. Hold against the END FACE of the 472 with the tip on\n"
           "the cross and the dash-dot line parallel to the tang. Use the page whose first leg\n"
           "is on the throat side of the punch as you look at it.\n"
           "Solid = 90 deg. Dotted = 87 deg (overbend for springback).\n"
           "Red ticks = outside height of the leg folded FIRST. The tallest tick the punch\n"
           "stays clear of (dotted line too) is the most that leg can be. The punch must\n"
           "also stay clear of the second flange.\n"
           f"Needed: EXH side {need['EXHside']}, OPP side {need['OPPside']} (shortest leg {HMIN}).")
    ax.text(X0 + 8, Y0 + 290, txt, fontsize=6.5, va='top', family='monospace')

with PdfPages(os.path.join(A.out, '0_472_clearance_template_A4_print_actual_size.pdf')) as tp:
    for mir in (False, True):
        fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4)); ax = fig.add_axes([0, 0, 1, 1])
        template(ax, mir); tp.savefig(fig)
        if not mir: fig.savefig(os.path.join(A.out, '0_472_template_preview.png'), dpi=110)
        plt.close(fig)

for R in report.values(): R.pop('_plot')
json.dump(report, open(os.path.join(A.out, 'report.json'), 'w'), indent=1, default=float)
print(json.dumps(report, indent=1, default=float))
