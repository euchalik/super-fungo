# rollshell.py: his own shell for the roll (v1264, Eric: "Improve it so it's the shell from the side rolling close to the ground", "Just rotate body so it's the shell I didn't ask for a sphere")
# his real shell, plate and collar as they are, with the openings for head, arms and legs drawn shut
import numpy as np,math,scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; from collections import defaultdict
def build(P,N,UV,T,WM,B,tex,C=(0,.018,.530)):
    C=np.array(C,float); t=T[(WM[:,B.index('spine')][T]>.55).all(1)]; _,f,iv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); w=iv[t]; e=np.r_[w[:,[0,1]],w[:,[1,2]],w[:,[2,0]]]; n=len(f); _,lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False); k=lb[w[:,0]]==np.bincount(lb[w[:,0]]).argmax(); t=t[k]; w=w[k]; p=P[f].copy(); E=set(); nx=defaultdict(list)
    for a,b,c in w.tolist(): E|={(a,b),(b,c),(c,a)}
    for i,j in E:
        if (j,i) not in E: nx[j].append(i)
    loops=[]; used=set()
    for s in list(nx):
        if s in used: continue
        L=[s]; used.add(s); c=s
        while True:
            q=[x for x in nx[c] if x not in used]
            if not q: break
            c=q[0]; used.add(c); L.append(c)
        if len(L)>=3: loops.append(L)
    px=tex.reshape(-1,3).astype(float)
    def texel(rgb): y,x=divmod(int(np.argmin(np.abs(px-np.array(rgb)).sum(1))),tex.shape[1]); return np.array([(x+.5)/tex.shape[1],1-(y+.5)/tex.shape[0]])
    skin,dark=texel((78,140,52)),texel((34,62,30))
    for L in loops:
        if len(L)>10:
            q=p[L]
            for _ in range(10): q=.5*q+.25*(np.roll(q,1,0)+np.roll(q,-1,0))
            p[L]=q
    base=len(P); mv=P.copy(); mv[:]=p[iv]; OP=[mv];ON=[N];OU=[UV];OT=[t]; m=base
    for L in loops:      # each opening: the skin folds in and bulges shut
        q=p[L]; c=q.mean(0); ax=c-C; nn=np.linalg.svd(q-c)[2][2]; nn=nn*np.sign(nn@ax); r=np.linalg.norm(q-c,axis=1).mean(); g=min(1,r/.05); rows=[(1,0,dark),(.90,-.020,dark),(.76,-.020,skin),(.52,-.006,skin),(.26,.002,skin),(.02,.004,skin)]; R_=[]
        for a,d,cl in rows: R_.append(c+(q-c)*a+nn*d*g); OP.append(R_[-1]); OU.append(np.tile(cl,(len(L),1)))
        nm=[]
        for i in range(len(rows)):
            a_=R_[max(0,i-1)]; b_=R_[min(len(rows)-1,i+1)]; tg=np.roll(R_[i],-1,0)-np.roll(R_[i],1,0); v=np.cross(b_-a_,tg); v/=np.maximum(1e-9,np.linalg.norm(v,axis=1,keepdims=True)); 
            if (v@nn).mean()<0: v=-v
            nm.append(v)
        ON+=nm; l=len(L); tr=[]
        for i in range(len(rows)-1):
            for j in range(l): h=(j+1)%l; a,b,c_,d_=m+i*l+j,m+i*l+h,m+(i+1)*l+h,m+(i+1)*l+j; tr+=[[a,b,c_],[a,c_,d_]]
        tr=np.array(tr); A=np.vstack(OP); fn=np.cross(A[tr[:,1]]-A[tr[:,0]],A[tr[:,2]]-A[tr[:,0]])
        if (fn@nn).sum()<0: tr=tr[:,::-1]
        OT.append(tr); m+=len(rows)*l
    OP,ON,OU,OT=[np.vstack(a) for a in (OP,ON,OU,OT)]; u,inv=np.unique(OT,return_inverse=True); OP,ON,OU,OT=OP[u],ON[u],OU[u],inv.reshape(-1,3)
    k=np.array([1,1.20,.86]); OP=C+(OP-C)*k; ON=ON/k; ON/=np.linalg.norm(ON,axis=1,keepdims=True)      # (Eric: "Maybe it distorts to a circle") a little shorter and deeper: near round from the side, still his shell
    fw,z=-(OP[:,1]-C[1]),OP[:,2]-C[2]; sup=[round(float(-(fw*math.sin(a)+z*math.cos(a)).min()),4) for a in np.arange(72)/72*2*math.pi]      # how high his middle is when he rests on the ground, turned by a (facing right)
    print('roll shell',len(OP),'pts',len(OT),'tris; openings',[len(L) for L in loops if len(L)>10],'middle',min(sup),'to',max(sup)); return OP,ON,OU,OT,C,sup
