"""(v1274) smooth outlines: a turned shape's profile runs as a curve and keeps only its real corners; bent rods bend"""
import numpy as np, math
from meshlib import *; from meshlib import densify
def curve(pr,st=.12,corner=52.,mn=3):
    """profile points -> a curve through them; a turn sharper than `corner` degrees stays a corner, softly broken"""
    p=[np.array(a,float) for a in pr]; k=[p[0]]
    for a in p[1:]:
        if np.linalg.norm(a-k[-1])>1e-6: k.append(a)
    p=np.array(k); n=len(p)
    if n<3: return densify([tuple(a) for a in p],st)
    d=np.diff(p,axis=0); L=np.linalg.norm(d,axis=1); t=d/L[:,None]; ang=np.degrees(np.arccos(np.clip((t[:-1]*t[1:]).sum(1),-1,1))); hard=[0]+[i+1 for i in range(n-2) if ang[i]>corner]+[n-1]; out=[]
    for a,b in zip(hard[:-1],hard[1:]):
        q=p[a:b+1]
        if len(q)<3: m=max(1,int(np.linalg.norm(q[-1]-q[0])/st)); s=np.linspace(0,1,m+1)[:,None]; c=q[0]*(1-s)+q[-1]*s
        else:
            e=np.vstack([2*q[0]-q[1],q,2*q[-1]-q[-2]]); c=[]
            for i in range(1,len(q)):
                p0,p1,p2,p3=e[i-1],e[i],e[i+1],e[i+2]; h=np.linalg.norm(p2-p1); u=np.linalg.norm(p1-p0); w=np.linalg.norm(p3-p2); m1=(p2-p0)/(u+h)*h; m2=(p3-p1)/(h+w)*h; m=max(mn,int(h/st)); s=np.linspace(0,1,m+1)[:-1 if i<len(q)-1 else None,None]; c.append((2*s**3-3*s*s+1)*p1+(s**3-2*s*s+s)*m1+(-2*s**3+3*s*s)*p2+(s**3-s*s)*m2)
            c=np.vstack(c)
        out.append(c)
    r=[]      # break each corner with a tiny round
    for i,c in enumerate(out):
        c=c.copy()
        if i>0:
            pv=out[i-1]; la=np.linalg.norm(pv[-1]-pv[0]); lb=np.linalg.norm(c[-1]-c[0]); w=min(st*.55,la*.3,lb*.3); C=c[0]; ta=pv[-1]-pv[-2]; ta/=max(np.linalg.norm(ta),1e-9); tb=c[1]-c[0]; tb/=max(np.linalg.norm(tb),1e-9)
            if C[0]>1e-3 and w>1e-4: r=r[:-1]; r+=[C-ta*w,C-ta*w*.32+tb*w*.32*.32,C-ta*w*.32*.32+tb*w*.32,C+tb*w]; c=c[1:]
            else: c=c[1:]
        r+=list(c)
    r=np.array(r); r[:,0]=np.maximum(r[:,0],0); return [tuple(a) for a in r]
def bend(P,r=.6,n=7):
    """a rod's path with its corners rounded by radius r"""
    P=np.asarray(P,float); o=[P[0]]
    for a,b,c in zip(P[:-2],P[1:-1],P[2:]):
        u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); w=min(r,lu*.48,lv*.48); A,B=b+u/lu*w,b+v/lv*w
        for s in np.linspace(0,1,n): o.append((1-s)**2*A+2*s*(1-s)*b+s*s*B)
    o.append(P[-1]); q=[o[0]]
    for a,b in zip(o[:-1],o[1:]):
        m=max(1,int(np.linalg.norm(b-a)/max(r*2.5,.5))); q+=[a+(b-a)*(i+1)/m for i in range(m)]
    return np.array(q)
def spl(P,n=30):
    from scipy.interpolate import CubicSpline as CS; P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CS(d,P)(np.linspace(0,d[-1],n))
