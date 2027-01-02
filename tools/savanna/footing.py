"""every place he can stand, against what is drawn there: the height of the picture over each column, at the path, minus the height of the tile. python3.13 footing.py"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); sys.path.insert(0,'/home/claude/super-fungo/tools/savanna'); sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); import food; import sys,pickle,json,numpy as np,trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; from plan import *
X=pickle.load(open('/home/claude/work/sav/scene.pkl','rb')); V=[];F=[];b=0
for m in ('rock','bark','barkh'):
    for q in X['S'].get(m,[]): V.append(q['P']); F.append(q['F']+b); b+=len(q['P'])
R=RayMeshIntersector(trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False)); T=tops(); bad=0; rep=[]
for c in range(1,W-1):
    d=[]
    for fx in (.08,.3,.5,.7,.92):
        h=[]
        for dd in (-.25,0,.25):
            l,_,_=R.intersects_location([[c+fx,dd,60.]],[[0,0,-1.]],multiple_hits=False); g=float(land(np.array([c+fx]),np.array([dd]))[0]); h.append(max([g]+[float(p[2]) for p in l]))
        d.append(np.median(h)-T[c])
    d=np.array(d)
    if abs(d).max()>.22: rep.append((c,int(T[c]),d.round(2).tolist()))
print(len(rep),'columns off'); [print(*r) for r in rep[:80]]
