"""Text-level STEP Part 21 reader: entities, references, per-face point bounds."""
import re, sys, numpy as np
REF = re.compile(r'#(\d+)')
def read(path):
    txt = open(path, encoding='latin-1').read()
    hs = txt.index('DATA;') + 5; he = txt.rindex('ENDSEC;')
    head, body, tail = txt[:hs], txt[hs:he], txt[he:]
    ents = {}; order = []
    i = 0; n = len(body); start = None; inq = False
    buf_start = 0
    # split on ';' outside quotes
    out = []; s = 0; q = False
    for m in re.finditer(r"[';]", body):
        c = m.group()
        if c == "'": q = not q
        elif not q:
            out.append(body[s:m.end()]); s = m.end()
    for st in out:
        st = st.strip()
        if not st.startswith('#'): continue
        k, v = st.split('=', 1)
        eid = int(k.strip()[1:]); v = v.strip()
        ents[eid] = v; order.append(eid)
    return head, ents, order, tail
def etype(v):
    m = re.match(r'([A-Z_0-9]+)\s*\(', v)
    return m.group(1) if m else '(complex)'
def refs(v): return [int(x) for x in REF.findall(re.sub(r"'[^']*'", "''", v))]
