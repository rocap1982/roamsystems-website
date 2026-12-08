"""Spreader check (07-08/12/2026): for a 100mm strip centred on each bolt row (X 507-607), the lowest
scanned structure, the rear chassis section face, and how a 100mm washer would sit at each hole
(bearing level, share of the disc within 2mm of it, deepest and highest surface inside the disc).
Run in the folder holding T6_LWB_underside_SCANNED_mesh.stl (light set): python spreader_check.py
"""
import trimesh, numpy as np, json
m=trimesh.load('T6_LWB_underside_SCANNED_mesh.stl')
# densify: sample points on the scan so thin walls are rasterised too
P,_=trimesh.sample.sample_surface(m, 6000000, seed=1)
HOLES=[(1,30.),(2,66.),(3,180.),(4,312.),(5,442.),(6,636.)]
g=2.0; X0,X1,Z0,Z1=380.,720.,-120.,760.
res={}
for sgn,side in ((-1,'-X exhaust side'),(1,'+X')):
    s=(sgn*P[:,0]>X0)&(sgn*P[:,0]<X1)&(P[:,2]>Z0)&(P[:,2]<Z1)&(P[:,1]>-135)&(P[:,1]<15)
    x=sgn*P[s,0]; z=P[s,2]; y=P[s,1]
    xi=((x-X0)/g).astype(int); zi=((z-Z0)/g).astype(int)
    H=np.full((int((Z1-Z0)/g)+1,int((X1-X0)/g)+1),np.nan)
    o=np.argsort(-y); H[zi[o],xi[o]]=y[o]          # lowest surface per cell (seen from below)
    zc=Z0+(np.arange(H.shape[0])+0.5)*g; xc=X0+(np.arange(H.shape[1])+0.5)*g
    ZZ,XX=np.meshgrid(zc,xc,indexing='ij')
    near_bolt=np.zeros_like(H,bool)
    for n,zh in HOLES: near_bolt|=np.hypot(XX-557,ZZ-zh)<20
    print('==',side)
    # 1. lowest structure under a 100mm strip centred on the row, holes 1-5 span
    strip=(XX>=507)&(XX<=607)
    for za,zb in [(-10,500),(0,120),(120,330),(330,500)]:
        sel=strip&(ZZ>=za)&(ZZ<=zb)&~near_bolt&np.isfinite(H)
        k=np.nanargmin(np.where(sel,H,np.inf))
        print('  strip X507-607, Z %4d..%4d: lowest scanned surface Y %.0f at X %.0f Z %.0f (cells %d)'%(za,zb,H.flat[k],XX.flat[k],ZZ.flat[k],sel.sum()))
    # 2. rear limit: rear chassis section front face, Z at several Y levels across the strip
    for yl in (-60,-80,-100):
        zs=[]
        for xv in (507,557,607):
            col=np.argmin(abs(xc-xv)); h=H[:,col]
            rear=(zc<20)&(h<yl)
            zs.append(zc[rear].max() if rear.any() else np.nan)
        print('  rear section: last Z with surface below Y %d at X 507/557/607 = %s'%(yl,np.round(zs,0)))
    # 3. 100mm washer footprint at each hole: local bearing level = median of ring 7-15mm round the hole
    for n,zh in HOLES:
        r=np.hypot(XX-557,ZZ-zh)
        ring=(r>8)&(r<16)&np.isfinite(H)
        lvl=np.nanmedian(H[ring]) if ring.any() else np.nan
        disc=(r<=50)
        cov=np.isfinite(H[disc]).mean()
        d=H[disc]-lvl
        bear=(np.abs(d)<=2).sum()/max(1,np.isfinite(d).sum())
        low=np.nanmin(d); kk=np.nanargmin(np.where(disc,H-lvl,np.inf))
        high=np.nanmax(d)
        print('  hole %d Z %3d: bearing level Y %5.1f | 100mm disc: scanned %3.0f%%, within 2mm of level %3.0f%% | deepest %+5.0f at (X %.0f, Z %.0f) | highest %+4.0f'%(
              n,zh,lvl,100*cov,100*bear,low,XX.flat[kk],ZZ.flat[kk],high))
    np.save('H_%s.npy'%('m' if sgn<0 else 'p'),H)
print('washer overlap: holes 1-2 centres 36mm apart; two 100mm washers overlap by 64mm')
