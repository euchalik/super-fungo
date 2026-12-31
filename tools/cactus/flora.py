"""the plants and stones of the Palm Springs desert floor, at Fungo's size (1 tile ~ 7 cm). Each stands on u=0 round its own foot. From his photos (creosote, dry brush, brittlebush, cholla, boulders, the fence) and Coachella Valley botany: desert agave, teddy-bear cholla, California barrel, beavertail, ocotillo."""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); from food import *; import food as FD
def _add(s,o,M=np.eye(3),t=(0,0,0),k=1.):      # (the pictures' coordinates come along)
    for m,l in o.items():
        for q in l: s.setdefault(m,[]).append(dict(q,P=(q['P']*k)@np.asarray(M).T+np.array(t,float),N=q['N']@np.asarray(M).T))
    return s
Dish.add=_add
TAU=2*math.pi; GA=2.39996
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def frame(t):
    t=nrm(t); a=np.where(np.abs(t[...,2:3])<.9,np.array([0,0,1.]),np.array([1.,0,0])); s=nrm(np.cross(t,a)); return s,np.cross(s,t)
def spikes(P,D,L,w,cb,ct,n=3):
    """many thin spines at once: roots P, unit directions D, lengths L, root half-widths w: n-sided needles"""
    P=np.asarray(P,float); D=nrm(D); k=len(P); L=np.broadcast_to(L,(k,))[:,None]; w=np.broadcast_to(w,(k,))[:,None]; s,b=frame(D); V=[]
    if n==1:      # one flat sliver each, seen from both sides
        a=(np.arange(k)*2.4)[:,None]; x=s*np.cos(a)+b*np.sin(a); V=np.stack([P-x*w,P+x*w,P+D*L],1); C=np.empty((k,3,3)); C[:,:2]=np.broadcast_to(cb,(k,3))[:,None]; C[:,2]=ct; return V.reshape(-1,3),np.arange(k*3).reshape(-1,3),np.repeat(D,3,0),C.reshape(-1,3)
    for i in range(n): a=TAU*i/n; V.append(P+(s*math.cos(a)+b*math.sin(a))*w)
    V.append(P+D*L); V=np.stack(V,1); F=np.array([[i,(i+1)%n,n] for i in range(n)]); F=(F[None]+np.arange(k)[:,None,None]*(n+1)).reshape(-1,3); C=np.empty((k,n+1,3)); C[:,:n]=np.broadcast_to(cb,(k,3))[:,None]; C[:,n]=ct
    N=np.concatenate([np.stack([s*math.cos(TAU*i/n)+b*math.sin(TAU*i/n) for i in range(n)],1),D[:,None]],1); return V.reshape(-1,3),F,N.reshape(-1,3),C.reshape(-1,3)
def res(P,n):
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); return np.stack([np.interp(t,s,P[:,i]) for i in range(3)],1)
# ---------------------------------------------------------------- the agave
SEC=[(-1,.10),(-.80,-.02),(-.5,-.15),(-.2,-.23),(0,-.25),(.2,-.23),(.5,-.15),(.80,-.02),(1,.10),(.86,-.26),(.55,-.62),(0,-.86),(-.55,-.62),(-.86,-.26)]
def blade(o,S,wf,tf,roll=None,lod=1,teeth=True,sd=0,tint=(1,1,1),up=None,m='agave',spine=True,dip=1.,uv0=0.):
    """one agave blade along S: a channel above, a keel beneath, a horny edge with hooked teeth, a long dark spine. wf/tf: width and thickness along 0..1"""
    r=rnd(sd); n=len(S); t=np.linspace(0,1,n); T=nrm(np.gradient(S,axis=0)); Z=np.array([0,0,1.]) if up is None else np.asarray(up,float); sd_=np.cross(T,Z); bad=np.linalg.norm(sd_,axis=1)<.12; sd_[bad]=np.array([1.,0,0]); sd_=nrm(sd_)
    for i in range(1,n):
        if sd_[i]@sd_[i-1]<0: sd_[i]*=-1
    N=nrm(np.cross(sd_,T)); a=(roll(t) if roll is not None else 0*t)[:,None]; s=sd_*np.cos(a)+N*np.sin(a); N=N*np.cos(a)-sd_*np.sin(a); w=np.maximum(wf(t),.012)[:,None]/2; tz=np.clip((1-t)/.34,0,1)[:,None]**.75; h=np.maximum(tf(t)[:,None]*tz,np.minimum(w*1.1,.03)); sec=SEC if lod==1 else [SEC[i] for i in(0,2,4,6,8,11)]; K=len(sec); wv=.02*np.sin(t*40+r.uniform(0,6))[:,None]
    V=np.stack([S+s*w*x*(1+(wv if abs(x)>.7 else 0))+N*h*(y*(dip if y<0 and i<(9 if lod==1 else 5) else 1)) for i,(x,y) in enumerate(sec)],1); F=[]
    for i in range(n-1):
        for k in range(K): a,b=i*K+k,i*K+(k+1)%K; c,d=a+K,b+K; F+=[[a,b,d],[a,d,c]]
    F=np.array(F); V_=V.reshape(-1,3); C_=np.tile(np.asarray(tint,float),(len(V_),1)); fn=np.cross(V_[F[:,1]]-V_[F[:,0]],V_[F[:,2]]-V_[F[:,0]]); cen=np.repeat(S,K,0)-0
    if (fn*(V_[F].mean(1)-cen[F].mean(1))).sum()<0: F=F[:,::-1]
    xs=np.array([x for x,_ in sec]); UV=np.stack([np.tile(.5+.5*xs,n),np.repeat(uv0+(1-uv0)*t,K)],-1); under=np.tile([1 if i<(9 if lod==1 else 5) else .86 for i in range(K)],n); C_*=under[:,None]; q=dict(P=V_,F=F,N=smooth_normals(V_,F),C=C_,UV=UV); o.setdefault(m,[]).append(q)
    if teeth:
        L=np.linalg.norm(np.diff(S,axis=0),axis=1).sum(); st=.50 if lod==1 else .7; P,D,Ln=[],[],[]
        for g in(-1,1):
            z=.10+r.uniform(0,st/L)
            while z<.93: k=z*(n-1); i=int(k); f=k-i; p=S[i]*(1-f)+S[min(i+1,n-1)]*f; ww=w[i,0]*(1-f)+w[min(i+1,n-1),0]*f; e=p+s[i]*g*ww*.985+N[i]*h[i]*.10; P.append(e); D.append(s[i]*g-T[i]*r.uniform(-.1,.75)+N[i]*.12); Ln.append(min(.20,.10+.10*ww)*r.uniform(.75,1.2)); z+=st/L*r.uniform(.75,1.25)
        if P: P=np.array(P); V,F,N_,C=spikes(P,D,np.array(Ln),np.array(Ln)*.30,(.62,.52,.40),(.20,.12,.09),3); o.put('horn',V,F,N_,C)
    if spine: tp=S[-1]-T[-1]*.10; wl=float(wf(np.array([.55]))[0]); V,F,N_,C=spikes([S[-1]-T[-1]*(.16+.10*wl)],[T[-1]],[.50+.44*wl],[.034+.020*wl],(.15,.10,.08),(.36,.29,.23),5 if lod==1 else 4); o.put('horn',V,F,N_,C)
    return S,s,N
