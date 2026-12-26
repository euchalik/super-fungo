# Fungo 64's ground at an N64 triangle count: greedy refinement (Garland-Heckbert) over the height grid, putting points where height,
# the dirt path, the sand or the baked light change; the walkable heights are then read back off the low mesh.
import json,base64,numpy as np,sys
from scipy.spatial import Delaunay
J=json.load(open('n64/terr.json')); nx,nz=J['nx'],J['nz']; H=np.array(J['H'],float).reshape(nz,nx); M=np.array(J['M8'],float).reshape(nz,nx,3)/255; S=np.array(J['S8'],float).reshape(nz,nx)/120
TARGET=int(sys.argv[1]) if len(sys.argv)>1 else 3000
jj,ii=np.mgrid[0:nz,0:nx]; Q=np.c_[ii.ravel(),jj.ravel()].astype(float)
wx=J['x0']+ii*J['d']; wz=J['z0']+jj*J['d']; R=np.hypot(wx-0,wz+42); play=(R<40).astype(float)*0.8+0.7   # the mountain and its moat get the finer end
ch=np.stack([H*1.0*play, M[...,0]*3.5, M[...,1]*0.5, M[...,2]*0.9, S*0.5],-1).reshape(-1,5)
sel=np.zeros(nx*nz,bool)
for j in range(0,nz,24):
    for i in range(0,nx,24): sel[j*nx+i]=1
for j in list(range(0,nz,24))+[nz-1]: sel[j*nx]=sel[j*nx+nx-1]=1
for i in list(range(0,nx,24))+[nx-1]: sel[i]=sel[(nz-1)*nx+i]=1
while 1:
    idx=np.flatnonzero(sel); D=Delaunay(Q[idx]); t=D.find_simplex(Q); T=D.transform[t]; b=np.einsum('nij,nj->ni',T[:,:2],Q-T[:,2]); w=np.c_[b,1-b.sum(1)]
    fit=(ch[idx][D.simplices[t]]*w[...,None]).sum(1); e=np.abs(fit-ch); e[:,1:]*=1; err=e.max(1); err[sel]=0
    n=len(idx); 
    if n>=TARGET: break
    o=np.lexsort((-err,t)); first=np.r_[True,np.diff(t[o])!=0]; cand=o[first]; cand=cand[np.argsort(-err[cand])]; k=min(len(cand)//3+1,TARGET-n); add=cand[:k]; add=add[err[add]>0.05]
    if not len(add): break
    sel[add]=1
hf=(H.ravel()[idx][D.simplices[t]]*w).sum(1); de=np.abs(hf-H.ravel()); A=D.simplices.copy()
P=Q[idx]; v=P[A]; ar=(v[:,1,0]-v[:,0,0])*(v[:,2,1]-v[:,0,1])-(v[:,1,1]-v[:,0,1])*(v[:,2,0]-v[:,0,0]); A[ar>0]=A[ar>0][:,::-1]; A=A[np.abs(ar)>1e-6]
print('path worst',np.abs(e[:,1]/3.5).max().round(2),'sum',round(float(np.abs(e[:,1]/3.5).sum())));print('verts',n,'tris',len(A),'height err mean',de.mean().round(3),'p99',np.percentile(de,99).round(2),'max',de.max().round(2),'path p99',np.percentile(np.abs(e[:,1]/.55),99).round(2), 'mount p99',np.percentile(de[(R.ravel()<30)],99).round(2))
b64=lambda a:base64.b64encode(a.tobytes()).decode()
json.dump({'v':b64(idx.astype(np.uint16)),'i':b64(A.astype(np.uint16)),'h':b64(np.round(hf*100).astype(np.int16))},open('n64/terr_lo.json','w')); np.save('n64/hf.npy',hf)
