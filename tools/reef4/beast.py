"""THE BIG ONES of the reef, each one skin from one solid, modeled lying straight (x forward, y side, z up; tiles) and bent in the game along a spine.
python3.13 beast.py -> work/rf/beast.pkl. skin pictures are painted here too: u along the body, v from the back (0) round to the belly (1)"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import *; import pickle,cv2
from sdf import solid as SOL, smin, smax, cone, ell
from scipy.interpolate import PchipInterpolator as PI
O='/home/claude/work/rf/'; B={}
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def WAV(f,lo,hi,st,tris,a=.34,w=2.1):      # thinned while it is bent in waves, then straightened: no long slivers to show when it bends in the game
    lo=list(lo);hi=list(hi); lo[2]-=a; hi[2]+=a
    def g(p): q=np.array(p,float); q[...,2]=q[...,2]-a*np.sin(q[...,0]*w); return f(q)
    P,N,F=SOL(g,lo,hi,st,tris); P=P.copy(); P[:,2]-=a*np.sin(P[:,0]*w); h=.012; N=np.stack([f(P+np.eye(3)[i]*h)-f(P-np.eye(3)[i]*h) for i in range(3)],-1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); return P,N,F
def body(p,X,T,BO,Wd,e=2.3,cy=None):      # a body of changing section: height above, below, half width along x; section squared a little
    x=p[...,0]; t=PI(X,T)(np.clip(x,X[0],X[-1])); b=PI(X,BO)(np.clip(x,X[0],X[-1])); w=PI(X,Wd)(np.clip(x,X[0],X[-1])); z=p[...,2]-(0 if cy is None else PI(X,cy)(np.clip(x,X[0],X[-1]))); h=np.where(z>0,t,b); k=(np.abs(p[...,1]/w)**e+np.abs(z/h)**e)**(1/e); d=(k-1)*np.minimum(w,h)*.9; return np.maximum(d,np.maximum(X[0]-x,x-X[-1]))
def ang(P,cz=0.): return np.arccos(np.clip((P[:,2]-cz)/np.maximum(np.hypot(P[:,1],P[:,2]-cz),1e-6),-1,1))/math.pi
def ball(c,r,n=14):
    a=np.linspace(0,math.pi,n//2+1); p=revolve([(r*math.sin(q),-r*math.cos(q)) for q in a],n); return p.V+np.array(c),p.F
def part(k,m,P,F,N,C,UV,W): B.setdefault(k,[]).append(dict(m=m,P=P,F=F,N=N,C=np.broadcast_to(np.asarray(C,float),(len(P),3)).copy(),UV=UV,W=np.broadcast_to(np.asarray(W,float),(len(P),)).copy()))
# ------------------------------------------------------------------ the eels: L long, head at +x
def eel(k,L,prof,hinge,gape,fin,tris,st,eye,er,teeth,nost,lim=None):
    X,T,BO,Wd=[np.array(q,float) for q in zip(*prof)]
    mouth=lambda x:-.10+.02*(x-hinge)
    def jaw(x): return np.clip(x-hinge,0,9)*gape      # how far the lower jaw already hangs in the model
    def f(p):
        x=p[...,0]; z=p[...,2]; y=p[...,1]; q=p.copy(); low=ss(.05,-.25,z-mouth(x)+0*x); q[...,2]=z+jaw(x)*low
        d=body(q,X,T,BO,Wd)
        h=fin[0]*ss(X[0],X[0]+3,x)*ss(hinge-1.0,hinge-4.5,x)+.0; top=PI(X,T)(np.clip(x,X[0],X[-1])); fz=np.abs(z-top*.5)-(top*.5+h); d=smin(d,np.maximum(np.maximum(np.abs(y)-(fin[1]*(1-.55*np.clip((z-top)/np.maximum(h,.05),0,1))),fz),np.maximum(X[0]+.2-x,x-hinge+1.))*.8,.22)      # the long fin down its back
        bt=PI(X,BO)(np.clip(x,X[0],X[-1])); hb=fin[0]*.6*ss(X[0],X[0]+3,x)*ss(hinge-14,hinge-18,x); d=smin(d,np.maximum(np.maximum(np.abs(y)-fin[1]*.8,np.abs(z+bt*.5)-(bt*.5+hb)),np.maximum(X[0]+.2-x,x-hinge+13))*.8,.2)
        # the mouth: cut from the corner forward, rounded at the back; lips left full
        g=jaw(x)*.5; w=PI(X,Wd)(np.clip(x,X[0],X[-1])); cut=np.maximum(np.maximum(np.abs(z-mouth(x)+g)-(g*.92+.03),hinge-x),np.abs(y)-w*3); d=smax(d,-cut,.10)
        hh=PI(X,T)(eye[0]); 
        for s in(-1,1):
            d=smin(d,ell(p,(eye[0]-.05,s*eye[1]*.90,eye[2]+.10),(er*1.9,er*.95,er*1.45)),.30); d=smax(d,-(np.linalg.norm(p-np.array([eye[0],s*(eye[1]+er*.55),eye[2]]),axis=-1)-er*1.04),.06)      # brow and socket
            d=smax(d,-ell(p,(hinge-2.6*er*4*.5-.9,s*PI(X,Wd)(hinge-2.2)*1.04,-.15),(er*1.15,er*.8,er*.75)),.16)      # gill hole
            if nost: d=smin(d,cone(p,(X[-1]-.25,s*.22,.18),(X[-1]+.18,s*.34,.52),.10,.07),.10)
        # cheeks: the big jaw muscle behind the eye; folds of skin under the throat
        d=d+.035*np.sin(x*5.2+np.abs(y)*1.5)*ss(hinge+.2,hinge-1.2,x)*ss(hinge-5.5,hinge-2.5,x)*ss(.0,-.8,z); return d
    zz=max(T.max(),BO.max())+fin[0]+1.4; P,N,F=WAV(f,(X[0],-Wd.max()-.6,-zz-.3),(X[-1]+.45,Wd.max()+.6,zz),st,tris)
    x=P[:,0]; low=ss(.06,-.12,P[:,2]-mouth(x)+jaw(x)*.5)*ss(hinge-.5,hinge+.5,x); inner=(np.abs(P[:,2]-mouth(x)+jaw(x)*.5)<jaw(x)*.52+.05)&(x>hinge-.15)&(np.abs(P[:,1])<PI(X,Wd)(np.clip(x,X[0],X[-1]))*.80)
    part(k,'skin',P,F,N,np.where(inner[:,None],[0,0,0],[1,1,1]),np.c_[(x-X[0])/(X[-1]+.45-X[0]),ang(P)],low)
    for s in(-1,1): V,Fq=ball((eye[0],s*(eye[1]+er*.40),eye[2]),er,26); part(k,'eye',V,Fq,smooth_normals(V,Fq),(1,1,1),np.c_[np.full(len(V),s*.5+.5),0*V[:,0]],0.); B[k][-1]['c']=(eye[0],s*(eye[1]+er*.40),eye[2],er)
    for j,(a,b,h,n) in enumerate(teeth):      # needle teeth in both jaws
        for s in(-1,1):
            for i in range(n):
                x0=a+(b-a)*(i+.5)/n; w=float(PI(X,Wd)(x0))*.74; up=j==0; z0=(mouth(x0)+.03) if up else (mouth(x0)-jaw(x0)-.03); z0=float(z0); hh_=h*(.75+.5*((i*7)%3)/2)
                P0=np.array([[x0,s*w,z0+(.1 if up else -.1)],[x0-.03,s*w*.97,z0-(hh_*.5 if up else -hh_*.5)],[x0-.10,s*w*.93,z0-(hh_ if up else -hh_)]]); t=tube(P0,[.085,.06,.012],7); part(k,'tooth',t.V,t.F,smooth_normals(t.V,t.F),(.96,.95,.88),np.zeros((len(t.V),2)),0. if up else 1.)
    B[k][0]['L']=(float(X[0]),float(X[-1]+.45)); B[k][0]['hinge']=hinge; print(k,len(F))
# honeycomb moray: 42 long, thick as he is tall twice over
M=[(-34,.10,.10,.05),(-32,.55,.5,.18),(-28,1.05,.95,.50),(-20,1.42,1.3,.95),(-10,1.62,1.5,1.25),(-3,1.72,1.62,1.42),(1,1.95,1.75,1.55),(3.4,2.28,1.85,1.62),(5,2.02,1.62,1.48),(6.2,1.50,1.30,1.22),(7.4,1.02,.98,.92),(8.2,.72,.72,.66),(8.6,.34,.38,.36)]
# ------------------------------------------------------------------ whale shark: 44 long
def shark():
    X=[-15,-12,-7,-1,5,11,16,19,21,22.2,22.6]; T=[.45,.8,1.55,2.5,3.1,3.1,2.65,2.1,1.55,1.05,.5]; BO=[.4,.7,1.5,2.6,3.3,3.3,2.7,2.0,1.45,.95,.45]; Wd=[.35,.6,1.5,2.9,3.9,4.25,4.15,3.95,3.6,2.9,1.9]
    def slab(p,o,e,c0,c1,t0,t1,sw,M=None):      # a fin: from o to e, chord c0->c1, thickness t0->t1, swept
        ax=np.array(e,float)-o; L=np.linalg.norm(ax); ax/=L; q=p-np.array(o,float); s=np.clip((q@ax)/L,0,1); xc=q[...,0]-ax[0]*L*s*0-sw*s**1.25*L*0; n=np.cross([1.,0,0],ax); n/=np.linalg.norm(n); h=q@n; c=c0+(c1-c0)*s**.85; t=(t0+(t1-t0)*s); xo=q[...,0]-ax[0]*(q@ax)+sw*s**1.3*-1; u=xo/c; k=(np.abs(u)**2.4+np.abs(h/t)**2)**.5; e=np.clip((q@ax)-(L-c1*1.2),0,9)/(c1*1.2); k=(k*k+e*e)**.5; return np.maximum((k-1)*t*.9,-(q@ax)-.6)
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; d=body(p,X,T,BO,Wd,2.25)
        for s in(-1,1):
            d=smin(d,slab(p,(9.5,s*3.1,-1.3),(5.5,s*10.8,-3.6),2.3,.7,.52,.24,4.2),.5); d=smin(d,slab(p,(-4.5,s*1.6,-1.2),(-6,s*3.6,-2.4),1.0,.4,.24,.16,1.0),.3)
            for zz in(1.55,.55,-.5): w=np.abs((np.hypot(z-zz*PI(X,T)(np.clip(x,-15,22.6))/3.0,0*z)))-.05; d=d-.13*np.exp(-(w/.24)**2)*ss(-14,-6,x)*ss(15,11,x)*(np.abs(y)>.8)      # the long ridges down each flank
            for i in range(5): gx=12.9-i*.85; d=d+.15*np.exp(-((x-gx+.12*(z+.5))/.14)**2)*ss(-2.5,-1.9,z)*ss(1.5,.9,z)*(y*s>1.5)      # gills
            d=smin(d,np.linalg.norm(p-np.array([20.0,s*3.62,-.1]),axis=-1)-.34,.25)
        d=smin(d,slab(p,(-.8,0,2.0),(-2.6,0,6.2),2.1,.55,.36,.20,2.0),.4); d=smin(d,slab(p,(-8.3,0,1.1),(-9.2,0,2.9),.95,.35,.22,.16,.8),.25); d=smin(d,slab(p,(-9.,0,-1.0),(-9.9,0,-2.4),.8,.35,.22,.16,.7),.25)
        d=smin(d,slab(p,(-14.2,0,.1),(-19.6,0,7.2),1.35,.5,.34,.20,1.6),.35); d=smin(d,slab(p,(-14.2,0,-.1),(-17.4,0,-4.0),1.15,.45,.30,.18,1.0),.35)      # the tail
        m=np.maximum(np.maximum(np.abs(z+.05-.10*np.cos(y*.8))-.14,19.5-x),np.abs(y)-3.2); d=smax(d,-m,.10); return d      # the wide flat mouth
    P,N,F=SOL(f,(-21,-11.5,-5.2),(23,11.5,8.2),.17,24000); x=P[:,0]; part('shark','skin',P,F,N,(1,1,1),np.c_[(x+21)/44,(lambda A_,w:np.clip((A_+.05*np.clip(P[:,2]-3.0,0,9))*(1-w)+w*(.26+.035*(np.abs(P[:,1])-4.4)+.40*ss(.0,-.5,N[:,2])),0,.99))(ang(P,-.3),ss(4.35,5.3,np.abs(P[:,1])))],0.)
    for s in(-1,1): V,Fq=ball((20.05,s*3.84,-.1),.24,14); part('shark','eye',V,Fq,smooth_normals(V,Fq),(1,1,1),np.zeros((len(V),2)),0.); B['shark'][-1]['c']=(20.05,s*3.84,-.1,.24)
    B['shark'][0]['L']=(-21.,23.); print('shark',len(F))
# ------------------------------------------------------------------ manta: 26 across
def manta():
    S=13.; lead=lambda a:PI([0,1.4,2.6,5,8,11,13],[4.6,4.5,3.7,2.2,.4,-2.1,-4.3])(np.clip(a,0,S)); trail=lambda a:PI([0,1.4,3.5,6,9,11.5,13],[-5.2,-4.9,-3.4,-2.5,-2.9,-3.9,-4.9])(np.clip(a,0,S)); th=lambda a:PI([0,1.5,3,5,8,11,13],[1.45,1.28,.85,.52,.32,.22,.17])(np.clip(a,0,S))
    def f(p):
        x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; l,t=lead(y),trail(y); c=(l+t)/2; h=(l-t)/2; u=(x-c)/h; w=th(y)*np.sqrt(np.clip(1-u*u,0,1))**1.05*(1+.25*u); d=np.maximum(np.abs(z)-np.maximum(w,.0),np.maximum(np.abs(x-c)-h,y-S)); d=np.where(np.abs(u)>.97,np.maximum(d,(np.abs(u)-.985)*h),d)*.75
        q=p.copy(); q[...,1]=y; d=smin(d,np.maximum(ell(q,(5.1,2.0,-.25),(2.1,.34,.72)),-9+0*x),.35)      # the two scoops by its mouth
        d=smax(d,-np.maximum(np.abs(z+.06)-.30,np.maximum(3.5-x,y-1.42)),.14)      # the open mouth between them
        d=smin(d,np.linalg.norm(q-np.array([3.9,2.42,.28]),axis=-1)-.36,.25)
        for i in range(5): d=d+.10*np.exp(-((x-1.9+i*.72)/.10)**2)*ss(.5,.8,y)*ss(1.9,1.5,y)*(z<0)
        d=smin(d,cone(p,(-4.6,0,.1),(-15,0,.1),.20,.045),.35); d=smin(d,np.maximum(np.abs(p[...,1])-.10,np.maximum(np.abs(x+4.9)-.55+.5*np.clip(z-.2,0,1),np.abs(z-.45)-.6)),.15); return d
    P,N,F=SOL(f,(-15.4,-13.3,-1.9),(7.6,13.3,1.9),.125,16000); fb=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])[:,2]; fb=fb/np.maximum(np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1),1e-9)<-.30; n=len(P); K=F+n*fb[:,None]; u_,iv=np.unique(K,return_inverse=True); bt=u_>=n; P=np.vstack([P,P])[u_]; N=np.vstack([N,N])[u_]; F=iv.reshape(-1,3); part('manta','skin',P,F,N,(1,1,1),np.c_[(P[:,0]+15.4)/23,np.clip(np.abs(P[:,1])/13.3*.5,.002,.497)+np.where(bt,.5,0)],0.)      # back and belly each have their own half of the picture
    for s in(-1,1): V,Fq=ball((4.0,s*2.66,.28),.24,14); part('manta','eye',V,Fq,smooth_normals(V,Fq),(1,1,1),np.zeros((len(V),2)),0.); B['manta'][-1]['c']=(4.0,s*2.66,.28,.24)
    B['manta'][0]['L']=(-15.4,7.6); print('manta',len(F))
# ------------------------------------------------------------------ the giant octopus: body here, one arm (used eight times) along +x
ARM=19.; ar=lambda t:1.02*(1-t)**.95*(1-.15*np.sin(np.pi*t))+.07
def arms_at():      # where each arm leaves the web: angle round the body, seen from above (x right, y away)
    return [math.radians(a) for a in(-20,20,62,118,160,200,-118,-62)]
def octo():
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; q=p.copy(); c,s=math.cos(.42),math.sin(.42); q[...,1]=y*c-(z-6.0)*s*-1*-1; X=p-np.array([0,2.6,8.3]); M=rot_x(-.72); X=X@M      # the great soft bag of the body, leaning back
        d=ell(X,(0,0,0),(3.5,3.1,4.5)); d=d+.16*smooth_noise(p.reshape(-1,3),3,.45).reshape(x.shape)*1.
        d=smin(d,ell(p,(0,.1,4.55),(2.55,2.2,2.2)),.9)
        for sg in(-1,1): d=smin(d,ell(p,(sg*1.95,-.95,5.75),(1.02,.95,1.05)),.45)      # the eyes stand up on their own mounds
        for sg in(-1,1): d=smax(d,-(np.linalg.norm(p-np.array([sg*2.35,-1.62,5.85]),axis=-1)-.62),.10)
        r=np.hypot(x,y); a=np.arctan2(y,x); w=np.zeros_like(r); da=np.stack([np.abs((a-k+math.pi)%TAU-math.pi) for k in arms_at()],0).min(0); hh=2.9*np.exp(-np.clip(r-1.2,0,9)*.42); skirt=np.maximum(z-hh*(1-.30*ss(.1,.45,da))-.25,np.maximum(r-(3.5-.6*ss(.06,.42,da)),-1.2-z)); d=smin(d,skirt*.7,.6); d=smin(d,ell(p,(0,.2,.2),(3.9,3.7,1.5)),.7)
        for k in arms_at(): u=np.array([math.cos(k),math.sin(k)]); d=smin(d,cone(p,(u[0]*1.6,u[1]*1.6,1.9),(u[0]*4.0,u[1]*4.0,1.10),1.45,.80),.55)
        d=smin(d,cone(p,(2.1,-.6,3.3),(3.3,-1.9,3.0),.55,.36),.3); d=smax(d,-cone(p,(2.9,-1.45,3.08),(3.9,-2.7,2.9),.10,.24),.08); return d      # the funnel
    P,N,F=SOL(f,(-6.6,-6.6,-1.6),(6.6,7.2,13.4),.17,17000); part('octo','skin',P,F,N,(1,1,1),np.zeros((len(P),2)),0.)
    for s in(-1,1): V,Fq=ball((s*2.20,-1.42,5.85),.66,30); part('octo','eye',V,Fq,smooth_normals(V,Fq),(1,1,1),np.zeros((len(V),2)),0.); B['octo'][-1]['c']=(s*2.20,-1.42,5.85,.66)
    n,k=72,16; t=np.linspace(0,1,n); a=np.arange(k)/k*TAU; R=ar(t)*(1.14-.14*ss(0,3.5,t*ARM)); flat=np.where(np.sin(a)<-.2,.80,1.); V=np.stack([np.repeat(t*ARM,k),(R[:,None]*np.cos(a)).ravel(),(R[:,None]*np.sin(a)*flat).ravel()],-1); Fs=[]
    for i in range(n-1):
        for j in range(k): A,C=i*k+j,i*k+(j+1)%k; Fs+=[[A,A+k,C+k],[A,C+k,C]]
    V=np.vstack([V,[[0,0,0]],[[ARM+.06,0,0]]]); e=len(V); Fs+=[[e-2,(j+1)%k,j] for j in range(k)][::1]+[[e-1,(n-1)*k+j,(n-1)*k+(j+1)%k] for j in range(k)]; Fs=np.array(Fs); fn=np.cross(V[Fs[:,1]]-V[Fs[:,0]],V[Fs[:,2]]-V[Fs[:,0]]); m=V[Fs].mean(1); m[:,0]=0; 
    if (fn*m).sum()<0: Fs=Fs[:,::-1]
    part('arm','skin',V,Fs,smooth_normals(V,Fs),(1,1,1),np.c_[V[:,0]/ARM,0*V[:,0]],0.)
    x=2.6; i=0
    while x<ARM-.7:      # two rows of suckers, each a rimmed cup
        R_=float(ar(x/ARM)); r=R_*.36
        for s in(-1,1): p=revolve([(0,.10*r),(.50*r,.16*r),(.86*r,.62*r),(1.0*r,.60*r),(1.05*r,.35*r),(.80*r,-.25*r)],12); V=p.V*[1,1,-1]+[x+(.5*r if s>0 else 0),s*R_*.40,-R_*.72]; part('arm','cup',V,p.F[:,::-1],smooth_normals(V,p.F[:,::-1]),np.where((np.hypot(V[:,0]-x-(.5*r if s>0 else 0),V[:,1]-s*R_*.40)<.6*r)[:,None],[.74,.50,.52],[1.,.86,.80]),np.c_[V[:,0]/ARM,0*V[:,0]+1],0.)
        x+=r*2.25; i+=1
    print('octo',len(F),'cups',i*2)
# ------------------------------------------------------------------ skins
def vor(n,W,H,sd,wrap=False):      # cells: distance to the nearest edge between them, and which
    from scipy.spatial import cKDTree; r=rnd(sd); p=r.uniform(0,1,(n,2))*[W,H]
    for _ in range(3): y,x=np.mgrid[0:H:4,0:W:4]; i=cKDTree(p).query(np.c_[x.ravel(),y.ravel()])[1]; c=np.bincount(i,minlength=n); p=np.c_[np.bincount(i,x.ravel(),n)/np.maximum(c,1),np.bincount(i,y.ravel(),n)/np.maximum(c,1)]
    y,x=np.mgrid[0:H,0:W]; w=smooth2(W,H,sd); d,i=cKDTree(p).query(np.c_[(x+w[0]*7).ravel(),(y+w[1]*7).ravel()],k=2); return (d[:,1]-d[:,0]).reshape(H,W),i[:,0].reshape(H,W)
def smooth2(W,H,sd,s=18): r=rnd(sd+9); q=[cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),s) for _ in range(2)]; return [a/a.std() for a in q]
def skins():
    X={}; W,H=2048,384; y,x=np.mgrid[0:H,0:W]; v=y/H; u=x/W; g=smooth2(W,H,1,30)
    e,i=vor(1150,W,H,4); k=.80+.5*rnd(3).uniform(0,1,1150)[i]; net=ss(5.2*k,2.2*k,e)      # honeycomb: dark patches, a pale gold net between them
    dark=np.array([.10,.055,.045])+.05*g[0][...,None]*[1,.6,.4]; pale=np.array([1.,.80,.34])*(1-.45*v[...,None])+np.array([.95,.93,.80])*.45*v[...,None]; X['moray']=dark*(1-net[...,None])+pale*net[...,None]
    q=np.stack([.03+.02*g[0],.16+.07*(1-v)+.03*g[0],.95-.15*v+0*u],-1); yl=np.array([1.,.80,.05]); f=ss(.13,.07,v+.008*g[1])*ss(.99,.955,u)[...]; q=q*(1-f[...,None])+yl*f[...,None]; q=q*(1-.35*(.5+.5*np.sin(u*900+v*9))[...,None]*.25); m=ss(.962,.975,u+.006*g[0])*ss(.30,.38,v); q=q*(1-m[...,None])+yl*m[...,None]; X['ribbon']=q      # blue ribbon eel
    W,H=2048,768; y,x=np.mgrid[0:H,0:W]; v=y/H; u=x/W; g=smooth2(W,H,2,40); c=np.array([.075,.20,.34])*(1+.16*g[0][...,None]); be=ss(.60,.74,v+.02*g[1]); c=c*(1-be[...,None])+np.array([.86,.93,.96])*be[...,None]; r=rnd(8); im=np.zeros((H,W),np.float32)
    for bx in np.arange(.06,.965,.0195):      # its stars: rows of white spots between pale bars
        head=bx>.80; 
        if not head: cv2.line(im,(int(bx*W),0),(int((bx-.004)*W),int(.60*H)),.55,3,cv2.LINE_AA)
        for j,vy in enumerate(np.arange(.02,.66,.052 if not head else .034)):
            for o in((.0098,) if not head else (.003,.0125)): rr=r.uniform(4.2,6.6) if not head else r.uniform(2.6,4.2); cv2.circle(im,(int((bx+o+r.uniform(-.0012,.0012))*W),int((vy+r.uniform(-.006,.006))*H)),int(round(rr)),1.,-1,cv2.LINE_AA)
    im=cv2.GaussianBlur(im,(0,0),.9)*(1-be); c=c*(1-im[...,None]*.9)+np.array([.90,.98,1.])*im[...,None]*.9; X['shark']=c
    W,H=768,768; y,x=np.mgrid[0:H,0:W]; X_=x/W*23-15.4; top=y<H/2; a=(y%(H//2))/(H/2)*13.3; g=smooth2(W,H,5,26); t_=np.array([.045,.075,.14])*(1+.25*g[0][...,None]); sh=np.exp(-((a-3.6+.35*(X_-1.5))/1.5)**2)*ss(-1.6,1.2,X_+.3*g[1])*ss(3.9,2.6,X_)*ss(1.1,2.2,a); t_=t_*(1-sh[...,None])+np.array([.90,.96,1.])*sh[...,None]; ed=ss(2.4,0,X_-np.interp(a,[0,1.4,3.5,6,9,11.5,13.3],[-5.2,-4.9,-3.4,-2.5,-2.9,-3.9,-4.9]))*.35; t_=t_*(1-ed[...,None])+np.array([.30,.45,.60])*ed[...,None]
    b_=np.array([.93,.96,.97])*(1+.03*g[0][...,None]); r=rnd(4)
    sp=np.zeros((H,W),np.float32)
    for i in range(34): cx,cy=r.uniform(-4,1.5),abs(r.normal(0,2.4)); cv2.ellipse(sp,(int((cx+15.4)/23*W),int(H/2+cy/13.3*H/2)),(int(r.uniform(3,9)),int(r.uniform(3,8))),r.uniform(0,90),0,360,1.,-1,cv2.LINE_AA)
    eb=ss(8,12.5,a)*.8; b_=b_*(1-eb[...,None])+np.array([.20,.26,.34])*eb[...,None]; b_=b_*(1-.85*sp[...,None])+np.array([.12,.14,.2])*.85*sp[...,None]; X['manta']=np.where(top[...,None],t_,b_)
    for n,q in X.items(): cv2.imwrite(O+'sk_%s.png'%n,(np.clip(q,0,1)[...,::-1]*255).astype(np.uint8))
if __name__=='__main__':
    eel('moray',42,M,4.6,.20,(.34,.34),17000,.115,(6.55,.98,.62),.30,[(5.1,8.3,.34,9),(5.3,8.1,.30,8)],True)
    R_=[(-32,.06,.06,.04),(-30,.42,.40,.14),(-24,.74,.70,.32),(-12,.90,.84,.42),(-3,.96,.88,.50),(0,1.05,.92,.58),(2,1.10,.92,.62),(3.2,.92,.78,.56),(4.3,.62,.54,.44),(5.1,.40,.36,.30),(5.5,.16,.18,.16)]
    eel('ribbon',38,R_,2.9,.24,(.62,.15),12000,.095,(3.75,.44,.36),.21,[(3.2,5.2,.16,7),(3.3,5.,.14,6)],True)
    shark(); manta(); octo(); skins(); pickle.dump(B,open(O+'beast.pkl','wb')); print({k:sum(len(q['F']) for q in v) for k,v in B.items()})
