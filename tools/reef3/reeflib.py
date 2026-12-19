import numpy as np, math
from fishlib import vnormals, grid_idx, ss
TAU=2*math.pi
rng=np.random.default_rng(3)
def noise3(P, f=1.0, seed=0, oct=4):
    """cheap smooth noise: sum of random-direction sines"""
    r=np.random.default_rng(seed); out=np.zeros(len(P)); amp=1; tot=0
    for o in range(oct):
        for k in range(5):
            d=r.normal(size=3); d/=np.linalg.norm(d); ph=r.uniform(0,TAU)
            out+=amp*np.sin(P@d*f*(1.9**o)*TAU+ph)
        tot+=amp*5; amp*=0.5
    return out/tot*2.2
class Mesh:
    def __init__(s): s.P=[]; s.I=[]; s.C=[]; s.n=0
    def add(s, P, I, C):
        P=np.asarray(P,float); s.P.append(P); s.I.append(np.asarray(I)+s.n); s.C.append(np.broadcast_to(np.asarray(C,float),(len(P),3)).copy() if np.asarray(C).ndim==1 else np.asarray(C,float)); s.n+=len(P)
    def arrays(s):
        P=np.vstack(s.P); I=np.vstack(s.I).astype(np.int64); C=np.vstack(s.C); return P,I,C
def frames(pts):
    pts=np.asarray(pts,float); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    up=np.array([0,0,1.0]) if abs(T[0][2])<0.9 else np.array([1.0,0,0])
    N=[]; B=[]; n=np.cross(T[0],up); n/=np.linalg.norm(n)
    for t in T:
        n=n-t*np.dot(n,t); ln=np.linalg.norm(n)
        if ln<1e-6: n=np.cross(t,up); ln=np.linalg.norm(n)
        n/=ln; b=np.cross(t,n); N.append(n); B.append(b)
    return T,np.array(N),np.array(B)
def tube(M, pts, rad, sides=10, col=(1,1,1), cap=True, colf=None, bump=None):
    pts=np.asarray(pts,float); T,N,B=frames(pts); n=len(pts); P=[]; C=[]
    for i in range(n):
        for j in range(sides):
            a=TAU*j/sides; r=rad[i]*(bump(i/(n-1),a) if bump else 1)
            p=pts[i]+(N[i]*math.cos(a)+B[i]*math.sin(a))*r; P.append(p)
            C.append(colf(i/(n-1),a,p) if colf else col)
    I=grid_idx(n,sides,True).tolist()
    if cap:
        tip=pts[-1]+T[-1]*rad[-1]*0.8; ci=len(P); P.append(tip); C.append(colf(1.0,0,tip) if colf else col)
        for j in range(sides): I.append(((n-1)*sides+j,(n-1)*sides+(j+1)%sides,ci))
    M.add(P,I,np.array(C,float))
def lathe(M, prof, sides=24, col=(1,1,1), colf=None, rf=None, ctr=(0,0,0)):
    """prof: list (r, z); rf(i,a)->radius factor"""
    P=[];C=[]; n=len(prof)
    for i,(r,z) in enumerate(prof):
        for j in range(sides):
            a=TAU*j/sides; rr=r*(rf(i/(n-1),a) if rf else 1); p=np.array([ctr[0]+rr*math.cos(a), ctr[1]+rr*math.sin(a), ctr[2]+z]); P.append(p); C.append(colf(i/(n-1),a,p) if colf else col)
    I=grid_idx(n,sides,True)
    M.add(P,I[:, ::-1],np.array(C,float))
def icosphere(sub=4):
    t=(1+5**0.5)/2; V=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    V=[np.array(v,float)/np.linalg.norm(v) for v in V]; cache={}
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache: m=V[a]+V[b]; V.append(m/np.linalg.norm(m)); cache[k]=len(V)-1
        return cache[k]
    for _ in range(sub):
        F2=[]
        for a,b,c in F:
            ab=mid(a,b); bc=mid(b,c); ca=mid(c,a); F2+= [(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]
        F=F2
    return np.array(V), np.array(F)
def export_part(name, M, double=False):
    P,I,C=M.arrays(); N=vnormals(P,I)
    return dict(name=name, mat=name, pos=np.c_[P[:,0],P[:,2],-P[:,1]], nrm=np.c_[N[:,0],N[:,2],-N[:,1]], col=np.c_[np.clip(C,0,1),np.ones(len(C))], idx=I, double=double)
