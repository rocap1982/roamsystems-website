"""DXF section profiles of the T6 LWB underside for sketching in SolidWorks.

python dxf_sections.py <SCANNED_mesh.stl> <INFILL_mesh.stl> <fixings.json> <out dir> [plate width mm]

With a plate width, also cuts both edges of a plate of that width centred on each bolt row.

Model frame (same as the light set): X across (0 = mirror plane, exhaust side -X), Y up (0 = floor
panel underside), Z forward (seat heel at Z 11). Millimetres.

Transverse sections (Z = each fixing centre): DXF x = model X, DXF y = model Y.
  -> sketch on a plane offset from the Front Plane by Z (towards +Z), insert at the sketch origin.
Longitudinal sections (X = each bolt row): DXF x = -Z, DXF y = model Y.
  -> sketch on a plane offset from the Right Plane by X, insert at the sketch origin.
  (In the SolidWorks Right view +Z points left, so forward is to the LEFT in these files.)
Every file carries the fixing centrelines and hole edges on layer FIXINGS: after inserting, they
must sit on the fixing axes from the fixings STEP. If they do not, the plane or the insert is wrong.
"""
import sys, os, json, numpy as np, trimesh, ezdxf
from shapely.geometry import LineString
scan_p, inf_p, fix_p, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
scan = trimesh.load(scan_p); inf = trimesh.load(inf_p)
fx = json.load(open(fix_p))
HEEL = fx['heel_z']; ROW = fx['row_half_spacing']; WALL = fx['member_inner_walls_x']
FIX = [(s, n, d, x, z) for s, n, d, x, z in fx['fixings']]
HOLE = 12.5
TOL = 0.2          # Douglas-Peucker tolerance on the section polylines, mm
MINLEN = 1.0       # drop section fragments shorter than this, mm

def chain(seg):
    """join plane-cut segments (n, 2, 3) into polylines by shared end points"""
    key = lambda v: tuple(np.round(v, 4))
    adj = {}
    for i, (a, b) in enumerate(seg):
        adj.setdefault(key(a), []).append((i, 1)); adj.setdefault(key(b), []).append((i, 0))
    used = np.zeros(len(seg), bool); lines = []
    def walk(i, end):
        pts = [seg[i][1 - end], seg[i][end]]; used[i] = True
        while True:
            nxt = [(j, e) for j, e in adj[key(pts[-1])] if not used[j]]
            if not nxt: return pts
            j, e = nxt[0]; used[j] = True; pts.append(seg[j][e])
    for i in range(len(seg)):
        if used[i]: continue
        fwd = walk(i, 1)
        back = []
        nxt = [(j, e) for j, e in adj[key(seg[i][0])] if not used[j]]
        if nxt:
            j, e = nxt[0]; back = walk(j, e)[1:]   # walk the other way from the start point
        lines.append(np.array(back[::-1] + fwd))
    return lines

def cut(mesh, origin, normal, to2d):
    seg = trimesh.intersections.mesh_plane(mesh, normal, origin)
    out_ = []
    for pl in chain(seg):
        q = to2d(np.asarray(pl))
        ls = LineString(q)
        if ls.length < MINLEN: continue
        s = ls.simplify(TOL, preserve_topology=False)
        out_.append(np.asarray(s.coords))
    return out_

def new_doc():
    doc = ezdxf.new('R2010', setup=True)
    doc.header['$INSUNITS'] = 4; doc.header['$MEASUREMENT'] = 1
    for name, col, lt in [('SCAN_measured', 7, 'CONTINUOUS'), ('INFILL_inferred', 1, 'DASHED'),
                          ('FIXINGS', 3, 'CONTINUOUS'), ('REFERENCE', 8, 'DASHDOT'), ('TEXT', 2, 'CONTINUOUS')]:
        doc.layers.add(name, color=col, linetype=lt)
    return doc

def add_polys(msp, polys, layer):
    n = 0
    for q in polys:
        msp.add_lwpolyline([tuple(map(float, v)) for v in q], dxfattribs={'layer': layer}); n += len(q) - 1
    return n

def txt(msp, s, x, y, h=6):
    msp.add_text(s, height=h, dxfattribs={'layer': 'TEXT'}).set_placement((x, y))