def agave(R=5.,n=34,sd=0,lod=1,skip=(),lo=0.05,hi=1.42,tall=1.,lim=None,col=(1,1,1)):
    """a rosette of stiff blades spiraling out of a tight cone; skip: azimuths left open for others"""
    o=Dish(); r=rnd(sd)
    for i in range(n):
        k=(i+.5)/n; az=i*GA+U(r,-.10,.10)
        if any(abs(math.atan2(math.sin(az-s),math.cos(az-s)))<w for s,w in skip): continue
        e=lo+(hi-lo)*k**.80+U(r,-.06,.06); L=R*(.86+.34*math.sin(min(1,k*1.5)*math.pi*.5)-.42*max(0,k-.72)/.28)*U(r,.93,1.07); W=R*.215*(1.08-.42*k)*U(r,.92,1.08); N=(12 if lod==1 else 9 if lod==2 else 6); t=np.linspace(0,1,N); q=e-.22*t*(1-k)+U(r,-.03,.12)*t*t; ds=L/(N-1); c,s_=math.cos(az),math.sin(az); rr=.16*R*(1-k)*.6+np.r_[0,np.cumsum(np.cos(q[:-1])*ds)]; hh=(.10+.10*k)*R*tall+np.r_[0,np.cumsum(np.sin(q[:-1])*ds)]; sw=U(r,-.10,.10)*L*t**2
        S=np.stack([c*rr-s_*sw,s_*rr+c*sw,hh],1)
        if lim is not None and not lim(S): continue
        g=U(r,.84,1.08); tn=np.array([g*U(r,.96,1.04),g,g*U(r,.94,1.06)])*col
        if k<.10 and r.uniform()<.5: tn=np.array([1.25,.86,.55])*.72*g     # last year's, gone to straw
        blade(o,S,lambda t,W=W:W*(.62+.50*np.sin(np.clip(t*2.0,0,1)*1.57))*np.clip(1-np.clip((t-.40)/.60,0,1)**1.55,0,1)**.9+.03,lambda t,W=W:W*(.46-.30*t),None,lod,lod>=1,sd*97+i,tn,dip=.8)
    if lod==1: o.part('agave_',rv([(0,0),(R*.13,0),(R*.15,R*.10),(R*.09,R*.26),(0,R*.30)],18),(.50,.58,.46))
    return o
def bloom(o,c,R,sd,n=26,m='petal'):
    """a head of agave flowers: yellow tubes standing up, stamens bristling past them"""
    r=rnd(sd); c=np.asarray(c,float); P,D,L=[],[],[]
    for i in range(n):
        z=1-1.25*(i+.5)/n; a=i*GA; q=math.sqrt(max(0,1-z*z)); d=nrm([q*math.cos(a),q*math.sin(a),z*.8+.45]); p=c+d*R*.30; t=np.array([0,.3,.75,1.]); ax=p+d*np.outer(t,[1,1,1])*R*.62; g=U(r,.86,1.1); s=tube(ax,np.array([.055,.085,.10,.115])*R*1.15,5,None,False); o.put(m,s.V,s.F,None,mix((.60,.62,.20),(.96,.80,.20),np.clip(((s.V-p)@d)/(R*.55),0,1))*g)
        for j in range(4): e=nrm(d+r.normal(0,.22,3)); P.append(ax[-1]-d*.02); D.append(e); L.append(R*U(r,.30,.46))
    V,F,N,C=spikes(P,D,np.array(L),.024*R+.006,(.90,.78,.30),(.98,.86,.42),1); o.put('petal',V,F,N,C)
