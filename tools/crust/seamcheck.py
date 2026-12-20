"""Pose with the game's blending (same rules as crustBuild) and measure how far apart the copies of each seam vertex
(the same point stored in two parts) end up: 0 = the surface stays whole."""
import os, sys, numpy as np
os.environ['CRUST']=sys.argv[1]
sys.path.insert(0,'/home/claude/lob')
from crust import Rig
from scipy.spatial import cKDTree
def run(kind):
    r=Rig(kind); bi={n:i for i,n in enumerate(r.bones)}; W0=r.world('idle',0)
    J=lambda b: W0[b][:3,3]
    chains=[]
    for s in 'LR':
        if kind=='crab':
            for k in range(4): chains.append(['body','leg%s%da'%(s,k),'leg%s%db'%(s,k),'leg%s%dc'%(s,k)])
            chains+= [['body','cl%sa'%s,'cl%sb'%s,'cl%sc'%s],['cl%sc'%s,'cl%sd'%s],['body','eye'+s]]
        else:
            for k in range(4): chains.append(['body','leg%s%da'%(s,k),'leg%s%db'%(s,k)])
            chains+= [['body','cl%sa'%s,'cl%sb'%s],['cl%sb'%s,'cl%sc'%s],['body']+['ant%s%d'%(s,i) for i in range(6)],['body','eye'+s]]
    role={}
    for ch in chains:
        ix=[bi[n] for n in ch]
        for k in range(1,len(ix)): role[ix[k]]=(ix[k-1], ix[k+1] if k+1<len(ix) else -1)
    verts=[]   # (part, rest world p, A, O, w)
    for nm,p in r.parts.items():
        b=r.bone_of(nm)
        if b is None: continue
        Pw=p['P']@W0[b][:3,:3].T+W0[b][:3,3]
        for v in Pw:
            A,O,w=b,b,0.0
            if kind=='lob' and nm in ('t0','t1','t2','t3','t4','t5','fan'):
                TB=[bi[x] for x in ('t0','t1','t2','t3','t4','t5','fan')]; jx=[J(x)[0] for x in TB]; x=v[0]; eps=0.45
                if x>jx[0]: A,O,w=bi['body'],TB[0],max(0,0.5-(x-jx[0])/(2*eps*(jx[0]-jx[1])))
                elif x<=jx[6]: A,O,w=TB[6],TB[5],max(0,0.5-(jx[6]-x)/0.2/(2*eps))
                else:
                    for k in range(6):
                        if jx[k]>=x>jx[k+1]:
                            sx=(jx[k]-x)/(jx[k]-jx[k+1])
                            A,O,w=(TB[k], TB[k-1] if k>0 else bi['body'], max(0,0.5-sx/(2*eps))) if sx<0.5 else (TB[k],TB[k+1],max(0,0.5-(1-sx)/(2*eps)))
                            break
            elif b in role and not (kind=='lob' and nm.startswith(('t','fan')) and nm!='body'):
                pb,cb=role[b]; Jb=J(b); Jp=J(pb)
                dC=(J(cb)-Jb) if cb>=0 else (Jb-Jp); segC=np.linalg.norm(dC); dC/=segC
                segP=np.linalg.norm(Jb-Jp) or segC; s=(v-Jb)@dC
                hp=max(0.06,0.35*segP); wp=min(1,max(0,0.5-s/(2*hp))); wc=0
                if cb>=0: hc=max(0.06,0.35*segC); wc=min(1,max(0,0.5-(segC-s)/(2*hc)))
                if wp>=wc: A,O,w=(pb,b,1-wp) if wp>0.5 else (b,pb,wp)
                else: A,O,w=(cb,b,1-wc) if wc>0.5 else (b,cb,wc)
            verts.append((nm,v,A,O,w))
    names=np.array([v[0] for v in verts]); P0=np.array([v[1] for v in verts])
    tree=cKDTree(P0); pairs=[(i,j) for i,j in tree.query_pairs(1e-4) if names[i]!=names[j]]
    worst=0; where=None
    for clip in r.R['clips']:
        n=r.R['clips'][clip]['n']
        for fr in range(0,n,max(1,n//6)):
            W=r.world(clip,fr); I0=[np.linalg.inv(m) for m in W0]
            def pose(k):
                _,v,A,O,w=verts[k]
                pa=W[A]@(I0[A]@np.r_[v,1]); po=W[O]@(I0[O]@np.r_[v,1]); return ((1-w)*pa+w*po)[:3]
            for i,j in pairs:
                d=np.linalg.norm(pose(i)-pose(j))
                if d>worst: worst=d; where=(names[i],names[j],clip,fr)
    return len(pairs), worst, where
for kind in ['crab','lob']:
    n,wst,wh=run(kind); print(kind,'seam pairs',n,'worst separation',round(wst,4),wh)
