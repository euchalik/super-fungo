import json,pickle,numpy as np
from scipy import ndimage
G=json.load(open('grid.json')); H=len(G); W=len(G[0])
sol=np.array([[ch=='#' for ch in r] for r in G])
R=0.05; up=int(1/R)
fine=np.kron(sol,np.ones((up,up),bool))   # rows (down), cols
sd=(ndimage.distance_transform_edt(~fine)-ndimage.distance_transform_edt(fine))*R   # + outside solid
parts=pickle.load(open('cave_parts.pkl','rb'))
for p in parts:
    v=p['pos']; x=v[:,0]; u=v[:,1]; d=-v[:,2]
    m=np.abs(d)<1.3
    ri=np.clip((-u[m]/R).astype(int),0,fine.shape[0]-1); ci=np.clip((x[m]/R).astype(int),0,fine.shape[1]-1)
    s=sd[ri,ci]
    print(p['name'],'lane verts',m.sum(),'max into open',round(s.max(),3),'n>0.08',(s>0.08).sum(),'n>0.2',(s>0.2).sum())
    bad=np.where(s>0.08)[0][:8]; print(np.c_[x[m][bad],u[m][bad],d[m][bad],s[bad]].round(2))