def stalk(H,r0=.42,sd=0,flowers=True,bend=0.,lod=1,x=0.):
    """the agave's one great flower stalk: jointed green-brown wood, dry bracts clasped to it, heads of yellow flowers up its top third. Returns the feeding spots too"""
    o=Dish(); r=rnd(sd); n=34 if lod==1 else 12; t=np.linspace(0,1,n); P=np.stack([bend*t**2+.05*np.sin(t*9+sd),0*t,H*t],1); R=r0*(1.10-.62*t); s=tube(P,R,16 if lod==1 else 7,lambda a:1+.03*np.sin(a*5)+.02*np.sin(a*11+1)); C=mix((.47,.45,.30),(.58,.56,.34),np.clip(.5+.6*nz(s.V*[1,1,.25],sd,2.),0,1)); C=mix(C,(.50,.36,.28),np.clip(nz(s.V,sd+3,.9)-.2,0,1)*.7); o.put('stem',s.V,s.F,None,C); feed=[]
    k=0; z=.5
    while z<H*(.70 if flowers else .92):      # bracts
        a=k*GA; tt=z/H; b=r0*(1.10-.62*tt); L=U(r,1.2,1.7)*(1-.35*tt); wd=b*1.25
        def f(u,v,a=a,z=z,b=b,L=L,wd=wd,tt=tt): th=a+(u-.5)*2*wd/b*np.clip(1-v,0,1)**.7*.62; rr=b*1.04+.02+.10*v**3; return np.stack([bend*tt**2+rr*np.cos(th),rr*np.sin(th),z+L*v],-1)
        p=sheet(f,5,7 if lod==1 else 4); o.put('leafk',p.V,p.F,None,mix((.60,.50,.34),(.36,.26,.19),p.v**1.5)*U(r,.85,1.1)); k+=1; z+=U(r,1.0,1.5)
    if flowers:
        nb=17 if lod==1 else 9
        for i in range(nb):
            tt=.66+.34*(i/(nb-1)); a=i*GA+.4; p=np.array([bend*tt**2,0,H*tt]); L=(1.75-1.35*((tt-.66)/.34))*U(r,.85,1.1); d=np.array([math.cos(a),math.sin(a),0]); e=p+d*L+[0,0,.45*L+.15]; q=spl([p,p+d*L*.55+[0,0,.10],e],7); s=tube(q,np.linspace(.10,.055,7),6); o.put('stem',s.V,s.F,None,(.52,.52,.30)); bloom(o,e,.78*(1-.35*(tt-.66)/.34),sd*31+i,24 if lod==1 else 9); feed.append((e.tolist(),d.tolist()))
    return o,feed
# ---------------------------------------------------------------- cacti
def joint(o,a,b,R,sd,dens=1.,old=0.):
    """one cholla joint: a fat green sausage under a coat of straw-gold spines, silver where the light catches"""
    r=rnd(sd); a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); T=nrm(b-a); m=7; t=np.linspace(0,1,m); q=a+np.outer(t,b-a); rr=R*np.array([.55,.86,1,1,.95,.78,.30]); s=tube(q,rr,6); o.put('cact',s.V,s.F,None,mix((.40,.45,.24),(.24,.17,.11),old))
    n=int(max(20,84*dens*L*R/1.2**2*1.3)); z=(np.arange(n)+.5)/n; an=np.arange(n)*GA; S,B=frame(T[None]); base=np.interp(z,t,rr); c=a+np.outer(z*1.02,b-a); d=S*np.cos(an)[:,None]+B*np.sin(an)[:,None]; P=c+d*base[:,None]*.96; k=4; PP=np.repeat(P,k,0); D=np.repeat(d,k,0)+r.normal(0,.55,(n*k,3))+T*.25; tipk=np.repeat(np.clip((z-.86)/.14,0,1),k)[:,None]; D+=T*tipk*1.4; g=r.uniform(.8,1.1,(n*k,1)); cb=mix((.74,.62,.34),(.30,.21,.15),old)*g; ct=mix((.98,.93,.72),(.42,.32,.24),old)*g
    V,F,N,C=spikes(PP,D,R*r.uniform(.75,1.35,n*k),.027+.022*R,cb,ct,1); o.put('spine',V,F,N,C)
def cholla(H=7.,sd=0,dens=1.):
    o=Dish(); r=rnd(sd); tr=spl([[0,0,-.3],[U(r,-.2,.2),U(r,-.2,.2),H*.28],[U(r,-.5,.5),U(r,-.4,.4),H*.56]],9); s=tube(tr,np.linspace(.46,.34,9)*H/7,10,lambda a:1+.10*np.sin(a*5)); o.put('bark',s.V,s.F,None,(.20,.15,.12))
    n=int(60*dens*H/7); z=r.uniform(.1,1,n); P=res(tr,60)[(z*59).astype(int)]; a=r.uniform(0,TAU,n); d=np.stack([np.cos(a),np.sin(a),r.uniform(-.5,.3,n)],1); V,F,N,C=spikes(np.repeat(P+nrm(d)*.36*H/7,4,0),np.repeat(d,4,0)+r.normal(0,.5,(n*4,3)),r.uniform(.25,.5,n*4)*H/7,.022,(.26,.19,.14),(.40,.31,.24),1); o.put('spine',V,F,N,C)
    kk=H/7
    def grow(p,d,lv,L,R):
        b=p+nrm(d)*L; joint(o,p,b,R,int(r.integers(1e6)),dens*.8,old=(.45 if lv==0 else .12 if lv==1 else 0))
        if lv>=3: return
        for k in range((2,3,2)[lv]):
            if lv and r.uniform()<.22: continue
            e=nrm(nrm(d)*1.0+r.normal(0,.50,3)+[0,0,.42]); grow(b-nrm(d)*R*.5,e,lv+1,L*U(r,.74,.92),R*U(r,.88,.97))
    top=tr[-1]
    for k in range(6): a=k*GA; z=.58+.07*k; p=res(tr,50)[int(z*49)]; grow(p,np.array([math.cos(a)*1.0,math.sin(a)*1.0,U(r,.25,.75)]),0,1.25*kk*U(r,.9,1.15),.33*kk)
    grow(top-[0,0,.1],np.array([.1,0,1.]),1,1.2*kk,.33*kk)
    for k in range(3): x,y=r.normal(0,H*.22,2); joint(o,(x,y,.28),(x+U(r,-.6,.6),y+U(r,-.6,.6),.30),.30*H/7,sd*7+k,dens,.35)       # fallen ones on the ground
    return o
