"""Top-edge profiles for the legs of a folded spreader channel under each seat bolt row (T6 LWB scan).

python leg_profiles.py <SCANNED_mesh.stl> <fixings.json> <out dir> [width 100] [max leg thickness 6] [z0 2] [z1 570]

Owner's scheme (08/12/2026): a folded channel on each side, centreline on the bolt row (X +/-557, half of
the 1113.96 seat hole centres, from the underbody centreline X 0); the legs are profiled to the underside
of the van so they contact it.

For each leg the band from its outer face inward by the maximum leg thickness is cut by planes 1mm apart.
At each 1mm of Z the profile is the LOWEST scanned surface across the band (the leg is cut square, so it
touches at the lowest point and must not go above it). Surfaces below Y -135 (exhaust) and above Y +20
(seen through gaps) are ignored. The result is eroded by +/-1mm in Z, simplified to 0.3mm and lowered
0.3mm, so the cut line never rises above the scanned surface. Z where no section has scan data is bridged
straight across, at the lower of the two ends, on a separate layer.

DXF axes as the longitudinal section files: DXF x = -Z, DXF y = Y (FORWARD IS TO THE LEFT). Sketch plane:
Right Plane offset to the leg's outer face X.
"""
import sys, os, json, numpy as np, trimesh, ezdxf
from shapely.geometry import LineString
from scipy.ndimage import minimum_filter1d
scan_p, fix_p, out = sys.argv[1:4]
W = float(sys.argv[4]) if len(sys.argv) > 4 else 100.0
TMAX = float(sys.argv[5]) if len(sys.argv) > 5 else 6.0
Z0 = float(sys.argv[6]) if len(sys.argv) > 6 else 2.0
Z1 = float(sys.argv[7]) if len(sys.argv) > 7 else 570.0
os.makedirs(out, exist_ok=True)
m = trimesh.load(scan_p); fx = json.load(open(fix_p))
ROW = fx['row_half_spacing']; HEEL = fx['heel_z']
FIX = [(n, z) for s, n, d, x, z in fx['fixings'] if x > 0]
zs = np.arange(Z0 - 5, Z1 + 5.001, 1.0)
def env(xface, inward):
    E = np.full(len(zs), np.inf)
    for k in range(int(TMAX) + 1):
        x = xface + inward * k
        seg = trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0])
        for a, b in seg:
            if max(a[1], b[1]) < -135 or min(a[1], b[1]) > 20: continue
            n = max(2, int(np.ceil(np.linalg.norm(b - a) / 0.25)) + 1)
            p = a + (b - a) * np.linspace(0, 1, n)[:, None]
            p = p[(p[:, 1] >= -135) & (p[:, 1] <= 20)]
            i = np.round(p[:, 2] - zs[0]).astype(int); ok = (i >= 0) & (i < len(zs))
            np.minimum.at(E, i[ok], p[ok, 1])
    return E
def bridge(E):
    have = np.isfinite(E); gaps = []
    if not have.any(): return E, gaps
    i = 0
    while i < len(E):
        if have[i]: i += 1; continue
        j = i
        while j < len(E) and not have[j]: j += 1
        lo = E[i - 1] if i > 0 else E[j]; hi = E[j] if j < len(E) else E[i - 1]
        E[i:j] = min(lo, hi); gaps.append((zs[i], zs[j - 1])); i = j
    return E, gaps
def to_poly(E):
    E = minimum_filter1d(E, 3)          # +/-1mm in Z
    k = (zs >= Z0) & (zs <= Z1)         # the channel's own length only
    q = np.c_[-zs[k], E[k]]
    s = np.asarray(LineString(q).simplify(0.3, preserve_topology=False).coords)
    s[:, 1] -= 0.3
    return s, E
results = {}
for sg, side in ((-1, 'minusX_exhaust_side'), (1, 'plusX')):
    row = sg * ROW
    for edge, xface, inward in (('inboard', row - sg * W / 2, sg), ('outboard', row + sg * W / 2, -sg)):
        E = env(xface, inward); raw = E.copy()
        E, gaps = bridge(E); poly, Ee = to_poly(E)
        key = '%s_%s' % (side, edge); results[key] = dict(xface=xface, inward=inward, zs=zs, E=Ee, raw=raw, gaps=gaps, poly=poly)
        doc = ezdxf.new('R2010', setup=True); doc.header['$INSUNITS'] = 4
        for nm, col, lt in [('LEG_PROFILE', 7, 'CONTINUOUS'), ('NO_SCAN_DATA_bridged', 1, 'CONTINUOUS'), ('FIXINGS', 3, 'CONTINUOUS'),
                            ('REFERENCE', 8, 'DASHDOT'), ('TEXT', 2, 'CONTINUOUS')]:
            doc.layers.add(nm, color=col, linetype=lt)
        msp = doc.modelspace()
        # split the profile into scanned and bridged pieces by Z
        inb = np.zeros(len(poly), bool)
        for a, b in gaps: inb |= (-poly[:, 0] >= a - 1) & (-poly[:, 0] <= b + 1)
        msp.add_lwpolyline([tuple(map(float, v)) for v in poly], dxfattribs={'layer': 'LEG_PROFILE'})
        for a, b in gaps:
            sel = (zs >= max(a - 1, Z0)) & (zs <= min(b + 1, Z1))
            if sel.sum() < 2: continue
            msp.add_lwpolyline([(float(-z), float(y) - 0.3) for z, y in zip(zs[sel], Ee[sel])], dxfattribs={'layer': 'NO_SCAN_DATA_bridged'})
        for n, z in FIX:
            msp.add_line((-z, 30), (-z, -130), dxfattribs={'layer': 'FIXINGS'})
            msp.add_text(str(n), height=7, dxfattribs={'layer': 'TEXT'}).set_placement((-z - 3, 34))
        msp.add_line((-Z1 - 30, 0), (-Z0 + 30, 0), dxfattribs={'layer': 'REFERENCE'})
        msp.add_line((-HEEL, 20), (-HEEL, -140), dxfattribs={'layer': 'REFERENCE'})
        msp.add_line((-Z0, 20), (-Z0, -140), dxfattribs={'layer': 'REFERENCE'}); msp.add_line((-Z1, 20), (-Z1, -140), dxfattribs={'layer': 'REFERENCE'})
        T = ['LEG TOP-EDGE PROFILE: %s leg of a %.0fmm channel on bolt row X %+.0f. Leg outer face X %+.0f.' % (edge.upper(), W, row, xface),
             'Profile = lowest scanned surface across the leg (any thickness up to %.0fmm), never above it. FORWARD IS TO THE LEFT.' % TMAX,
             'Sketch plane: Right Plane offset %.0fmm (to X %+.0f). DXF x = -Z, y = Y. Red = no scan data, bridged at the lower end.' % (abs(xface), xface)]
        for i, t in enumerate(T): msp.add_text(t, height=6 if i else 7, dxfattribs={'layer': 'TEXT'}).set_placement((-Z1 - 30, 70 - 12 * i))
        doc.saveas(os.path.join(out, 'LEG_%s_X%+04d_%s_%s.dxf' % (edge, round(xface), side, 'channel%d' % W)))
        sel = (zs >= Z0) & (zs <= Z1)
        print('%-28s face X %+5.0f: profile Y %6.1f to %5.1f over Z %.0f-%.0f; no-data gaps %s; polyline %d pts'
              % (key, xface, Ee[sel].min(), Ee[sel].max(), Z0, Z1, [(round(a), round(b)) for a, b in gaps if b >= Z0 and a <= Z1], len(poly)))
np.save(os.path.join(out, '_legs.npy'), results, allow_pickle=True)
