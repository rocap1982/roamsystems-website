"""Split the verified STEP into one file per surface body, byte-for-byte entity text (no re-approximation)."""
import sys, re
sys.path.insert(0,'.')
from step_text import *
src = sys.argv[1]
head, ents, order, tail = read(src)
types = {k: etype(v) for k,v in ents.items()}
R = {k: refs(v) for k,v in ents.items()}
referenced = set(c for v in R.values() for c in v)
roots = [k for k in order if k not in referenced]
def reach(starts):
    seen=set(); st=list(starts)
    while st:
        e=st.pop()
        if e in seen: continue
        seen.add(e); st.extend(R[e])
    return seen
rr = {r: reach([r]) for r in roots}
prods = {k: re.match(r"PRODUCT\(\s*'([^']*)'", ents[k]).group(1) for k in ents if types[k]=='PRODUCT'}
owner = {}
for r,s in rr.items():
    ps = [p for p in prods if p in s]
    sb = [k for k in s if types[k] in ('SHELL_BASED_SURFACE_MODEL','MANIFOLD_SOLID_BREP','GEOMETRIC_CURVE_SET')]
    owner[r] = ps
shared = [r for r in roots if not owner[r]]
print('roots', len(roots), 'shared', [types[r] for r in shared][:5])
# styled-item presentation roots reference the geometry, not the product: match by geometry
geom_of = {}
for p in prods:
    s = set()
    for r in roots:
        if p in owner[r]: s |= rr[r]
    geom_of[p] = s
for r in roots:
    if not owner[r]:
        g = [p for p in prods if rr[r] & set(k for k in geom_of[p] if types[k] in ('SHELL_BASED_SURFACE_MODEL','MANIFOLD_SOLID_BREP','GEOMETRIC_CURVE_SET'))]
        owner[r] = g
def write(sel_prods, path, desc):
    keep = set()
    for r in roots:
        if (not owner[r]) or any(p in sel_prods for p in owner[r]):
            keep |= rr[r]
    with open(path,'w',encoding='latin-1') as f:
        f.write(head.replace("FILE_DESCRIPTION(('Open CASCADE Model')", "FILE_DESCRIPTION(('%s')" % desc))
        f.write('\n')
        for k in order:
            if k in keep: f.write('#%d = %s\n' % (k, ents[k]))
        f.write(tail)
    nf = sum(1 for k in keep if types[k]=='ADVANCED_FACE')
    print(path, 'faces', nf, 'entities', len(keep))
groups = {
 'T6_LWB_underside_STEP_1_new_scan.step': ['Underside - new scan'],
 'T6_LWB_underside_STEP_2_first_scan.step': ['Underside - first scan (coarse)'],
 'T6_LWB_underside_STEP_3_infill_inferred.step': [p for p in prods.values() if p.startswith('Infill')],
 'T6_LWB_underside_STEP_4_fixings_and_references.step': [p for p in prods.values() if not p.startswith('Underside') and not p.startswith('Infill')],
}
inv = {v:k for k,v in prods.items()}
for path, names in groups.items():
    write(set(inv[n] for n in names), path, path[:-5])