def barrel(H=3.4,R=1.35,sd=0,lod=1,lean=0.,fl=True):
    """California barrel: deep straight ribs, areoles down each, red spines crossing over, yellow flowers in a ring at the crown"""
    o=Dish(); r=rnd(sd); nr=int(round(15+R*3)); K=nr*(4 if lod==1 else 2); M=18 if lod==1 else 9; t=np.linspace(0,1,M); th=np.arange(K)/K*TAU; pr=R*np.where(t<.16,.80+.20*np.sin(t/.16*1.57),1)*np.where(t>.62,np.sqrt(np.clip(1-np.clip((t-.62)/.385,0,1)**2.2,0,1)),1); hh=H*np.where(t>.94,.94+(t-.94)*.15,t)
    def rib(a): x=(a*nr/TAU)%1; return 1-.17*np.abs(np.sin(x*math.pi+math.pi/2))**1.6
    tw=lambda z:.10*z/H; rr=pr[None]*(rib(th)[:,None]*np.clip(1.05-.0*t,0,1)[None]); A=th[:,None]+tw(hh)[None]; V=np.stack([rr*np.cos(A),rr*np.sin(A),np.broadcast_to(hh,rr.shape)],-1).reshape(-1,3); F=[]
    for i in range(K):
        for j in range(M-1): a,b=i*M+j,((i+1)%K)*M+j; F+=[[a,b,b+1],[a,b+1,a+1]]
    ed=np.repeat(1-(1-rib(th))/.17,M); C=mix((.23,.31,.17),(.44,.52,.28),ed); low=np.clip(1-V[:,2]/(H*.22),0,1); C=mix(C,(.46,.38,.27),low*.75); Ln=rot_x(0)@rot_y(lean); o.put('cact',V@Ln.T,np.array(F),None,C*(1+.08*nz(V,sd,3.))[:,None]); P,D,L,W,cb,ct=[],[],[],[],[],[]
    for i in range(nr):
        a0=(i+.0)/nr*TAU; z=.09*H+U(r,0,.2)
        while z<H*.99:
            tt=np.interp(z,hh,t); q=np.interp(tt,t,pr); a=a0+tw(z); d=np.array([math.cos(a),math.sin(a),0]); sl=(np.interp(tt+.03,t,pr)-np.interp(tt-.03,t,pr))/max(.06*H,1e-3); n=nrm(d+[0,0,-sl]); p=d*q*.99+[0,0,z]; s=np.array([-d[1],d[0],0]); up=np.cross(n,s)*-1; k=9 if lod==1 else 5; f=.55+.45*min(1,z/(H*.5))
            for j in range(k):
                b=j/k*TAU+U(r,-.2,.2); e=(s*math.cos(b)+up*math.sin(b))*.95+n*U(r,.25,.6); P.append(p); D.append(e); L.append(R*U(r,.24,.36)*f); W.append(.020+.008*R); g=U(r,.8,1.1); red=U(r,0,1); cb.append(mix((.62,.20,.14),(.80,.52,.30),red)*g); ct.append(mix((.86,.50,.34),(.92,.76,.52),red)*g)
            P.append(p); D.append(n+up*U(r,-.5,.3)); L.append(R*.50*f); W.append(.034+.012*R); cb.append((.66,.18,.13)); ct.append((.90,.60,.38)); z+=(.34 if lod==1 else .62)*(1-.45*max(0,tt-.7)/.3)
    V,F,N,C=spikes(P,D,np.array(L),np.array(W)*1.25,np.array(cb),np.array(ct),1); o.put('spine',V@Ln.T,F,N@Ln.T,C); s=rv([(0,H*.95),(R*.26,H*.955),(R*.20,H*.985),(0,H*.99)],18); o.put('wool',s.V@Ln.T,s.F,None,(.78,.70,.52))
    if fl and lod==1:
        for k in range(int(r.integers(4,9))): a=k*GA; c=np.array([math.cos(a)*R*.36,math.sin(a)*R*.36,H*.96]); flower(o,(c)@Ln.T,nrm(np.array([math.cos(a)*.5,math.sin(a)*.5,1.]))@Ln.T,R*.30,(.93,.80,.22),(.80,.42,.14),sd+k,9)
    return o
