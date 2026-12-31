# gait.py: the turtle's own legs (v1262, Eric: "The legs aren't matching the ankles the heel don't bend on ground etc. the placement is awkward").
#  refine(): more points round his legs and feet, laid on the sculpt, so knees and ankles bend round
#  gait(): his walk, run and sprint: heel strike, roll flat, peel up over the ball with the toes flat on the ground, toe-off, swing. A planted foot moves back at the ground's speed
import numpy as np,math
from scipy.spatial import cKDTree
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def refine(P,N,UV,T,sel,hiP=None,rounds=2):
    P,N,UV,T=[np.array(a) for a in (P,N,UV,T)]; kd=cKDTree(hiP) if hiP is not None else None
    for r in range(rounds):
        key=np.round(P,5); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); s=sel(P); E={}; NP=[P];NN=[N];NU=[UV]; n=len(P)
        L=np.linalg.norm
        mark=set()
        for a,b in ((0,1),(1,2),(2,0)):
            i,j=T[:,a],T[:,b]; q=s[i]&s[j]&(L(P[i]-P[j],axis=1)>.0105)
            mark.update(map(tuple,np.sort(np.c_[w[i],w[j]][q],1).tolist()))
        out=[]
        def mid(i,j):
            nonlocal n
            k=(min(i,j),max(i,j))
            if k in E: return E[k]
            m=(P[i]+P[j])/2; nn=N[i]+N[j]; nn=nn/max(1e-9,L(nn)); e=P[j]-P[i]; # curve the new point out along the two normals (PN triangles)
            m=m-(np.dot(e,N[j])*N[j]-np.dot(e,N[i])*N[i])/8
            NP.append(m[None]);NN.append(nn[None]);NU.append(((UV[i]+UV[j])/2)[None]); E[k]=n; n+=1; return n-1
        for t in T.tolist():
            m=[tuple(sorted((int(w[t[a]]),int(w[t[(a+1)%3]])))) in mark for a in range(3)]; c=sum(m)
            if c==0: out.append(t); continue
            if c==3: a,b,d=mid(t[0],t[1]),mid(t[1],t[2]),mid(t[2],t[0]); out+=[[t[0],a,d],[a,t[1],b],[d,b,t[2]],[a,b,d]]; continue
            if c==1: k=m.index(True); i,j,l=t[k],t[(k+1)%3],t[(k+2)%3]; a=mid(i,j); out+=[[i,a,l],[a,j,l]]; continue
            k=m.index(False); i,j,l=t[k],t[(k+1)%3],t[(k+2)%3]; a,b=mid(j,l),mid(l,i); out+=[[i,j,a],[i,a,b],[b,a,l]]
        P=np.vstack(NP);N=np.vstack(NN);UV=np.vstack(NU);T=np.array(out)
        # seam twins share one place
        key=np.round(P,4); _,w=np.unique(key,axis=0,return_inverse=True); 
    return P,N,UV,T
def Tm(v): m=np.eye(4); m[:3,3]=v; return m
def rot(ax,d): 
    a=math.radians(d); x,y,z=np.array(ax,float)/np.linalg.norm(ax); c,s,t=math.cos(a),math.sin(a),1-math.cos(a); m=np.eye(4)
    m[:3,:3]=[[t*x*x+c,t*x*y-s*z,t*x*z+s*y],[t*x*y+s*z,t*y*y+c,t*y*z-s*x],[t*x*z-s*y,t*y*z+s*x,t*z*z+c]]; return m
about=lambda p,m:Tm(p)@m@Tm(-np.array(p))
REST=33.   # how far his feet are turned out as sculpted
G=dict( # S planted share, D ground a stride, yf where a flat foot lands, th0 heel strike, u1 flat by, u2 heel up from, th1 push-off, thk toe trail, lift, out toe-out, w foot spacing, hz/bob/pb hips, yaw, sway
 Walk=dict(n=28,S=.60,D=.48,yf=-.125,th0=-19,u1=.10,u2=.31,th1=36,thk=46,lift=.058,sk=1.,out=11,w=.010,hz=-.010,bob=.010,pb=.09,yaw=5,sway=.014),
 Run=dict(n=20,S=.32,D=.70,yf=-.105,th0=-13,u1=.06,u2=.11,th1=46,thk=74,lift=.120,sk=.72,out=9,w=.004,hz=.014,bob=.034,pb=.14,yaw=9,sway=.006),
 Sprint=dict(n=16,S=.28,D=.84,yf=-.112,th0=-11,u1=.05,u2=.09,th1=50,thk=84,lift=.135,sk=.68,out=8,w=.002,hz=.012,bob=.032,pb=.13,yaw=11,sway=.004))
