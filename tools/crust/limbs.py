"""continuous limbs: one smooth tube through a chain of joints, split into the bones' parts by where each ring sits.
The game blends each vertex near a joint half-and-half between the two bones, so the surface never opens or steps."""
import numpy as np, math
TAU=2*math.pi
def catmull(pts, n_per):
    P=np.asarray(pts,float); out=[]; seg=[]
    ext=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    for i in range(len(P)-1):
        p0,p1,p2,p3=ext[i],ext[i+1],ext[i+2],ext[i+3]
        for k in range(n_per):
            t=k/n_per; t2=t*t; t3=t2*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3)); seg.append(i+t)
    out.append(P[-1]); seg.append(len(P)-1)
    return np.array(out), np.array(seg)
def chain_tube(points, radii, owners, sides=18, flat=1.0, n_per=10, upref=np.array([0,1.0,0]), colf=None, tip=True):
    """points: centreline knots (start inside the parent, the joints, the tip); radii: radius at each knot;
       owners: the part name for each span between knots. Returns {part: (P, F, C)} sharing the seam rings."""
    C_,S=catmull(points,n_per); n=len(C_)
    R=np.interp(S,np.arange(len(radii)),radii)
    if tip: R[-1]=max(R[-1],0.002)
    # frames by parallel transport (no twist)
    T=np.gradient(C_,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    u=upref-T[0]*(upref@T[0]); 
    if np.linalg.norm(u)<1e-3: u=np.array([1.0,0,0])-T[0]*T[0][0]
    u/=np.linalg.norm(u); U=[u]
    for i in range(1,n):
        v=U[-1]-T[i]*(U[-1]@T[i]); v/=np.linalg.norm(v)+1e-9; U.append(v)
    U=np.array(U); V=np.cross(T,U)
    ring=np.array([[math.cos(TAU*j/sides), math.sin(TAU*j/sides)] for j in range(sides)])
    P=(C_[:,None,:]+R[:,None,None]*(U[:,None,:]*ring[None,:,0:1]+V[:,None,:]*ring[None,:,1:2]*flat)).reshape(-1,3)
    tt=np.repeat(S/(len(points)-1),sides); ang=np.tile(np.arange(sides)*TAU/sides,n)
    out={}
    for i in range(n-1):
        own=owners[min(int(math.floor((S[i]+S[i+1])/2)),len(owners)-1)]
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides; c=a+sides; d=b+sides
            out.setdefault(own,[]).extend([(a,b,c),(b,d,c)])
    # caps
    out.setdefault(owners[0],[]).extend([(len(P), (j+1)%sides, j) for j in range(sides)])
    out.setdefault(owners[-1],[]).extend([(len(P)+1, (n-1)*sides+j, (n-1)*sides+(j+1)%sides) for j in range(sides)])
    P=np.vstack([P,[C_[0]],[C_[-1]]]); tt=np.r_[tt,0,1]; ang=np.r_[ang,0,0]
    col=colf(P,np.c_[tt,ang]) if colf else np.tile([0.8,0.8,0.8,1],(len(P),1))
    res={}
    for own,F in out.items():
        F=np.array(F); used=np.unique(F); remap=-np.ones(len(P),int); remap[used]=np.arange(len(used))
        res[own]=(P[used], remap[F], col[used])
    return res
