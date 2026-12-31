"""everything in its place: kitchen + table + dishes -> (model, skin): P,N,C,F,UV in world tiles; faces no camera can ever see are left out"""
import sys; sys.path.insert(0,'.'); from meshlib import *; import food as FD, kitchen as K
SEE=('glass','wine','water','flame','linen','herb','husk','fleaf','cloth')
def cull(P,F,m,bg,kit=False):
    if m in SEE: return F
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); drop=((n[:,1]>.45)&(n[:,2]<.35))|(False if kit else (n[:,2]<-.75 if bg else n[:,2]<-.93)); c=P[F].mean(1); return F[~drop]
def compact(P,N,C,F,UV): u,i=np.unique(F,return_inverse=True); return dict(P=P[u],N=N[u],C=C[u],F=i.reshape(-1,3),UV=UV[u])
def tabletop():
    def g(xs,ds): X,D=np.meshgrid(xs,ds,indexing='ij'); return Part(np.stack([X,D,0*X],-1).reshape(-1,3),grid_faces(len(xs),len(ds),False,flip=False))
    a=np.arange(-60,315.1,.68); p=[g(a,np.arange(-23.6,26.1,.62)),g(np.arange(-60,315.1,3.),np.arange(25.9,70.1,2.94))]; e=np.linspace(0,np.pi/2,6); X=np.arange(-60,315.1,1.5); q=[]
    V=np.stack([np.stack([X,np.full(len(X),-23.6-.6*math.sin(t)),np.full(len(X),-1.1+1.1*math.cos(t))],-1) for t in e]+[np.stack([X,np.full(len(X),-24.2),np.full(len(X),u)],-1) for u in (-2.4,-3.4)],1).reshape(-1,3); q=Part(V,grid_faces(len(X),8,False)); 
    for k in p+[q]:
        n=np.cross(k.V[k.F[0,1]]-k.V[k.F[0,0]],k.V[k.F[0,2]]-k.V[k.F[0,0]])
        if n[2]<0: k.F=k.F[:,::-1]
    return join(p+[q])
def scene():
    O={}
    for k,p in K.build().items():
        F=cull(p.V,p.F,k,True,True); O[('kitchen',k)]=compact(p.V,smooth_normals(p.V,p.F),p.C,F,p.UV if p.UV is not None else np.zeros((len(p.V),2)))
    t=tabletop(); O[('top','top')]=dict(P=t.V,N=smooth_normals(t.V,t.F),C=np.ones((len(t.V),3))*.9,F=t.F,UV=np.zeros((len(t.V),2)))
    for n,(f,x) in FD.DISH.items():
        for m,(P,N,C,F) in f().join().items():
            if m in('melt','gravyt'):
                z=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])[:,2]<0; F=F.copy(); F[z]=F[z][:,::-1]; N=np.where(N[:,2:]<0,-N,N)
            P=P+[x,0,0]; F=cull(P,F,m,n=='table'); O[(n,m)]=compact(P,N,C,F,np.zeros((len(P),2)))
    return {k:v for k,v in O.items() if len(v['F'])}
if __name__=='__main__':
    from collections import defaultdict; t=defaultdict(int); v=0
    for (n,m),d in scene().items(): t[n]+=len(d['F']); v+=len(d['P'])
    print(dict(t),sum(t.values()),'verts',v)