def foot(g,J,s,S,u):
    """the foot's and the toes' turn in the world at u of its own stride (0 = heel strike)"""
    from scipy.interpolate import PchipInterpolator as Pc
    an=J['foot.'+S]; a=math.radians(REST); d=np.array([math.sin(a)*s,-math.cos(a),0]); side=np.cross([0,0,1.],d); fl=np.array([an[0],an[1],0]); heel=fl-d*.058; ball=J['toe.'+S].copy(); ball[2]=0; tip=fl+d*.235
    # + pitch = toes down: turns d toward -z
    pitch=lambda th:rot(side,th)
    yaw=about(an,rot([0,0,1],-s*(REST-g['out']))); base=lambda y,z=0:Tm([s*g['w'],y-an[1],z])
    def stance(u):
        y=g['yf']+u*g['D']
        if u<g['u1']: th=g['th0']*(1-sm(u/g['u1'])); pv=heel; tb=0
        elif u>g['u2']: th=g['th1']*((u-g['u2'])/(g['S']-g['u2']))**1.6; pv=ball; tb=th
        else: th=0;pv=heel;tb=0
        return base(y)@yaw@about(pv,pitch(th)),th,tb
    u%=1.; S_=g['S']
    if u<=S_: X,th,tb=stance(u)
    else:
        w=(u-S_)/(1-S_); X0,_,_=stance(S_); X1,_,_=stance(0.); a0=(X0@np.r_[an,1])[:3]; a1=(X1@np.r_[an,1])[:3]; m=g['D']*(1-S_)*.55; h=lambda w:(2*w**3-3*w**2+1,w**3-2*w**2+w,-2*w**3+3*w**2,w**3-w**2); c=h(w)
        y=c[0]*a0[1]+c[1]*m+c[2]*a1[1]+c[3]*m; z=a0[2]+(a1[2]-a0[2])*sm(w)+g['lift']*math.sin(math.pi*w**g['sk'])**1.25
        th=float(Pc([0,.18,.55,.85,1],[g['th1'],g['thk'],8 if g['thk']<50 else 16,g['th0'],g['th0']])(w)); tb=g['th1']*(1-sm(w/.35))
        X=Tm(np.array([an[0]+s*g['w'],y,z])-an)@yaw@about(an,pitch(th)); 
        lo=min((X@np.r_[p,1])[2] for p in (heel,ball)); tp=(X@about(J['toe.'+S],pitch(-tb))@np.r_[tip,1])[2]; lo=min(lo,tp); need=.010*math.sin(math.pi*w)
        if lo<need: X=Tm([0,0,need-lo])@X
    return X, X@about(J['toe.'+S],pitch(-tb)), th
def two(H,A,L1,L2,pole):
    v=A-H; d=np.linalg.norm(v); u=v/max(d,1e-6); n=pole-u*np.dot(pole,u); n/=max(1e-6,np.linalg.norm(n)); D=min(d,(L1+L2)*.9985); a=(D*D+L1*L1-L2*L2)/(2*D); h=math.sqrt(max(0,L1*L1-a*a)); return H+u*a*d/D+n*h
def leg(O,J,S,hips,foot_,pole):
    """thigh and shin from the hips to the ankle"""
    ap=lambda m,p:(m@np.r_[p,1])[:3]; H0,K0,A0=J['thigh.'+S],J['shin.'+S],J['foot.'+S]; H,A=ap(hips,H0),ap(foot_,A0); K=two(H,A,np.linalg.norm(K0-H0),np.linalg.norm(A0-K0),pole); Rb=hips[:3,:3]/np.linalg.norm(hips[:3,:3],axis=0)
    for b,p0,q0,p,q in (('thigh.',H0,K0,H,K),('shin.',K0,A0,K,A)):
        e0=(q0-p0)/np.linalg.norm(q0-p0); f=Rb@e0; e=(q-p); k=np.linalg.norm(e)/np.linalg.norm(q0-p0); e=e/np.linalg.norm(e); ax=np.cross(f,e); sn=np.linalg.norm(ax); R=np.eye(3) if sn<1e-7 else rot(ax,math.degrees(math.atan2(sn,f@e)))[:3,:3]; Rb=R@Rb
        m=np.eye(4); m[:3,:3]=Rb@(np.eye(3)/math.sqrt(k)+np.outer(e0,e0)*(k-1/math.sqrt(k))); m[:3,3]=p-m[:3,:3]@p0; O[b+S]=m
    return K