summary = []
# transverse: one per fixing station (both sides at once)
for st in sorted(set((n, d, z) for s, n, d, x, z in FIX)):
    n, d, z = st
    to2d = lambda P: P[:, [0, 1]]
    S_ = cut(scan, [0, 0, z], [0, 0, 1], to2d); I_ = cut(inf, [0, 0, z], [0, 0, 1], to2d)
    doc = new_doc(); msp = doc.modelspace()
    ns = add_polys(msp, S_, 'SCAN_measured'); ni = add_polys(msp, I_, 'INFILL_inferred')
    for x in (-ROW, ROW):
        msp.add_line((x, 40), (x, -120), dxfattribs={'layer': 'FIXINGS'})
        for e in (-HOLE / 2, HOLE / 2): msp.add_line((x + e, 5), (x + e, -5), dxfattribs={'layer': 'FIXINGS'})
    msp.add_line((-950, 0), (950, 0), dxfattribs={'layer': 'REFERENCE'})
    for w in WALL: msp.add_line((w, 60), (w, -300), dxfattribs={'layer': 'REFERENCE'})
    msp.add_line((0, 80), (0, -320), dxfattribs={'layer': 'REFERENCE'})
    txt(msp, 'TRANSVERSE SECTION AT FIXING %d: Z %.0f (%dmm forward of heel). Seen from the front looking rearward (SolidWorks Front view).' % (n, z, d), -950, 120, 8)
    txt(msp, 'Sketch plane: Front Plane offset %.0fmm towards +Z. DXF x = model X, y = model Y. Insert at sketch origin.' % z, -950, 105)
    txt(msp, 'White = scan (measured). Red dashed = infill (inferred, not measured). Green = fixing centrelines, 12.5 hole edges.', -950, 93)
    txt(msp, 'Y 0 = floor panel underside', 600, 4); txt(msp, '-X (exhaust side)', -900, 40); txt(msp, '+X', 860, 40)
    txt(msp, 'member inner wall X %.0f' % WALL[0], WALL[0] + 5, -295, 5); txt(msp, 'X %.0f' % WALL[1], WALL[1] + 5, -295, 5)
    fn = os.path.join(out, 'TRANS_Z%03d_fixing%d.dxf' % (round(z), n)); doc.saveas(fn)
    summary.append((os.path.basename(fn), ns, ni, S_, I_))
# longitudinal: one per bolt row, plus both edges of a plate of width PLATE centred on each row
PLATE = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
LONGS = []
for row, side in ((-ROW, 'minusX_exhaust_side'), (ROW, 'plusX')):
    LONGS.append((row, row, 'ON BOLT ROW X %+.0f (%s)' % (row, side.replace('_', ' ')), 'LONG_X%+04d_%s.dxf' % (round(row), side)))
    if PLATE:
        h = PLATE / 2; sg = np.sign(row)
        for x, edge in ((row - sg * h, 'inboard'), (row + sg * h, 'outboard')):
            LONGS.append((x, row, 'AT X %+.0f: %s EDGE OF A %.0fmm PLATE CENTRED ON BOLT ROW X %+.0f (%s)' % (x, edge.upper(), PLATE, row, side.replace('_', ' ')),
                          'LONG_X%+04d_%s_plate_%s_edge.dxf' % (round(x), side, edge)))
for x, row, what, name in LONGS:
    to2d = lambda P: np.c_[-P[:, 2], P[:, 1]]
    S_ = cut(scan, [x, 0, 0], [1, 0, 0], to2d); I_ = cut(inf, [x, 0, 0], [1, 0, 0], to2d)
    doc = new_doc(); msp = doc.modelspace()
    ns = add_polys(msp, S_, 'SCAN_measured'); ni = add_polys(msp, I_, 'INFILL_inferred')
    for s, n, d, fxx, z in FIX:
        if fxx != row: continue
        msp.add_line((-z, 40), (-z, -120), dxfattribs={'layer': 'FIXINGS'})
        for e in (-HOLE / 2, HOLE / 2): msp.add_line((-z + e, 5), (-z + e, -5), dxfattribs={'layer': 'FIXINGS'})
        txt(msp, str(n), -z - 3, 45, 7)
    msp.add_line((-1250, 0), (300, 0), dxfattribs={'layer': 'REFERENCE'})
    msp.add_line((-HEEL, 60), (-HEEL, -300), dxfattribs={'layer': 'REFERENCE'})
    txt(msp, 'heel Z %.0f' % HEEL, -HEEL + 3, -295, 5)
    txt(msp, 'LONGITUDINAL SECTION %s. Seen from +X (Right view): FORWARD IS TO THE LEFT.' % what, -1250, 120, 8)
    txt(msp, 'Sketch plane: Right Plane offset %.0fmm (to X %+.0f). DXF x = -Z, y = model Y. Insert at sketch origin.' % (abs(x), x), -1250, 105)
    txt(msp, 'White = scan (measured). Red dashed = infill (inferred, not measured). Green = fixings 1-6 of row X %+.0f (centrelines, 12.5 hole edges)%s.' % (row, '' if x == row else ', projected onto this plane'), -1250, 93)
    txt(msp, '<- FORWARD', -1200, 60, 8); txt(msp, 'Y 0 = floor panel underside', 100, 4)
    fn = os.path.join(out, name); doc.saveas(fn)
    summary.append((os.path.basename(fn), ns, ni, S_, I_))
for fn, ns, ni, S_, I_ in summary:
    print(fn, 'scan segments', ns, 'infill segments', ni)
np.save(os.path.join(out, '_preview.npy'), np.array([(fn, S_, I_) for fn, ns, ni, S_, I_ in summary], dtype=object), allow_pickle=True)