def flower(o,c,n,R,col,cc,sd,k=10,m='petal'):
    r=rnd(sd); n=nrm(n); s,b=frame(n[None]); s,b=s[0],b[0]; c=np.asarray(c,float)
    for ring,(rk,up,q) in enumerate(((1.,.42,k),(.72,.85,k-2)) if k!=8 else ((1.,.34,13),)):
        for i in range(q):
            a=(i+.5*ring)/q*TAU+U(r,-.08,.08); d=s*math.cos(a)+b*math.sin(a); x=np.cross(n,d); w=R*.36*rk
            def f(u,v,d=d,x=x,w=w,rk=rk,up=up): g=np.sin(np.clip(v*.92+.08,0,1)**.8*math.pi)**.7; return c+d*(R*rk*v)[...,None]*1.0+x*((u-.5)*2*w*g)[...,None]+n*(R*rk*up*v**1.4+R*.10*(2*u-1)**2)[...,None]
            p=sheet(f,3,3); o.put(m,p.V,p.F,None,mix(cc,col,np.clip(p.v*1.8,0,1))*U(r,.9,1.08))
    P=[c+n*R*.06]*16; D=[n+s*r.normal(0,.35)+b*r.normal(0,.35) for _ in P]; V,F,N,C=spikes(P,D,R*.42,.030*R+.004,(.88,.74,.26),(.96,.84,.34),1); o.put('petal',V,F,N,C)
def pear(s=1.,sd=0,lv=3,fl=True):
    """beavertail: blue-gray pads with no long spines, only rows of rusty dots; hot pink flowers along the rims"""
    o=Dish(); r=rnd(sd); pads=[]
    def pad(c,up,wd,a,b,l):
        nn=nrm(np.cross(up,wd)); nu,nv=20,9; th=np.linspace(0,TAU,nu+1)[:-1]; ph=np.linspace(-1,1,nv); V=[]; ph0=U(r,0,6); cv=U(r,-.10,.10)
        for p in ph:
            q=np.sqrt(max(0,1-abs(p)**2.4)); 
            for t in th: x,y=math.cos(t)*q,math.sin(t)*q; k=1+.10*x-.10*(x<-.5)*(-x-.5); V.append(c+up*(a*x)+wd*(b*y*k*(1+.03*math.sin(3*t+ph0)))+nn*(p*.125*s*(1-.15*x)+cv*s*(y*y)))
        V=np.array(V); F=[]
        for i in range(nv-1):
            for j in range(nu): e,f=i*nu+j,i*nu+(j+1)%nu; F+=[[e,f,f+nu],[e,f+nu,e+nu]]
        F=np.array(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); 
        if (fn*(V[F].mean(1)-c)).sum()<0: F=F[:,::-1]
        x=((V-c)@up)/a; y=((V-c)@wd)/b; rim=np.clip(np.hypot(x,y)*1.02-.78,0,1)/.22; g=U(r,.9,1.08); C=mix((.45,.55,.50),(.56,.66,.60),np.clip(.5+.6*nz(V,sd,1.6/s),0,1)); C=mix(C,(.56,.42,.50),np.clip(rim,0,1)*.42); C=mix(C,(.50,.44,.32),np.clip(-x-.62,0,1)*1.6*(l==0)); o.put('pad',V,F,None,C*g); pads.append((c,up,wd,nn,a,b,l)); P,D=[],[]
        for i in range(-3,4):
            for j in range(-4,5):
                x,y=(i+.5*(j%2))*.30,j*.235
                if x*x+y*y>.86: continue
                for g in(-1,1): q=max(0,1-(x*x+y*y))**(1/2.4); P.append(c+up*a*x+wd*b*y+nn*(g*.125*s*q*(1-.15*x)+cv*s*y*y)); D.append(nn*g)
        k=2; P=np.repeat(P,k,0); D=np.repeat(D,k,0)+r.normal(0,.35,(len(P),3)); V,F,N,Cc=spikes(P,D,.055*s,.030*s,(.46,.26,.15),(.66,.42,.24)); o.put('spine',V,F,N,Cc)
        if l<lv-1:
            for k in range(2 if r.uniform()<.75 else 1+(l==0)): an=U(r,-.95,.95)+(.0 if k==0 else (.8 if r.uniform()<.5 else -.8)); rp=c+up*a*math.cos(an)*.94+wd*b*math.sin(an)*.94; u2=nrm(up*math.cos(an)+wd*math.sin(an)+[0,0,.55]); w2=nrm(np.cross([U(r,-.4,.4),U(r,-.4,.4),0]+np.cross(u2,wd),u2)); a2=a*U(r,.76,.96); pad(rp+u2*a2*.93,u2,w2,a2,b*U(r,.80,.96),l+1)
    for k in range(2+int(r.integers(2))): az=U(r,-.7,.7); wd=np.array([math.cos(az),math.sin(az),0]); up=nrm([U(r,-.35,.35),U(r,-.25,.25),1.]); wd=nrm(wd-up*(wd@up)); a=U(r,1.0,1.3)*s; c=np.array([(k-.8)*1.35*s+U(r,-.2,.2),U(r,-.5,.5)*s,a*.86]); pad(c,up,wd,a,a*.80,0)
    if fl:
        for c,up,wd,nn,a,b,l in pads:
            if l<1: continue
            for k in range(3): 
                an=(k-1)*.52+U(r,-.15,.15); e=nrm(up*math.cos(an)+wd*math.sin(an)); p=c+up*a*math.cos(an)*.985+wd*b*math.sin(an)*.985; z=r.uniform()
                if z<.55: s_=tube([p-e*.05*s,p+e*.16*s,p+e*.30*s],[.10*s,.135*s,.115*s],8); o.put('pad',s_.V,s_.F,None,(.58,.50,.50)); flower(o,p+e*.28*s,e,.52*s,(.86,.16,.46),(.96,.62,.52),sd*13+k+l*7+len(o),9)
                elif z<.9: s_=tube([p-e*.05*s,p+e*.18*s,p+e*.36*s,p+e*.44*s],[.09*s,.13*s,.10*s,.02*s],8); o.put('pad',s_.V,s_.F,None,mix((.58,.46,.48),(.80,.20,.42),np.clip(((s_.V-p)@e)/(.4*s),0,1)))
    return o