def frames(name,J,old,upper,hrest):
    """old: the old clip's turns; its body and arms are carried over onto the new hips"""
    g=G[name]; n=g['n']; F=[]
    for k in range(n):
        ph=k/n; x=k/n*len(old); i=int(x); t=x-i; A,B=old[i%len(old)],old[(i+1)%len(old)]
        def mix(b):
            m=A[b]*(1-t)+B[b]*t; u,sv,v=np.linalg.svd(m[:3,:3]); m=m.copy(); m[:3,:3]=u@v; return m      # (these clips carry no stretch)
        hz=g['hz']-g['bob']*math.cos(4*math.pi*(ph-g['pb'])); sx=-g['sway']*math.sin(2*math.pi*(ph-.05)); yw=g['yaw']*math.cos(2*math.pi*ph)      # right heel at 0, left at .5
        hp=Tm([sx,0,hz])@about(hrest,rot([0,0,1],yw)); hi=np.linalg.inv(mix('hips')); O={}
        for b in upper: O[b]=hp@hi@mix(b)
        O['hips']=hp
        for s,S,c in ((1,'L',.5),(-1,'R',0.)):
            f,t_,th=foot(g,J,s,S,ph-c); O['foot.'+S]=f; O['toe.'+S]=t_; leg(O,J,S,hp,f,np.array([s*.10,-1,.0]))
        F.append(O)
    return F

if __name__=='__main__':      # check: slide of a planted foot, soles against the floor, legs' reach, feet through each other
    a=math.radians(33); J={}
    for s_,S in ((1,'L'),(-1,'R')): J.update({'thigh.'+S:(.095*s_,-.012,.360),'shin.'+S:(.097*s_,-.015,.250),'foot.'+S:(.100*s_,-.004,.157),'toe.'+S:((.100+.125*math.sin(a))*s_,-.004-.125*math.cos(a),.012)})
    J={k:np.array(v,float) for k,v in J.items()}; Z=np.load('/home/claude/work/duo/turtle_low.npz'); P=Z['P']+[0,-.05,0]; q=P[(P[:,2]<.145)]; from scipy.spatial import Delaunay
    for k,g in G.items():
        lo=9;mx=0;pen=0;air=0;sl=[]
        for f in np.arange(0,1,1/60):
            hz=g['hz']-g['bob']*math.cos(4*math.pi*(f-g['pb'])); C=[]
            for s_,S,c in ((1,'L',.5),(-1,'R',0.)):
                X,t,th=foot(g,J,s_,S,f-c); v=q[q[:,0]*s_>0]; an=J['foot.'+S]; w=ss=(sm(((v[:,0]*s_-.1)*math.sin(a)-v[:,1]*math.cos(a)-.085)/.08))[:,None]; h=np.c_[v,np.ones(len(v))]; p=(h@X.T)[:,:3]*(1-w)+(h@t.T)[:,:3]*w; C.append(p); lo=min(lo,p[:,2].min()); A=(X@np.r_[an,1])[:3]; H=J['thigh.'+S]+[0,0,hz]; b=1.4 if k!='Walk' else 1; A[1]=(A[1]+.03)*b-.03; mx=max(mx,np.linalg.norm(A-H)/.2035)
            air+=min(c[:,2].min() for c in C)>.004
            try: pen=max(pen,(Delaunay(C[0]).find_simplex(C[1])>=0).mean())
            except Exception: pass
        print(k,'lowest sole',round(lo,4),'leg reach',round(mx,2),'share of a foot inside the other',round(pen,3),'share of the time off the ground',round(air/60,2))
