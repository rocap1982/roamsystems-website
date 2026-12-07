"""Light SolidWorks set: the scan meshes used by final_build.py, moved into the level model frame.

python export_sw_mesh.py <closed build prefix> <frame_corr.json> <out dir>
Writes <out>/T6_LWB_underside_SCANNED_mesh.stl (new scan + first scan where used) and
<out>/T6_LWB_underside_INFILL_inferred_mesh.stl (the three infill bodies), and prints each mesh's
distance to the matching STEP body's read-back mesh as a frame check.
"""
import sys, os, json, numpy as np, trimesh
from scipy.spatial import cKDTree
pre, framef, out = sys.argv[1:4]
M = np.array(json.load(open(framef))['M'])
def get(n):
    m = trimesh.load(pre + '_' + n + '_used.stl'); m.apply_transform(M); return m
def dev(a, rb, n=400000):
    ps, _ = trimesh.sample.sample_surface(a, n); pd, _ = trimesh.sample.sample_surface(rb, 6000000)
    d, _ = cKDTree(pd).query(ps); return np.percentile(d, [50, 99]).round(2)
parts = {}
for n, r in [('newscan', 1), ('firstscan', 2), ('infill_mirrored', 3), ('infill_continued', 4), ('infill_bestguess', 5)]:
    m = get(n); rb = trimesh.load(pre + '_readback_%d.stl' % r)
    print(n, len(m.faces), 'mesh to STEP body median, p99 (mm)', dev(m, rb), flush=True)
    parts[n] = m
sc = trimesh.util.concatenate([parts['newscan'], parts['firstscan']])
inf = trimesh.util.concatenate([parts['infill_mirrored'], parts['infill_continued'], parts['infill_bestguess']])
sc.export(os.path.join(out, 'T6_LWB_underside_SCANNED_mesh.stl'))
inf.export(os.path.join(out, 'T6_LWB_underside_INFILL_inferred_mesh.stl'))
print('scanned', len(sc.faces), 'infill', len(inf.faces))