def ocotillo(H=12.,sd=0,n=11):
    o=Dish(); r=rnd(sd); feed=[]; LP,LD,LL=[],[],[]
    for k in range(n):
        a=k*GA+U(r,-.3,.3); sp=U(r,.14,.50); L=H*U(r,.72,1.05); t=np.linspace(0,1,14); w=np.cumsum(r.normal(0,.05,(14,2)),0); P=np.stack([math.cos(a)*(sp*.75*L*t**1.5+.10*L*t)+w[:,0]*t,math.sin(a)*(sp*.75*L*t**1.5+.10*L*t)*.8+w[:,1]*t,L*t*(1-.05*t*sp)-.2],1); s=tube(P,np.linspace(.135,.045,14)*H/12,8,lambda q:1+.16*np.sin(q*5)); st=np.sin(s.V[:,2]*5+s.th*3); o.put('bark',s.V,s.F,None,mix((.36,.33,.27),(.52,.50,.42),np.clip(.5+.5*st,0,1)))
        for j in range(int(L*4.2)):
            z=U(r,.06,.95); q=z*13; i=int(q); p=P[i]*(1-q+i)+P[min(13,i+1)]*(q-i); b=U(r,0,TAU); d=np.array([math.cos(b),math.sin(b),U(r,.1,.7)]); LP.append(p+nrm(d)*.09); LD.append(d); LL.append(U(r,.22,.40))
        T=nrm(P[-1]-P[-2]); tip=P[-1]
        for j in range(20): q=j/20; b=j*GA; c=tip+T*(q*1.5); d=nrm(np.array([math.cos(b),math.sin(b),0])*(1-.6*q)+T*.7); f=tube([c,c+d*.16,c+d*(.40-.18*q)],[.026,.054,.036],4,caps=False); o.put('petal',f.V,f.F,None,mix((.70,.10,.05),(.95,.30,.12),np.clip(((f.V-c)@d)/.35,0,1)))
        if P[-1][1]<.6: feed.append(((tip+T*.7).tolist(),[math.cos(a),min(-.3,math.sin(a)),.1]))
    leaves(o,LP,LD,LL,.42,((.30,.42,.13),(.46,.56,.20)),sd); V,F,N,C=spikes(np.array(LP)[::2],np.array(LD)[::2]*[1,1,.4],.26,.014,(.40,.34,.28),(.62,.56,.48)); o.put('spine',V,F,N,C); return o,feed
def leaves(o,P,D,L,ar,cols,sd,m='leafk',cup=.25):
    """many small leaves at once: a folded diamond each (4 triangles)"""
    r=rnd(sd+5); P=np.asarray(P,float); D=nrm(D); k=len(P); L=np.broadcast_to(np.asarray(L,float),(k,))[:,None]; s,b=frame(D); a=r.uniform(0,TAU,k)[:,None]; x=s*np.cos(a)+b*np.sin(a); y=np.cross(D,x); w=L*ar*.5; V=np.stack([P,P+D*L*.42+x*w+y*w*cup,P+D*L*.45,P+D*L*.42-x*w+y*w*cup,P+D*L],1); F=np.array([[0,1,2],[0,2,3],[1,4,2],[2,4,3]]); F=(F[None]+np.arange(k)[:,None,None]*5).reshape(-1,3); g=r.uniform(0,1,(k,1)); C=mix(cols[0],cols[1],g[:,0])[:,None]*np.array([.86,1,.92,1,1.06])[None,:,None]; N=np.stack([y,y+x*.4,y,y-x*.4,y],1); o.put(m,V.reshape(-1,3),F,nrm(N.reshape(-1,3)),C.reshape(-1,3))
