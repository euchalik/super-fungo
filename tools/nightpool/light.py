"""the night on every corner, traced (embree): A the sky's share, W the warm lamps, Q the pool's own glow. python3.13 light.py -> np/lit.pkl"""
import pickle,numpy as np,time,math,trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; from plan import *; T0=time.time(); D=pickle.load(open('/home/claude/work/np/scene.pkl','rb')); rg=np.random.default_rng(4); THIN={'sprig','leafk','grass','petal','spine','horn','stem'}; SKIP={'shell','glow','lens'}
def cat(l):
    o=np.r_[0,np.cumsum([len(q['P']) for q in l])][:-1].astype(int); g=lambda k,w:np.vstack([q.get(k,np.zeros((len(q['P']),w))) for q in l]); return dict(P=g('P',3),N=g('N',3),C=g('C',3),UV=g('UV',2),F=np.vstack([q['F']+b for q,b in zip(l,o)]))
O={m:cat(l) for m,l in D['S'].items()}; V=[];F=[];b=0
for m,q in O.items(): V.append(q['P'].astype(np.float32)); F.append(q['F']+b); b+=len(q['P'])
# things that float and the folded umbrellas throw their shadow too
for k in('umb0shut','umb1shut'): q=D['D'][k]['canvas'][0]; u=UMB[int(k[3])]; V.append((q['P']+[u['x'],u['d'],0]).astype(np.float32)); F.append(q['F']+b); b+=len(q['P'])
R=RayMeshIntersector(trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False)); print('scene',sum(map(len,F)),round(time.time()-T0),flush=True)
def hitfar(o,d,L):      # anything between o and o+d*L?
    h=np.zeros(len(o),bool); 
    if not len(o): return h
    loc,ir,_=R.intersects_location(o,d,multiple_hits=False); t=np.linalg.norm(loc-o[ir],axis=1); h[ir]=t<L[ir]-.15; return h
def fr(n): a=np.where(np.abs(n[:,2:])<.9,np.array([0,0,1.]),np.array([1.,0,0])); s=np.cross(n,a); s/=np.linalg.norm(s,axis=1,keepdims=True); return s,np.cross(n,s)
# where the pool shines from: points on its skin, brighter near a lamp
k=60000; X=rg.uniform(96,197,k); Q_=rg.uniform(-26,9.5,k); pool=inpool(X,Q_); spa=(X<125.4)&(Q_>-3.4)&(Q_<8.2); keep=pool|spa; WX=np.c_[X,Q_,np.where(spa,SPA+.05,WL+.05)][keep]; spa=spa[keep]; dA=(197-96)*(35.5)/k
E=np.full(len(WX),.35)
for x,d,z in LAMPS: E+=1.1/(1+((WX[:,0]-x)**2+(WX[:,1]-d)**2)/90)*(~spa)
E=np.where(spa,.75,E)
def light(P,N,thin,na,nq):
    n=len(P); o=P+N*.04; A=np.zeros(n); s,b_=fr(N)
    for i in range(na):
        if thin: d=rg.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); oo=P+d*.06
        else: a=rg.uniform(0,6.283,n)[:,None]; u=((i+rg.uniform(0,1,n))/na)[:,None]; d=N*np.sqrt(1-u)+(s*np.cos(a)+b_*np.sin(a))*np.sqrt(u); oo=o
        h=R.intersects_any(oo,d); A+=np.where(h,.07,np.where(d[:,2]>0,.62+.5*(1-np.clip(d[:,2],0,1))**2,.10))
    A/=na; W=np.zeros(n)
    for (p,aim,cone,I) in D['LAMP']:
        aim=np.array(aim,float); aim/=np.linalg.norm(aim); p=np.array(p); v=p-P; r=np.linalg.norm(v,axis=1); rmax=math.sqrt(I/.012); near=r<rmax
        if not near.any(): continue
        j=np.flatnonzero(near); L=v[j]/r[j,None]; c=-(L@aim); g=np.clip((c-cone)/(1-cone+1e-6)*1.6,0,1); g=g*g*(3-2*g); nl=(L*N[j]).sum(1); nl=(.45+.55*np.abs(nl)) if thin else np.clip(nl,0,1); w=I*g*nl/(r[j]**2+2.5); e=w>.006; j=j[e]; w=w[e]; 
        for t in range(3): q=p+rg.normal(0,.22,(len(j),3)); dv=q-P[j]; L_=np.linalg.norm(dv,axis=1); dv/=L_[:,None]; W[j]+=w*(~hitfar(P[j]+(dv*.05 if thin else N[j]*.05),dv,L_-.6))/3
    G=np.zeros(n)
    for i in range(nq):
        c=rg.integers(0,len(WX),n); v=WX[c]-P; r2=(v**2).sum(1); r=np.sqrt(r2); L=v/r[:,None]; nl=(L*N).sum(1); nl=(.5+.5*np.abs(nl)) if thin else np.clip(nl,0,1); up=np.clip(-L[:,2],0,1)+.03; w=E[c]*nl*up/(math.pi*(r2+3.))*dA*len(WX); e=np.flatnonzero(w>.004); h=hitfar(P[e]+(L[e]*.05 if thin else N[e]*.05),L[e],r[e]); G[e]+=np.minimum(w[e],14.)*(~h)
    return np.c_[A,W,G/nq]
for m,q in O.items():
    n=len(q['P']); q['N']=q['N']/np.maximum(np.linalg.norm(q['N'],axis=1,keepdims=True),1e-9)
    if m in SKIP: q['L']=np.tile([1.,0,0],(n,1)); continue
    th=m in THIN; far=m in('hedge','leafk','soil','fence'); L=np.zeros((n,3)); big=m in('deck','tile','conc','wallc','stucco','lawn')
    if m=='leafk': # a leaf is one light: take it at its first corner
        c=q['F'][:,0]; 
    for i in range(0,n,60000): L[i:i+60000]=light(q['P'][i:i+60000],q['N'][i:i+60000],th,10 if th else 26 if big else 18,24 if th else 90 if big else 60)
    if th:      # one tone a leaf
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; F_=q['F']; lb=cc(sp.coo_matrix((np.ones(len(F_)*2),(np.r_[F_[:,0],F_[:,1]],np.r_[F_[:,1],F_[:,2]])),shape=(n,n)),directed=False)[1]; cnt=np.bincount(lb); sm=np.stack([np.bincount(lb,L[:,i])/cnt for i in range(3)],1)[lb]; L=np.where((cnt[lb]<8)[:,None],sm,L)
    elif big:      # soften the last of the grain along the surface
        F_=q['F']; 
        for _ in range(2):
            a=np.zeros_like(L); w=np.zeros(n)
            for i,j in((0,1),(1,2),(2,0)): np.add.at(a,F_[:,i],L[F_[:,j]]); np.add.at(w,F_[:,i],1); np.add.at(a,F_[:,j],L[F_[:,i]]); np.add.at(w,F_[:,j],1)
            L=.5*L+.5*a/np.maximum(w,1)[:,None]
    q['L']=L; print(m,n,np.round(np.percentile(L,[50,95],axis=0),2).tolist(),round(time.time()-T0),flush=True)
pickle.dump(dict(O=O,D={k:{m:cat(l)|{'kind':l[0].get('kind')} for m,l in o.items()} for k,o in D['D'].items()}),open('/home/claude/work/np/lit.pkl','wb'))
