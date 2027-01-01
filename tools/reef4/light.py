"""daylight coming down through the water, traced on every corner (embree): A how much open water it sees, S how much sun reaches it. python3.13 light.py -> work/rf/lit.pkl"""
import pickle,numpy as np,time,math,trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; t0=time.time(); O='/home/claude/work/rf/'; D=pickle.load(open(O+'scene.pkl','rb')); rg=np.random.default_rng(4); SUN=np.array([-.30,-.46,.84]); SUN/=np.linalg.norm(SUN)
def cat(l): o=np.r_[0,np.cumsum([len(q['P']) for q in l])][:-1].astype(int); g=lambda k,w:np.vstack([np.asarray(q.get(k,np.zeros((len(q['P']),w))),float).reshape(len(q['P']),w) for q in l]); return dict(P=g('P',3),N=g('N',3),C=g('C',3),UV=g('UV',2),W=g('W',1)[:,0],F=np.vstack([q['F']+b for q,b in zip(l,o)]),c=[q.get('c') for q in l],n=[len(q['P']) for q in l],L=l[0].get('L'))
Q={m:cat(l) for m,l in D['S'].items()}; V=[];F=[];b=0
for m,q in Q.items():
    if m=='cut': continue      # lace: it hardly shades
    V.append(q['P'].astype(np.float32)); F.append(q['F']+b); b+=len(q['P'])
R=RayMeshIntersector(trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False)); print('scene',sum(map(len,F)),round(time.time()-t0),flush=True)
def fr(n): a=np.where(np.abs(n[:,2:])<.9,np.array([0,0,1.]),np.array([1.,0,0])); s=np.cross(n,a); s/=np.linalg.norm(s,axis=1,keepdims=True); return s,np.cross(n,s)
def light(P,N,thin,na):
    n=len(P); A=np.zeros(n); s,b_=fr(N); o=P+N*.05
    for i in range(na):
        if thin: d=rg.normal(0,1,(n,3)); d[:,2]=np.abs(d[:,2]); d/=np.linalg.norm(d,axis=1,keepdims=True); oo=P+d*.12
        else: a=rg.uniform(0,6.283,n)[:,None]; u=((i+rg.uniform(0,1,n))/na)[:,None]; d=N*np.sqrt(1-u)+(s*np.cos(a)+b_*np.sin(a))*np.sqrt(u); oo=o
        h=R.intersects_any(oo,d); A+=np.where(h,.10,np.where(d[:,2]>0,.66+.42*d[:,2],.30))
    S_=np.zeros(n); k=4
    for i in range(k): d=SUN+rg.normal(0,.045,(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); S_+=~R.intersects_any((P+d*.15) if thin else o,d)
    return np.c_[A/na,S_/k]
for m,q in Q.items():
    q['N']/=np.maximum(np.linalg.norm(q['N'],axis=1,keepdims=True),1e-9); n=len(q['P']); th=m in('cut','tent'); L=np.zeros((n,2))
    for i in range(0,n,80000): L[i:i+80000]=light(q['P'][i:i+80000],q['N'][i:i+80000],th,8 if th else 20)
    F_=q['F']
    if m=='cut': lb=cc(sp.coo_matrix((np.ones(len(F_)*2),(np.r_[F_[:,0],F_[:,1]],np.r_[F_[:,1],F_[:,2]])),shape=(n,n)),directed=False)[1]; cnt=np.bincount(lb); sm=np.stack([np.bincount(lb,L[:,i])/cnt for i in(0,1)],1)[lb]; L=sm
    elif m in('rock','sand','far'):
        for _ in range(2):
            a=np.zeros_like(L); w=np.zeros(n)
            for i,j in((0,1),(1,2),(2,0)): np.add.at(a,F_[:,i],L[F_[:,j]]); np.add.at(w,F_[:,i],1); np.add.at(a,F_[:,j],L[F_[:,i]]); np.add.at(w,F_[:,j],1)
            L=.5*L+.5*a/np.maximum(w,1)[:,None]
    q['L']=L; print(m,n,L.mean(0).round(2),round(time.time()-t0),flush=True)
pickle.dump(dict(Q=Q,D={k:{m:cat(l) for m,l in o.items()} for k,o in D['D'].items()}),open(O+'lit.pkl','wb'))