# ---------------------------------------------------------------- the brush
def twigs(o,sd,H,n0,spread,lv,col,m='bark',r0=.10,wob=.12,ends=None,sides=5,split=(2,4),up=.35,sh=.62):
    r=rnd(sd); E=[]
    def go(p,d,L,R,l):
        k=6 if l==0 else 4 if l<3 else 3; P=[p]; 
        for i in range(k): d=nrm(d+r.normal(0,wob,3)+[0,0,up*.12]); P.append(P[-1]+d*L/k)
        s=tube(P,np.linspace(R,R*.62,k+1),max(3,sides-1-l),caps=False); o.put(m,s.V,s.F,None,mix(col[0],col[1],min(1,l/max(1,lv)))*U(r,.85,1.1))
        if l>=lv: E.append((P[-1],d,P)); return
        for j in range(int(r.integers(*split))): i=int(r.integers(max(1,k//2),k+1)); go(P[i],nrm(d+r.normal(0,.55,3)+[0,0,up*.3]),L*sh*U(r,.75,1.15),R*.60,l+1)
    for i in range(n0): a=i*GA+U(r,-.3,.3); e=U(r,*spread); go(np.array([math.cos(a)*.18,math.sin(a)*.18,-.15]),np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]),H*.46*U(r,.75,1.1),r0*H/12,0)
    return E
def creosote(H=14.,sd=0,dens=1.,lf=1.):
    """creosote: dark bare stems fanning up from the ground, olive leaves only out at the ends, a few yellow flowers and white tufts"""
    o=Dish(); r=rnd(sd); E=twigs(o,sd,H,int(17*dens),(.50,1.35),3,((.17,.14,.12),(.34,.28,.20)),r0=.125,wob=.10,split=(2,4),up=.5); P,D,L=[],[],[]
    for e,d,Q in E:
        for j in range(int(12*dens*lf)): q=Q[int(r.integers(1,len(Q)))]; P.append(q+r.normal(0,.12,3)*H/14); D.append(d+r.normal(0,.65,3)); L.append(U(r,.26,.44)*H/14*lf**-.35)
    leaves(o,P,D,L,.60,((.25,.30,.10),(.48,.50,.18)),sd)
    for j in range(int(9*dens)): e,d,_=E[int(r.integers(len(E)))]; flower(o,e,d,.20*H/14*1.3,(.95,.78,.16),(.86,.62,.12),sd+j,5)
    return o
def drybrush(H=7.,sd=0,dens=1.):
    """the bleached twiggy bush in both his photos: bone-gray, zigzag, no leaves"""
    o=Dish(); twigs(o,sd,H*1.18,int(13*dens),(.18,1.35),4,((.46,.40,.36),(.74,.67,.59)),m='bark',r0=.10,wob=.20,sides=6,split=(2,4),up=.25,sh=.66); return o
def brittle(H=3.2,sd=0,fl=True,dens=1.):
    """brittlebush: a mound of silver-felted leaves, yellow daisies held above it on thin stems"""
    o=Dish(); r=rnd(sd); E=twigs(o,sd,H,int(12*dens),(.35,1.3),1,((.50,.44,.36),(.60,.58,.48)),r0=.26,wob=.12,split=(2,3),sides=5)
    for e,d,Q in E:
        for j in range(9):
            q=Q[-1-(j%3)]; a=j*GA; dd=nrm(d*.5+np.array([math.cos(a),math.sin(a),.35])); L=U(r,.62,1.05)*H/3.2; s,b=frame(dd[None]); s=s[0]; n=np.cross(s,dd); n=n if n[2]>0 else -n; w=L*.30
            def f(u,v,q=q,dd=dd,s=s,n=n,L=L,w=w): g=np.sin(np.clip(v*.94+.06,0,1)**.75*math.pi)**.75*(1+.10*np.sin(v*17)); return q+dd*(L*v)[...,None]+s*((u-.5)*2*w*g)[...,None]+n*(L*(.10*np.abs(2*u-1)*g-.22*v*v))[...,None]
            p=sheet(f,3,5); vein=np.abs(p.u-.5)<.05; o.put('leafk',p.V,p.F,None,np.where(vein[:,None],(.78,.80,.72),mix((.56,.61,.53),(.72,.76,.68),U(r,0,1)))*(1-.12*np.abs(2*p.u-1))[:,None])
    if fl:
        for j in range(int(9*dens)):
            e,d,_=E[int(r.integers(len(E)))]; t=e+np.array([U(r,-.5,.5),U(r,-.5,.5),U(r,1.1,1.9)])*H/3.2; s=tube(spl([e,(e+t)/2+r.normal(0,.08,3),t],6),.024,5,caps=False); o.put('stem',s.V,s.F,None,(.56,.54,.34)); nn=nrm([U(r,-.5,.5),U(r,-.8,.1),1.]); flower(o,t,nn,.42*H/3.2,(.97,.78,.12),(.93,.62,.08),sd*3+j,8); q=rv([(0,-.03),(.11,0),(.12,.06),(.06,.11),(0,.12)],10); M=np.stack(list(x[0] for x in frame(nn[None]))+[nn],1); o.put('petal',q.V*H/3.2@M.T+t+nn*.03,q.F,None,(.78,.46,.08))
    return o
def grass(H=1.5,sd=0,n=16,cols=((.52,.44,.24),(.86,.74,.46)),spread=.55):
    o=Dish(); r=rnd(sd); V,F,C,N=[],[],[],[]
    for i in range(n):
        a=U(r,0,TAU); ln=U(r,.1,spread); L=H*U(r,.55,1.1); w=U(r,.020,.036); b=np.array([r.normal(0,.13),r.normal(0,.13),-.05]); d=np.array([math.cos(a),math.sin(a),0]); x=np.array([-math.sin(a),math.cos(a),0]); q=r.uniform(); m=5
        for j in range(m): t=j/(m-1); p=b+d*(L*(ln*t+.55*ln*t**2.4))+[0,0,L*(t-.28*ln*t**3)]; g=w*(1-t*.94); k=len(V); V+=[p-x*g,p+x*g]; c=mix(cols[0],cols[1],min(1,t*1.2))*(.82+.32*q); C+=[c,c]; N+=[nrm(d*-.5+[0,-.5,.8])]*2; F+=[[k,k+1,k+3],[k,k+3,k+2]] if j<m-1 else []
    o.put('grass',np.array(V),np.array(F),np.array(N),np.array(C)); return o
def rock(rx,rd,H,sd=0,flat=0.,tris=2600,top=None,tp=0.):
    """a pale granite boulder, corners worn round, a broad face split off, hollows where it has spalled. flat: how level its top is; top: exact height of the tread"""
    r=rnd(sd); pl=[]; a0=U(r,0,TAU)
    for k in range(7): a=a0+k*TAU/7+U(r,-.3,.3); pl.append((nrm([math.cos(a),math.sin(a),U(r,-.15,.55)]),U(r,.74,.95)))
    s=np.array([rx,rd,H]); m=min(rx,rd,H)
    def f(p):
        q=(p-[0,0,H*.42])/(s*[1,1,.60]); q=q*np.stack([1+tp*np.clip(q[...,2],-1,1)]*2+[np.ones(q.shape[:-1])],-1); d=(np.sum(np.abs(q)**2.5,-1)**(1/2.5)-1)
        for n,c in pl: d=smax(d,(q@n)-c,.16)
        Q=p.reshape(-1,3)/m; w=(.050*smooth_noise(Q,sd,2.0)+.030*smooth_noise(Q,sd+1,5.)+.016*smooth_noise(Q,sd+2,11.)).reshape(q.shape[:-1]); cr=np.abs(smooth_noise(Q,sd+3,1.3)).reshape(q.shape[:-1]); d=d+w+.05*np.exp(-(cr/.05)**2)
        d=d*m*.8
        if flat>0: d=smax(d,p[...,2]-(top if top is not None else H)+ (w-.05)*m*.25,.35*flat)
        return d
    st=max(rx,rd,H)/17; P,N,F=solid(f,(-rx*1.15,-rd*1.15,-.25*H-.2),(rx*1.15,rd*1.15,H*1.1),st,tris); C=mix((.58,.53,.45),(.74,.69,.60),np.clip(.5+.6*nz(P/m,sd+7,1.7),0,1)); C=mix(C,(.62,.50,.35),np.clip(nz(P/m,sd+8,2.6)-.25,0,1)*.7); C=mix(C,(.40,.36,.32),np.clip(-N[:,2]-.1,0,1)*.5); C=mix(C,(.20,.18,.17),(np.clip(nz(P/m,sd+9,9.)-.55,0,1)*2.2*np.clip(nz(P/m,sd+10,1.5)+.1,0,1)).clip(0,.8)); C=mix(C,(.60,.48,.35),np.clip(1-P[:,2]/(.22*H),0,1)*.6); o=Dish(); o.put('rock',P,F,N,C); return o
def skeleton(P,R,sd=0):
    """a dead cholla's wooden skeleton: a silver tube of net, holes in slanting rows"""
    P=res(P,90); k=len(P); T=nrm(np.gradient(P,axis=0)); N=np.zeros_like(P); n0=np.cross(T[0],[0,1.,0]); N[0]=nrm(n0)
    for i in range(1,k): v=N[i-1]-T[i]*(N[i-1]@T[i]); N[i]=nrm(v)
    B=np.cross(T,N); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; o=Dish(); r=rnd(sd); m=7; pit=1.15*R*2
    for g in(-1,1):
        for j in range(m):
            z=np.linspace(0,1,k); a=g*L/pit*2.0+j*TAU/m+.12*np.sin(L*3+j); rr=R*(1-.35*z)*(1+.05*np.sin(L*2.2+j)); q=P+N*(np.cos(a)*rr)[:,None]+B*(np.sin(a)*rr)[:,None]; s=tube(q,(.15+.03*np.sin(L*7+j*2))*R*(1-.2*z),6); o.put('bark',s.V,s.F,None,mix((.56,.50,.43),(.80,.75,.67),np.clip(.5+.7*nz(s.V,sd+j,2.),0,1)))
    return o
def fence(x0,x1,step,H,sd=0):
    """rusty T-posts and three slack strands of barbed wire, as along his road"""
    o=Dish(); r=rnd(sd); X=np.arange(x0,x1+.1,step); post=[]
    for i,x in enumerate(X):
        l=U(r,-.04,.04); M=rot_y(l); post.append((x,l)); q=[box(.34,.05,H/2,.03),box(.05,.26,H/2,.03).xf(t=(0,.26,0))]
        for p in q: P=(p.V+[0,0,H/2-.5])@M.T+[x,0,0]; o.put('rust',P,p.F,None,mix((.24,.13,.09),(.44,.24,.14),np.clip(.5+.7*nz(P,sd+i,.9),0,1)))
        for z in np.arange(1.5,H-.7,.72): b=box(.09,.07,.11,.02); o.put('rust',(b.V+[0,-.09,z])@M.T+[x,0,0],b.F,None,(.30,.17,.12))
    for hk in(.93,.62,.30):
        for (a,la),(b,lb) in zip(post[:-1],post[1:]):
            z=H*hk-.5; sg=U(r,.5,1.5); t=np.linspace(0,1,26); xa,xb=a+z*la,b+z*lb; P=np.stack([xa+(xb-xa)*t,np.full(26,-.14),z-sg*4*t*(1-t)],1); L=xb-xa
            for g in(0,math.pi): w=np.linspace(0,L*1.5,80)+g; Q=res(P,80); s=tube(Q+np.stack([0*w,np.cos(w)*.035,np.sin(w)*.035],1),.030,3,caps=False); o.put('rust',s.V,s.F,None,(.30,.22,.18))
            for q in res(P,int(L/1.7)+2)[1:-1]:
                D=nrm(np.stack([r.normal(0,.35,4),np.array([1,-1,.2,-.2]),np.array([.3,-.2,1,-1])],1)); V,F,N,C=spikes(np.repeat(q[None],4,0),D,.30,.030,(.34,.25,.20),(.55,.46,.40),4); o.put('rust',V,F,N,C); s=tube([q-[.10,0,0],q+[.10,0,0]],.070,6); o.put('rust',s.V,s.F,None,(.34,.25,.20))
    return o
