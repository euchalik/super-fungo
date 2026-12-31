"""The Thanksgiving table, remade (v1272, Eric: "All the food sucks"). Local tiles, each dish round its own middle, u = 0 the table, d away. Matte, chunky, handmade. python3.13"""
import sys; sys.path.insert(0,'.'); from meshlib import *; from meshlib import densify; from sdf import *; import oldglb; from fine import curve,bend,spl
LOD=1.      # the far side of the table is made lighter
_solid,_box,_tube,_revolve=solid,box,tube,revolve
def solid(f,lo,hi,st,tris): return _solid(f,lo,hi,st if LOD==1 else st*1.12,tris if LOD==1 else max(90,int(tris*.32)))
def box(a,b,c,bv=0.): return _box(a,b,c,bv if LOD==1 or a>.5 else 0.)
def tube(P,r,n=8,section=None,caps=True):
    if LOD<1:
        P=np.asarray(P,float); k=len(P); r=np.broadcast_to(np.asarray(r,float),(k,)); n=max(5,int(n*.8))
        if k>16: i=np.unique(np.r_[np.arange(0,k,2),k-1]); P,r=P[i],r[i]
    return _tube(P,r,n,section,caps)
MD='/home/claude/super-fungo/models/'
def U(r,a,b): return float(r.uniform(a,b))
class Dish(dict):
    def put(s,m,P,F,N=None,C=(1,1,1)):
        P=np.asarray(P,float); n=len(P); s.setdefault(m,[]).append(dict(P=P,F=np.asarray(F,np.int64),N=smooth_normals(P,F) if N is None else N,C=np.broadcast_to(np.asarray(C,float),(n,3)).copy()))
    def part(s,m,p,c=(1,1,1)): s.put(m,p.V,p.F,None,c)
    def add(s,o,M=np.eye(3),t=(0,0,0),k=1.):
        for m,l in o.items():
            for q in l: s.setdefault(m,[]).append(dict(P=(q['P']*k)@np.asarray(M).T+np.array(t,float),F=q['F'],N=q['N']@np.asarray(M).T,C=q['C']))
        return s
    def join(s):
        o={}
        for m,l in s.items():
            b=0; X=[[],[],[],[]]
            for q in l: X[0].append(q['P']);X[1].append(q['N']);X[2].append(q['C']);X[3].append(q['F']+b); b+=len(q['P'])
            o[m]=tuple(np.vstack(x) for x in X)
        return o
rv=lambda pr,n=48,st=.25,rad=None:_revolve(densify(pr,st) if st>1.5 else curve(pr,st if LOD==1 else st*2.4,mn=3 if LOD==1 else 2),n if LOD==1 else max(10,int(n*.62)),rad); mix=lerp
def nz(P,sd,f): return smooth_noise(P,sd,f)
def rnd(s): return rng(s)
def leaf(L,w,bend=.3,fold=.25,n=9,wav=0.,lobes=0):
    n=n if LOD==1 else max(2,n//2); m=7 if LOD==1 else 3
    def f(u,v): x=(v-.5)*2; ww=w*np.sin(np.pi*np.clip(u*.94+.05,0,1))**.7*(1-.35*u)*(1+(.35*np.sin(u*np.pi*2*lobes) if lobes else 0)); return np.stack([u*L,x*ww,bend*L*u*(1-u)*1.6+fold*np.abs(x)*ww+wav*np.sin(u*14+x*3)*np.abs(x)],-1)
    return sheet(f,n*2+1,m,double=True)
def plate(R,rimc=None,h=.42,n=72,body=(.93,.91,.86)):
    """stoneware: a foot, a soft well, a rolled lip; its glaze breaks brown at the edge"""
    d=Dish(); p=rv([(0,.10),(R*.50,.10),(R*.52,0),(R*.58,0),(R*.62,.10),(R*.90,h*.80),(R*.985,h),(R*1.0,h*1.08),(R*.985,h*1.16),(R*.93,h*1.05),(R*.70,.34),(R*.60,.24),(0,.22)],n,R*.03); r=np.hypot(p.V[:,0],p.V[:,1])/R; p.V[:,2]+=.012*np.sin(np.arctan2(p.V[:,1],p.V[:,0])*3); C=np.ones((len(p.V),3))*body
    if rimc is not None: C=mix(C,rimc,sstep(.945,.975,r)); C=mix(C,rimc,.75*np.exp(-((r-.80)/.012)**2))
    d.put('china',p.V,p.F,None,C*(1+.03*nz(p.V,3,2.))[:,None]); return d
# -------- bread
def rollshape(r,R=1.5,sd=0):
    ph=r.uniform(0,6.28,3)
    def f(p): q=p.copy(); a=np.arctan2(q[...,1],q[...,0]); q[...,0]=q[...,0]/(1+.04*np.sin(3*a+ph[0])); s=ell(q,(0,0,.15),(R,R*.97,R*.80)); return smax(s,-(q[...,2]+R*.50),.30)+.02*np.sin(q[...,0]*3+ph[1])*np.sin(q[...,1]*3+ph[2])
    return f
def crust(P,N,top=(.70,.38,.14),side=(.94,.80,.55),sd=0,lo=0.,hi=1.):
    k=np.clip((N[:,2]+.10+.22*nz(P,sd,1.6))/.85,0,1); c=mix(side,top,k**1.2); c=mix(c,np.array(top)*.66,np.clip(nz(P,sd+4,1.1)-.15,0,1)*k*.9); return c*(1+.05*nz(P,sd+9,9.))[:,None]
def rolls():
    d=Dish(); r=rnd(4); o=Dish(); L=[((0,0,3.95),1.52)]+[((2.55*math.cos(a),1.62*math.sin(a),2.72+.10*math.sin(a*3)),1.45) for a in np.arange(6)*math.pi/3+.12]
    for i,(c,R) in enumerate(L):
        M=euler(U(r,0,6),U(r,-.16,.16),U(r,-.12,.12)); P,N,F=solid(rollshape(r,R),(-R*1.1,)*2+(-R*.7,),(R*1.1,)*2+(R*1.05,),.085,3400); C=crust(P,N,sd=i)
        if i in (0,2,4):   # scored crosses, opened in the oven
            g=np.minimum(np.abs(P[:,0]+.04*np.sin(P[:,1]*4)),np.abs(P[:,1]+.04*np.sin(P[:,0]*5))); w=np.exp(-(g/.10)**2)*sstep(R*.95,R*.55,np.hypot(P[:,0],P[:,1]))*(N[:,2]>.1); P=P-N*(w*.09)[:,None]; C=mix(C,(.97,.86,.63),w*.85); N=smooth_normals(P,F)
        C=mix(C,(.97,.94,.86),np.clip(nz(P,20+i,2.6)-.45,0,1)*(N[:,2]>.35)*.8); o.put('roll',P,F,N,C); d.add(o,M,c); o=Dish()
    for x,y,R,k in ((-6.95,-.10,1.15,31),(6.75,.05,1.10,32)):   # the ones that rolled out: a step up to the basket's rim, each side
        P,N,F=solid(rollshape(r,R),(-R*1.1,)*2+(-R*.7,),(R*1.1,)*2+(R*1.05,),.085,3000); d.put('roll',P+[x,y,R*.50],F,N,crust(P,N,sd=k))
    top=lambda x,y:3.95+.15*1.52+1.52*.80*np.sqrt(np.clip(1-(x*x+y*y)/1.52**2,0,1))+.012
    pat(d,(.10,-.12,top(.1,-.12)+.10),(.50,.42,.17),euler(.45,.05,-.10)); melt(d,top,(.10,-.12),.98,3)
    # the basket: seven rounds of willow woven over and under stout stakes, a plaited rim
    ns=30; a=np.linspace(0,2*np.pi,ns*6+1); rx=lambda z:4.25+.42*z-.05*z*z; ry=lambda z:2.65+.36*z-.05*z*z
    for k in range(6):
        z=.24+k*.36; s=.17*np.sin(a*ns/2+k*np.pi); q=np.c_[(rx(z)+s)*np.cos(a),(ry(z)+s)*np.sin(a),z+.02*np.sin(a*7+k)]; t=tube(q,.205,7,caps=False); d.part('wicker',t,np.array((.66,.43,.21))*(1+.16*nz(t.V,k,1.7))[:,None])
    for i in range(ns): t0=(i+.5)/ns*2*np.pi; z=np.linspace(0,2.35,7); t=tube(np.c_[rx(z)*math.cos(t0),ry(z)*math.sin(t0),z],.12,6); d.part('wicker',t,(.50,.31,.14))
    for sg in (0,np.pi): z=2.36; t=tube(np.c_[(rx(z)+.13*np.cos(a*15+sg))*np.cos(a),(ry(z)+.13*np.cos(a*15+sg))*np.sin(a),z+.13*np.sin(a*15+sg)],.20,7,caps=False); d.part('wicker',t,np.array((.62,.40,.19))*(1+.12*nz(t.V,8,2.))[:,None])
    b=rv([(0,.06),(4.2,.06)],40,.6).xf(s=(1,.63,1)); d.part('wicker',b,(.40,.25,.12))
    # the cloth: laid in, over the rim, hanging in soft folds, two red bands near its hem
    ph=r.uniform(0,6.28,4)
    def cl(u,v):
        t=u*2*np.pi; hang=.95+.45*np.sin(2*t+ph[0])+.28*np.sin(3*t+ph[1]); s=v*3.2; fo=(.13*np.sin(11*t+ph[2])+.08*np.sin(17*t+ph[3]))*sstep(1.4,3.2,s); inn=np.clip(s/1.25,0,1); ov=np.clip((s-1.25)/.5,0,1); dn=np.clip((s-1.75)/1.45,0,1); off=-.62*(1-inn)-.20+ov*.62+.07*dn+fo; z=1.75+.95*np.sin(inn*np.pi/2)+.06*np.sin(ov*np.pi)-dn*hang+.03*np.sin(5*t)
        return np.stack([(rx(2.3)+off)*np.cos(t),(ry(2.3)+off)*np.sin(t),z],-1)
    p=sheet(cl,181,26,double=True); v=p.v; band=np.exp(-((v-.93)/.012)**2)+np.exp(-((v-.88)/.020)**2); d.put('linen',p.V,p.F,None,mix(np.ones((len(v),3))*[.93,.90,.83],(.70,.13,.10),np.clip(band,0,1))); return d
def pat(d,c,h,M):
    """a pat of butter, its edges gone soft"""
    P,N,F=solid(lambda p:rbox(p,h,min(h)*.75)+.02*np.sin(p[...,0]*7)*np.sin(p[...,1]*8),tuple(-q*1.25 for q in h),tuple(q*1.25 for q in h),min(h)*.28,1500); d.put('butter',P@np.asarray(M).T+np.array(c),F,N@np.asarray(M).T,mix((.99,.88,.50),(.97,.80,.36),np.clip(.4-.5*N[:,2],0,1)))
def melt(d,top,c,R,sd):
    """what has melted: a thin pool that follows what it lies on, runs further downhill, thick at its edge"""
    ph=rnd(sd).uniform(0,6.28,4)
    def f(u,v): t=v*2*np.pi; r=R*u*(1+.22*np.sin(2*t+ph[0])+.16*np.sin(3*t+ph[1])+.10*np.sin(5*t+ph[2])); x,y=c[0]+r*np.cos(t),c[1]+r*np.sin(t); return np.stack([x,y,top(x,y)+.055*np.sin(np.pi*np.clip(u,0,1)**2.2)**.6+.012-.05*sstep(.96,1.,u)],-1)
    p=sheet(f,22,73); n=np.cross(p.V[p.F[300,1]]-p.V[p.F[300,0]],p.V[p.F[300,2]]-p.V[p.F[300,0]]); p.F=p.F if n[2]>0 else p.F[:,::-1]; d.put('melt',p.V,p.F,None,(.98,.80,.34))
# -------- cranberry
def berry(d,c,R,sd,sug=.0,m='berry'):
    r=rnd(sd); s=rv([(0,-1),(.5,-.88),(.86,-.5),(1,0),(.86,.52),(.5,.88),(.16,.97),(0,.90)],16 if LOD==1 else 10,3.); P=s.V*R; N=smooth_normals(P,s.F); C=np.array((.52,.03,.06))*(1+.25*U(r,-1,1)); C=mix(np.tile(C,(len(P),1)),(.90,.74,.78),np.clip(sug*(.92+.25*nz(P/R,sd,3.)),0,.85)*(.55+.45*np.clip(N[:,2]+.4,0,1))); d.put(m,P@euler(U(r,0,6),U(r,-1,1),U(r,-1,1)).T+np.array(c),s.F,None,C)
def blob(P,sd):      # whole berries hanging in it, just under the surface
    r=rnd(sd); c=P[r.integers(0,len(P),150)]; g=np.min(np.stack([np.linalg.norm(P-q,axis=1) for q in c]),0); return mix(np.ones((len(P),3))*[.70,.05,.09],(.56,.03,.06),np.exp(-(g/.22)**4))
def cran():
    d=Dish(); d.add(plate(6.75,(.36,.44,.52),.62),t=(-1.2,0,0)); r=rnd(7); fl=lambda a:1+.045*np.abs(np.cos(a*8))**.6
    def ring(p):
        x,y,z=p[...,0]-1.0+1.35,p[...,1],p[...,2]-.30; x=x-.0; a=np.arctan2(y,x); rr=np.hypot(x,y); b=1+.05*np.cos(16*a)*sstep(1.2,3.8,rr); q=np.hypot((rr/b-2.35)/1.95,np.maximum(z-1.35,0)/2.62); s=(q-1)*1.95; s=smax(s,(rr/b-(4.28-.10*z)),.25); s=smax(s,-(rr-(.62+.10*z)),.22); s=smax(s,-z,.18); cut=smax(-(x*math.cos(.0)*-1-.0),np.abs(y)-1.5,.1); return s
    P,N,F=solid(ring,(-5,-4.8,.2),(4.4,4.8,4.6),.085,30000); C=blob(P,5); d.put('jelly',P,F,N,C)
    # the slice, laid back against it
    M=rot_y(-.55); c0=np.array([-6.75,0,1.72])
    def sl(p): q=inv(p,c0,M); x,y,z=q[...,0],q[...,1],q[...,2]; w=2.35+.10*np.cos(y*0+x*5.5); s=smax(np.abs(z)-.50,np.abs(x)-2.75,.22); return smax(smax(s,np.abs(y)-w*np.sqrt(np.clip(1-((x-2.0)/6.2)**2,0,1)),.25),-(p[...,2]-.34),.12)
    P,N,F=solid(sl,(-9.9,-2.8,.2),(-3.8,2.8,3.8),.085,5200); d.put('jelly',P,F,N,blob(P,6))
    for i in range(15): a=i*2.4; q=.62*math.sqrt(i/15); berry(d,(-.35+q*math.cos(a),q*math.sin(a),1.75+.5*(i/15)+.2),.30,i,.75 if i%3 else .15)
    for i,(x,y) in enumerate(((4.6,1.6),(5.0,.9),(4.3,2.5),(-4.2,3.9),(-3.4,4.5),(-4.9,3.2),(3.2,-3.6),(3.9,-3.0),(-8.0,3.0),(4.75,-1.7))): berry(d,(x-.2,y,.70),.33,30+i,.8 if i%2 else .1)
    for i in range(9): sp=rosemary(40+i,1.7); d.add(sp,rot_z(U(r,0,6))@rot_x(U(r,-.2,.2)),((4.4,3.3,.62),(-4.0,4.3,.62),(3.0,-3.9,.62))[i%3])
    for i in range(16): a=r.uniform(0,6.28); t=np.linspace(0,U(r,2.5,5),14); R0=U(r,.14,.26); c=(-.35+2.25*math.cos(a),2.25*math.sin(a)); q=tube(np.c_[c[0]+R0*np.cos(t)+t*.05,c[1]+R0*np.sin(t),0*t],.06,7); q.V[:,2]+=.03; zz=np.linspace(4.7,3.4,60); G_=np.stack([np.repeat(q.V[:,0:1],60,1),np.repeat(q.V[:,1:2],60,1),np.repeat(zz[None],len(q.V),0)],-1); q.V[:,2]+=zz[(ring(G_)<0).argmax(1)]; d.part('zest',q,(.95,.50,.08))
    return d
def rosemary(sd,L=2.):
    d=Dish(); r=rnd(sd); t=np.linspace(0,1,8); B=np.c_[t*L,.12*L*np.sin(t*2+sd),.10*L*t*(1-t)]; s=tube(B,np.linspace(.055,.03,8),6); d.part('stem',s,(.33,.24,.13))
    for i in range(22 if LOD==1 else 12):
        k=i/(22 if LOD==1 else 12); b=np.array([np.interp(k,t,B[:,j]) for j in range(3)]); l=(.42-.18*k)*L*.55; f=leaf(l,.05*L*.5,.15,.2,3); d.put('herb',f.V@(rot_z(U(r,-.2,.2)+(.75 if i%2 else -.75))@rot_y(-U(r,.0,.7))).T+b,f.F,None,mix((.20,.32,.16),(.42,.52,.30),r.uniform()))
    return d
def sage(sd,L=1.6):
    d=Dish(); r=rnd(sd); f=leaf(L,L*.21,.16,.10,8,.02); d.put('herb',f.V,f.F,None,mix((.36,.46,.28),(.56,.62,.44),r.uniform())); return d
# -------- mash
DOL=[(-1.5,-1.3,1.7,.55,1.),(1.6,-1.2,1.6,.50,-1.),(.2,.9,1.9,.45,1.),(-2.6,.8,1.4,.42,-1.),(2.7,.9,1.4,.42,1.),(.1,-2.9,1.5,.45,-1.),(-2.6,-2.6,1.2,.40,1.),(2.5,-2.7,1.2,.40,-1.),(0,3.1,1.4,.4,1.)]
def mashh(x,y):
    """spooned in, each spoonful turned: ridges that curl round and break off in soft peaks"""
    r2=x*x+y*y; h=5.12-.02*r2-.0050*r2*r2; b=np.zeros_like(h)
    for cx,cy,R,A,s in DOL:
        dx,dy=x-cx,y-cy; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); f=np.clip(1-(r/R)**2,0,1); w=1-np.abs(np.sin(a*s*1.+r*3.3/R+cx)); b=np.maximum(b,A*f**.7*(.45+.75*w**1.6)+.30*A*np.exp(-(((dx-.18)**2+(dy+.1)**2)/(.10*R*R))))
    h=h+b+.035*np.sin(x*5+y*3)*np.sin(y*6-x*2); return h-.30*np.exp(-((x+.25)**2+(y+.7)**2)/.6)
def mash():
    d=Dish(); R=4.45
    def f(u,v): r=R*u**.8; a=v*2*np.pi; x,y=r*np.cos(a),r*np.sin(a); return np.stack([x,y,np.maximum(mashh(x,y),2.7)],-1)
    p=sheet(f,84,170); k=nz(p.V,3,7.); C=np.ones((len(p.V),3))*[.96,.90,.72]; C=C*(1+.035*nz(p.V,4,2.))[:,None]; C=mix(C,(.70,.47,.26),np.clip(k-1.05,0,1)*2.2); C=mix(C,(.99,.86,.42),.62*np.exp(-((p.V[:,0]+.25)**2+(p.V[:,1]+.7)**2)/1.5)); d.put('mash',p.V,p.F[:,::-1] if np.cross(p.V[p.F[900,1]]-p.V[p.F[900,0]],p.V[p.F[900,2]]-p.V[p.F[900,0]])[2]<0 else p.F,None,C)
    b=rv([(0,0),(2.2,0),(2.35,.10),(2.45,.35),(3.4,1.0),(4.25,2.0),(4.62,2.86),(4.66,2.98),(4.60,3.08),(4.46,3.02),(4.1,2.1),(3.2,1.2),(0,.6)],84,.16); z=b.V[:,2]; C=mix((.80,.76,.68),(.36,.47,.55),sstep(1.70,1.85,z+.07*np.sin(np.arctan2(b.V[:,1],b.V[:,0])*5)+.03*np.sin(np.arctan2(b.V[:,1],b.V[:,0])*13))); C=mix(C,(.42,.27,.16),sstep(2.93,3.05,z)); C=mix(C,(.40,.30,.22),np.clip(nz(b.V,8,6.)-1.05,0,1)*2); d.put('stone',b.V,b.F,None,C)
    mt=lambda x,y:mashh(x,y); pat(d,(-.25,-.70,float(mashh(-.25,-.70))+.16),(.60,.50,.20),euler(.5,.10,-.08)); melt(d,mt,(-.22,-.75),1.15,5); r=rnd(9)
    for i in range(70):
        a=r.uniform(0,6.28); q=3.9*math.sqrt(r.uniform()); x,y=q*math.cos(a),q*math.sin(a); z=mashh(x,y); t=tube([[0,0,-.05],[0,0,.05]],.085,8,caps=False); t2=rv([(.045,-.05),(.085,-.05),(.085,.05),(.045,.05)],9,1.); d.put('herb',t2.V@euler(U(r,0,6),U(r,-1.2,1.2),U(r,-1.2,1.2)).T+[x,y,z+.04],t2.F,None,mix((.20,.42,.12),(.42,.60,.22),r.uniform()))
    for i in range(120): a=r.uniform(0,6.28); q=4.0*math.sqrt(r.uniform()); x,y=q*math.cos(a),q*math.sin(a); s=_revolve([(0,-.018),(.022,0),(0,.02)],5); d.put('herb',(s.V*[1,U(r,.5,1.),1]*U(r,.45,1.05))@euler(U(r,0,6),U(r,-1,1),0).T+[x,y,mashh(x,y)+.006],s.F,None,mix((.10,.07,.05),(.30,.22,.15),r.uniform()))
    return d
# -------- gravy in a glass boat: you see him swimming because it is glass
BK=.54
def gravy():
    d=Dish(); P,N,F=solid(rollshape(rnd(8),1.18),(-1.3,-1.3,-.83),(1.3,1.3,1.24),.085,3000); d.put('roll',P+[7.75,-.05,.60],F,N,crust(P,N,sd=41)); FZ,A=1.65,5.6;   # a roll by the boat: the way back up
    prof=lambda v:.34+.64*np.sin(np.clip(v,0,1)*np.pi*.62)**.62/np.sin(np.pi*.5)**.62*(1-.06*np.clip(v-.8,0,1)/.2)+.04*np.clip((v-.86)/.14,0,1)**2
    def wall(o,top=1.):
        def f(u,v): t=u*2*np.pi; v=v*top; c,s=np.cos(t),np.sin(t); w=np.where(c<0,A,A+2.6*v**3.2*np.clip(c,0,1)**1.5)*prof(v)-o; e=np.clip(c,0,1)**2; return np.stack([w*c,(3.55*prof(v)-o)*s*(1-.45*np.clip(c,0,1)**2*v**2),FZ+o*.6*(1-v)+(7.6-FZ+1.35*e*v**2)*v],-1)*BK
        return f
    a=sheet(wall(0),121,40); b=sheet(wall(.34),121,40); b.F=b.F[:,::-1]; d.part('glass',a,(.90,.95,.92)); d.part('glass',b,(.90,.95,.92)); t=np.linspace(0,1,98)[:,None]; w0=wall(0)(t[:,0],np.ones(98)); w1=wall(.34)(t[:,0],np.ones(98)); d.part('glass',tube((w0+w1)/2,.12,8,caps=False),(.95,.98,.96)); d.part('glass',rv([(0,.02),(2.6*BK*1.9,.02),(2.75*BK*1.9,.12),(2.3*BK*1.7,.24),(1.2*BK,.55),(1.6*BK,FZ*BK),(0,FZ*BK)],56,.2).xf(s=(1,.7,1)),(.92,.96,.94))
    h=np.array([[-4.9,0,7.3],[-6.6,0,8.4],[-8.6,0,7.9],[-9.0,0,6.0],[-8.0,0,4.2],[-6.2,0,3.4],[-4.6,0,3.6]])*BK; from scipy.interpolate import CubicSpline as CS; q=CS(np.linspace(0,1,7),h)(np.linspace(0,1,34)); d.part('glass',tube(q,.23+.05*np.cos(np.linspace(0,2*np.pi,34)),12),(.92,.96,.94)); s=wall(.40,.94)
    def lev(o,z1):       # the gravy itself, up to its level: only its far half, he swims in the near one
        def f(u,v): t=u*np.pi; zt=(z1/BK-FZ)/(7.6-FZ); q=s(t/(2*np.pi),np.clip(v*zt,0,1)/.94); return q
        return f
    zt=(112-108.058); p=sheet(lev(0,zt),49,18); p.V[:,2]=np.minimum(p.V[:,2],zt); C=mix((.20,.085,.03),(.46,.25,.09),np.clip(p.V[:,2]/zt,0,1)**1.5); d.put('gravy',p.V,p.F,None,C); e=p.V.reshape(49,18,3)[:,-1]; V=np.vstack([e,e*[1,0,1]]); F=[]; n=49
    for i in range(n-1): F+=[[i,i+1,n+i+1],[i,n+i+1,n+i]]
    V[:,2]=zt; d.put('gravy',V,F,np.tile([0,0,1.],(len(V),1)),(.52,.29,.11)); d.add(plate(6.7*.98,(.36,.44,.52),.55).copy() if 0 else plate(6.55,(.36,.44,.52),.55)); return d
def old(name,sc,maps,fx=1):
    d=Dish()
    for q in oldglb.load(MD+name+'.json'):
        m=maps.get(q['mat']); 
        if not m: continue
        P=q['P'][:,[0,2,1]]*[sc*fx,-sc,sc]; N=q['N'][:,[0,2,1]]*[fx,-1,1]; F=q['F'] if fx>0 else q['F'][:,::-1]; C=m[1] if len(m)>1 else q['C'][:,:3]; d.put(m[0],P,F,N,C)
    return d
def ladle(): return old('tg_ladle',.54,dict(silver=('silver',(.93,.92,.89))))
def candle():
    """polished brass, turned and scrolled: a stepped foot, a stem of knops, a flat bar he walks along, five cups, five tapers that have been burning a while"""
    d=Dish(); BR=(.95,.74,.36); r=rnd(6); FL=((152.544,104.8),(154.236,104.224),(156.,103.288),(157.764,104.44),(159.456,104.944))
    d.part('brass',rv([(0,.02),(2.05,0),(2.15,.06),(2.16,.16),(2.02,.24),(1.9,.27),(1.86,.36),(1.55,.44),(1.0,.62),(.62,.92),(.44,1.25),(.40,1.4),(.60,1.5),(.62,1.62),(.42,1.74),(.30,1.95),(.36,2.4),(.60,2.9),(.66,3.15),(.52,3.45),(.32,3.62),(.30,3.72),(.52,3.80),(.53,3.92),(.30,4.02),(.24,4.35),(.30,4.75),(.46,5.0),(.47,5.12),(.30,5.2),(0,5.2)],72,.07),BR)
    for a in range(16): t=a*math.pi/8; s=rv([(0,0),(.09,.03),(.12,.09),(.08,.15),(0,.17)],10,.05); d.part('brass',s.xf(t=(1.70*math.cos(t),1.70*math.sin(t),.36)),BR)
    P,N,F=solid(lambda p:smax(smax(np.hypot(np.maximum(np.abs(p[...,0])-3.95,0),p[...,1])-.52,np.abs(p[...,2]-5.36)-.13,.07),-99*np.ones(p.shape[:-1]),.01)+.03*np.exp(-((p[...,2]-5.36)/.035)**2),(-4.7,-.75,5.1),(4.7,.75,5.6),.06,5200); d.put('brass',P,F,N,BR)
    for i in range(41):
        for q in(-1,1): s=_revolve([(0,-.055),(.045,-.03),(.055,0),(.045,.03),(0,.055)],7); d.part('brass',s.xf(t=(-3.9+i*.195,q*.53,5.36)),BR)
    for q in(-1,1):
        for pts,w in (([[.28,0,3.86],[.9,0,3.35],[1.7,0,3.35],[2.5,0,4.0],[3.3,0,4.75],[3.75,0,5.22]],.17),([[.30,0,4.6],[.75,0,4.35],[1.25,0,4.55],[1.55,0,5.0],[1.78,0,5.22]],.13)): p=spl(np.array(pts)*[q,1,1],40); d.part('brass',tube(p,w*(1+.25*np.sin(np.linspace(0,np.pi,40))),14),BR)
        for cx,cz,R0,s0,m in ((1.35,3.95,.52,1,1),(2.85,3.72,.60,-1,1),(3.55,4.45,.36,1,-1)): t=np.linspace(0,4.3*np.pi,64); rr=R0*(1-t/t[-1]*.86); p=np.c_[q*(cx+rr*np.cos(t*s0+1.2*m)),0*t,cz+rr*np.sin(t*s0+1.2*m)]; d.part('brass',tube(p,np.linspace(.095,.055,64),10),BR); d.part('brass',rv([(0,-.11),(.08,-.08),(.11,0),(.08,.08),(0,.11)],12,.05).xf(t=p[-1]),BR)
    for i,(x,row) in enumerate(FL):
        x-=156; h=112-row; cup=rv([(0,5.46),(.20,5.46),(.17,5.60),(.24,5.68),(.62,5.80),(.70,5.90),(.68,5.94),(.44,5.90),(.30,5.94),(.33,6.08),(.36,6.30),(.40,6.36),(.38,6.40),(.29,6.38),(0,6.2)],44,.05,lambda th,t,R,z:1+.05*np.cos(th*8)*((z>5.74)&(z<5.96))); d.part('brass',cup.xf(t=(x,0,0)),BR); ph=r.uniform(0,6.28,6); H=h-6.2
        def wx(p):
            a=np.arctan2(p[...,1],p[...,0]); z=p[...,2]-6.2; rr=np.hypot(p[...,0],p[...,1]); w=.265-.03*z/H; k=np.zeros(rr.shape)
            for q in range(4): l=H*(.35+.6*((ph[q]*1.7)%1)); da=np.abs(np.angle(np.exp(1j*(a-ph[q]-.12*np.sin(z*3+q))))); e=np.exp(-(da/.30)**2); k=np.maximum(k,e*(.075*sstep(H-l-.10,H-l+.05,z)+.05*np.exp(-((z-(H-l))/.12)**2)))
            s=smax(rr-w-k,np.abs(z-H/2)-H/2,.07); return smax(s,-ell(p,(0,0,h+.02),(.17,.17,.12)),.05)
        P,N,F=solid(wx,(-.45,-.45,6.1),(.45,.45,h+.1),.045,2600); C=mix((.95,.90,.78),(1.,.90,.66),sstep(h-.9,h,P[:,2])); d.put('wax',P+[x,0,0],F,N,C); w=tube([[x,0,h-.12],[x+.01,0,h+.08],[x+.04,0,h+.17]],.026,6); d.put('dark',w.V,w.F,None,(.06,.04,.03)); s=rv([(0,h+.06),(.10,h+.16),(.155,h+.36),(.125,h+.62),(.055,h+.98),(0,h+1.22)],18,.06); d.put('flame',s.V+[x+.02,0,0],s.F,None,mix((1,.55,.12),(1,.95,.72),np.clip((s.V[:,2]-h-.12)/.5,0,1)))
    return d
# -------- the bird
TK=.432
def bird():
    d=Dish(); mir=lambda p:np.stack([p[...,0],np.abs(p[...,1]),p[...,2]],-1)
    def f(p):
        q=mir(p); s=ell(p,(-1.8,0,7.2),(11.0,7.2,6.2)); s=smin(s,ell(q,(-1.2,2.7,9.2),(8.6,4.3,5.05)),1.1); s=smax(s,-(smax(np.abs(p[...,1])-.05,-(p[...,2]-13.6),.4)),.7)
        s=smin(s,ell(q,(-10.2,0,7.6),(3.4,4.0,3.4)),1.6)                                                        # the neck end, skin tucked under
        th=smin(ell(inv(q,(6.3,5.6,6.6),rot_y(.25)),(0,0,0),(5.2,3.5,4.3)),cone(q,(8.2,5.2,7.2),(14.0,2.0,11.3),2.85,1.25),1.0); s=smin(s,th,.45)      # thigh and drumstick, a crease where they meet the breast
        w=smin(cone(q,(-6.6,6.6,8.6),(-.6,8.7,5.4),1.75,1.25),cone(q,(-.6,8.7,5.4),(-7.4,8.6,3.6),1.25,.85),.6); w=smin(w,cone(q,(-7.4,8.6,3.6),(-9.4,7.4,3.8),.85,.45),.5); s=smin(s,w,.35)
        s=smax(s,-(ell(p,(12.6,0,6.6),(3.6,2.1,2.4))),.6); s=smax(s,-(p[...,2]-1.7),.5)
        x,y,z=p[...,0],p[...,1],p[...,2]; s=s+.045*np.sin(x*2.1+np.sin(z*1.7))*np.sin(z*2.3+y)+.035*np.sin(x*4.3+z*2.9)*np.sin(y*3.7-z*1.3)*(1+np.sin(x*.7+y*.5)); return s+.09*np.maximum(0,np.sin(x*1.3+y*2.2*np.sign(y)+z*.4))**6*np.exp(-((q[...,1]-6)/2.2)**2)
    P,N,F=solid(f,(-14.5,-11,1.2),(17,11,15),.20,30000); h=.9; oc=np.clip(f(P+N*h)/h,0,1); up=np.clip(N[:,2],0,1); k=np.clip(.30+.62*up+.30*nz(P,2,.35)+.18*nz(P,6,1.3)-.7*(1-oc),0,1); C=mix((.88,.62,.30),(.68,.36,.115),sstep(.12,.55,k)); C=mix(C,(.40,.155,.045),sstep(.62,1.05,k)); C=mix(C,(.93,.74,.46),(1-oc)*.55); C=mix(C,(.24,.09,.03),np.clip(nz(P,11,2.4)-.85,0,1)*1.6*up)
    d.put('skin',P*TK,F,N,C)
    # what it is stuffed with, spilling a little; bone ends, twine round the ankles; herbs on the breast
    r=rnd(12)
    def bn(p): q=mir(p); s=cone(q,(13.8,2.1,11.2),(16.2,1.15,12.7),.78,.62); s=smin(s,smin(ell(q,(16.6,.62,13.15),(.95,.72,.95)),ell(q,(16.5,1.75,12.75),(.95,.72,.90)),.25),.4); return s
    P,N,F=solid(bn,(12.8,-3,9.6),(18,3,14.8),.10,3000); d.put('bone',P*TK,F,N,mix((.93,.87,.74),(.70,.48,.27),sstep(15.2,13.9,P[:,0])))
    for i in range(46): c=(12.0+U(r,-1.6,2.6),U(r,-1.7,1.7),6.6+U(r,-1.8,1.6)); s=box(.55,.55,.5,.16); d.put('crumb',(s.V*U(r,.7,1.3)@euler(U(r,0,6),U(r,-1,1),U(r,-1,1)).T+c)*TK,s.F,None,mix((.80,.55,.28),(.52,.31,.14),r.uniform())); 
    for k in range(3): a=np.linspace(0,2*np.pi,40); q=np.c_[14.35+.28*k+.12*np.sin(a*2),2.65*np.cos(a)*(1-.12*np.abs(np.sin(a))),11.45+.20*k+1.45*np.sin(a)]; d.part('twine',tube(q*TK,.10,7,caps=False),(.90,.82,.64))
    for i in range(5): d.add(sage(i,1.25),rot_z(U(r,-.5,.5)+i*1.2)@rot_y(.05),((-3.0+i*.55)*.6-1.0,-.9+.35*(i%3),5.93-.10*abs(i-2)))
    d.add(rosemary(3,2.6),rot_z(2.9),(1.4,.55,6.0)); 
    # the platter and what is roasted round it
    pl=plate(21,(.36,.44,.52),1.5,96); [q.update(P=q['P']*[1,.62,1]*TK) for q in pl['china']]; d.add(pl)
    def pot(R,sd): rr=rnd(sd); ph=rr.uniform(0,6,3); P,N,F=solid(lambda p:smax(smax(ell(p,(0,0,0),(R*1.3,R*1.05,R*.95))+.03*np.sin(p[...,0]*4+ph[0])*np.sin(p[...,1]*4+ph[1]),p@np.array([.25,.35,.9])-R*.42,.07),p@np.array([-.2,-.93,.3])-R*.55,.07),(-R*1.4,)*3,(R*1.4,)*3,R*.075,2600); o=Dish(); o.put('spud',P,F,N,mix(mix((.93,.76,.40),(.80,.52,.18),np.clip(.5+.8*nz(P,sd,2.),0,1)),(.46,.24,.09),np.clip(sstep(.80,.55,np.max(np.stack([N@np.array([.25,.35,.9]),N@np.array([-.2,-.93,.3])]),0))*1.0,0,1)*.8)); return o
    def slice_(R,c0,c1,c2):
        o=Dish(); p=rv([(0,-.10),(R*.97,-.10),(R,-.06),(R,.06),(R*.97,.10),(0,.10)],36,.12); rr=np.hypot(p.V[:,0],p.V[:,1])/R; a=np.arctan2(p.V[:,1],p.V[:,0]); C=mix((1,1,1),c1,sstep(.86,.80,rr)); C=np.where(rr[:,None]>.90,c0,C); sp=np.abs(np.sin(a*4.5)); C=mix(C,c2,(sp<.16)*(rr<.82)*(rr>.08)*.8); o.put('fruit',p.V,p.F,None,C); return o
    for i,(x,y,z,R) in enumerate(((-7.0,-.6,1.55,1.05),(-6.9,1.6,1.35,.85),(-6.2,-2.6,1.25,.80),(7.2,2.7,1.3,.82),(5.9,-3.5,1.2,.78),(3.7,-4.2,1.15,.72),(-4.6,-3.8,1.15,.74),(-5.4,3.4,1.2,.8),(4.6,3.9,1.2,.78),(7.75,-1.5,1.3,.74))): d.add(pot(R,i),euler(i*1.3,.2,.3),(x,y,z*.86+.30))
    for i,(x,y,k) in enumerate(((-2.6,-4.6,0),(-1.3,-4.75,0),(1.4,-4.7,1),(-7.7,-1.9,1),(6.9,-2.6,0),(7.9,1.0,1))): d.add(slice_(.86,(.93,.50,.09),(.98,.66,.20),(1,.90,.66)) if k==0 else slice_(.78,(.90,.72,.12),(.98,.88,.42),(1,.97,.80)),euler(i*1.1,-.75+.1*i,.2),(x,y,1.05))
    for i in range(26): a=r.uniform(0,6.28); berry(d,(7.6*math.cos(a)+U(r,-.4,.4),4.55*math.sin(a)+U(r,-.25,.25),.86),.24,60+i,.0)
    for i in range(12): a=i/12*6.28+U(r,-.2,.2); d.add(rosemary(20+i,2.2) if i%2 else sage(20+i,1.7),rot_z(a+U(r,.6,1.4)),(7.2*math.cos(a),4.4*math.sin(a),.82))
    return d
# -------- plates across the spill
def sliceturk(sd):
    r=rnd(sd); o=Dish(); ph=r.uniform(0,6,3); f=lambda p:smax(np.abs(p[...,2]-.05*np.sin(p[...,0]*3+ph[0])-.03*np.sin(p[...,1]*5))-.10,(np.hypot(p[...,0]/1.55,p[...,1]/.78)-1-.05*np.sin(np.arctan2(p[...,1],p[...,0])*3+ph[1]))*.8,.07); P,N,F=solid(f,(-1.8,-1,-.3),(1.8,1,.3),.055,1500); e=np.hypot(P[:,0]/1.55,P[:,1]/.78); C=mix((.95,.86,.72),(.87,.72,.55),np.clip(.5+.8*nz(P*[1,4,1],sd,1.7),0,1)); C=mix(C,(.62,.31,.10),sstep(.90,.97,e)*(P[:,1]>.1)); o.put('meat',P,F,N,C); return o
def beans(sd,n=14,L=1.5):
    n=n if LOD==1 else int(n*.7); r=rnd(sd); o=Dish()
    for i in range(n): b=U(r,-.2,.2); t=np.linspace(-1,1,9); q=np.c_[t*L*.5,b*(1-t*t)*L*.5,0*t]; s=tube(q,.085*np.sqrt(np.clip(1.05-t**8,0,1)),8); o.put('herb',s.V@(rot_z(U(r,-.45,.45))@rot_x(U(r,-.2,.2))).T+[U(r,-.35,.35),U(r,-.42,.42),.10+.09*(i%4)],s.F,None,mix((.24,.42,.12),(.38,.55,.18),r.uniform()))
    return o
def stuffing(sd,n=60,R=.9):
    n=n if LOD==1 else int(n*.6); r=rnd(sd); o=Dish()
    for i in range(n): a=i*2.4; q=R*math.sqrt(i/n); s=box(.17,.17,.15,.05); h=.55*(1-(q/R)**2); o.put('crumb',s.V*U(r,.7,1.35)@euler(U(r,0,6),U(r,-1,1),U(r,-1,1)).T+[q*math.cos(a),q*math.sin(a),.12+h*U(r,.4,1)],s.F,None,mix((.84,.60,.32),(.52,.31,.14),r.uniform()) if i%9 else (.30,.42,.18))
    return o
def dollop(sd,R=.8,g=True):
    o=Dish(); f=lambda u,v:np.stack([R*u*np.cos(v*6.2832)*(1+.06*np.sin(v*6.28*3)),R*u*np.sin(v*6.2832),.75*R*(1-u**2.4)*(1+.18*np.sin(v*6.28+u*7))-.30*R*np.exp(-(u/.3)**2)],-1); p=sheet(f,16 if LOD==1 else 8,36 if LOD==1 else 20); n=np.cross(p.V[p.F[60,1]]-p.V[p.F[60,0]],p.V[p.F[60,2]]-p.V[p.F[60,0]]); p.F=p.F if n[2]>0 else p.F[:,::-1]; o.put('mash2',p.V,p.F,None,(.96,.90,.72))
    if g: m=rv([(0,0),(R*.42,0),(R*.52,-.03)],24,.1,lambda th,t,r_,z:1+.25*np.sin(2*th)+.12*np.sin(5*th)); o.put('gravyt',m.V+[0,0,R*.50],m.F,None,(.36,.18,.06))
    return o
def helping(sd,R=2.0):
    o=Dish(); r=rnd(sd); k=R/2.
    for i in range(3): o.add(sliceturk(sd*3+i),rot_z(.25-.2*i)@rot_x(-.32),(-.55*k,-.62*k+i*.30,.42+.10*i),.62*k)
    o.add(beans(sd),rot_z(.9),(1.0*k,.10*k,.26),.72*k); o.add(stuffing(sd),t=(-.75*k,.85*k,.26),k=.72*k); o.add(dollop(sd),t=(.45*k,.95*k,.24),k=.85*k)
    for i in range(5): berry(o,(1.15*k+U(r,-.25,.25),-.75*k+U(r,-.25,.25),.36),.13*k,sd*9+i,0)
    return o
def fork(L=9.,tines=True):
    o=Dish()
    if tines:
        hd=lambda u,v:np.stack([u*L*.80,(v-.5)*2*(.10+.15*np.clip(1-u*1.0,0,1)**1.5+.06*np.exp(-((u-.05)/.08)**2)),.05*np.sin(u*3.1)],-1)
    f=lambda p:smin(smin(cone(p,(0,0,.1),(L*.70,0,.16),.22,.10),ell(p,(0,0,.10),(1.5,.30,.13)),.2),smax(smin(ell(p,(L*.80,0,.12),(1.05,.46,.12)),cone(p,(L*.66,0,.14),(L*.76,0,.12),.10,.14),.12),-99*np.ones(p.shape[:-1]),.01),.10)
    g=f
    if tines: g=lambda p:smin(smax(f(p),p[...,0]-L*.835,.05),np.minimum.reduce([cone(p,(L*.80,y,.12),(L*1.0,y*1.05,.20),.085,.05) for y in (-.33,-.11,.11,.33)]),.05)
    P,N,F=solid(g,(-1.7,-.7,-.2),(L*1.04,.7,.5),.05,2600); o.put('silver',P,F,N,(.93,.92,.90)); return o
def napkin(sd=0,w=5.2,h=2.0,c=(.62,.20,.14)):
    o=Dish()
    for k in range(3): f=lambda u,v:np.stack([(u-.5)*w,(v-.5)*(h-.12*k)+.05*np.sin(u*9+k),.10+.13*k+.05*np.sin(u*7+v*3+k)+.03*np.sin(v*11)],-1); p=sheet(f,30 if LOD==1 else 12,12 if LOD==1 else 8,double=True); st=np.exp(-((np.abs(p.v-.5)-.40)/.03)**2); o.put('linen',p.V,p.F,None,mix(np.ones((len(p.V),3))*c,(.94,.88,.76),st*.9))
    return o
def plates():
    d=Dish()
    for x in (-6.3,6.3): d.add(plate(4.75,(.36,.44,.52),.56),t=(x,0,0))
    d.add(napkin(1,5.0,1.9),rot_z(.04),(-7.0,-.05,.42)); d.add(fork(10.6),rot_z(-.03),(-3.6,-.15,.80)); g=rv([(0,.075),(2.0,.07),(2.55,.05),(2.75,.0)],70,.12,lambda th,t,R,z:1+.14*np.sin(3*th+.6)+.08*np.sin(5*th+2)+.05*np.sin(9*th)); d.put('gravyt',g.V*[1,.95,1]+[0,-.4,.01],g.F,None,mix((.40,.20,.07),(.30,.14,.045),np.clip(np.hypot(g.V[:,0],g.V[:,1])/2.6,0,1)))
    d.add(helping(5,2.3),t=(-6.4,2.3,.05)); d.add(helping(8,2.3),rot_z(.5),(6.5,2.2,.05)); r=rnd(3)
    for i in range(26): x=U(r,-10,10); s=box(.07,.07,.06,.02); d.put('crumb',s.V*U(r,.6,1.7)@euler(U(r,0,6),0,1).T+[x,U(r,-2.6,-.9),.42 if 2<abs(x)<10 else .08],s.F,None,(.76,.50,.24))
    return d
# -------- pumpkins, corn, gourds
def pumpkin(R,H,ribs=11,col=((.86,.38,.07),(.70,.24,.03)),sd=0,stem=1.5,warts=0,m='pumpkin'):
    d=Dish(); r=rnd(sd); ph=r.uniform(0,6.28,4)
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]-H*.5; a=np.arctan2(y,x)+.10*np.sin(z*.6+ph[0]); rr=np.hypot(x,y); g=np.abs(np.cos(a*ribs/2+ph[1])); b=1-.115*(1-g)**1.6*sstep(.05,.5,rr/R)+.02*np.sin(a*3+ph[2]); s=(((rr/(R*b))**2.3+np.abs(z/(H*.5))**2.3)**(1/2.3)-1)*H*.45; s=s+.42*np.exp(-(rr/(R*.20))**2)*(z>0)+.35*np.exp(-(rr/(R*.25))**2)*(z<0); return s
    P,N,F=solid(f,(-R*1.12,-R*1.12,-.1),(R*1.12,R*1.12,H*1.08),R*.045,int(9000*min(1.6,(R/2.6)))); a=np.arctan2(P[:,1],P[:,0])+.10*np.sin((P[:,2]-H*.5)*.6+ph[0]); g=np.abs(np.cos(a*ribs/2+ph[1])); C=mix(col[1],col[0],np.clip(g**.7+.18*nz(P,sd,1.3/R*3),0,1)); C=mix(C,(.45,.42,.12),.55*np.exp(-(np.hypot(P[:,0],P[:,1])/(R*.22))**2)*(P[:,2]>H*.5)); C=C*(1+.06*nz(P,sd+3,12/R))[:,None]; d.put(m,P,F,N,C)
    b=.42*R*.42; def_=lambda p:0
    def st(p): z=p[...,2]-H+.35; t=np.clip(z/stem,0,1); cx=.28*stem*t**2; a=np.arctan2(p[...,1],p[...,0]-cx); rr=np.hypot(p[...,0]-cx,p[...,1]); w=(b*1.25*(1-t)**2.2+b*.52+b*.22*t**4)*(1+.13*np.cos(5*a+t*2.2)); return smax(smax((rr-w)*.8,z-stem,.06),-z-.3,.05)
    P,N,F=solid(st,(-b*2,-b*2,H-.7),(b*2.3+.3*stem,b*2,H+stem),b*.14,1800); d.put('stem',P,F,N,mix((.42,.36,.16),(.66,.56,.32),np.clip(.5+.8*nz(P*[1,1,.3],sd,4/b),0,1))); return d
def corn(L=7.0,R=.98,sd=0):
    d=Dish(); r=rnd(sd); core=rv([(0,-L/2),(R*.80,-L/2),(R*.86,-L*.2),(R*.78,L*.25),(R*.40,L*.47),(0,L/2)],20,.6).xf(M=rot_y(math.pi/2)); d.part('corn',core,(.80,.55,.16)); nr=16; k0=rv([(0,-.5),(.72,-.42),(1,.05),(.86,.42),(.45,.60),(0,.62)],7,9.); nl=int(L/.30)
    pal=((.97,.74,.17),(.98,.82,.32),(.90,.58,.09),(.96,.88,.62))
    for j in range(nl):
        x=-L/2+.18+j*.30; t=(x+L/2)/L; rr=R*(.86*min(1,t*7+.55) if t<.1 else .86*(1-.62*max(0,(t-.55)/.45)**2.2))
        for i in range(nr):
            a=(i+(.0 if j%2 else .0))/nr*2*np.pi+.05*math.sin(j*.7+i); w=rr*2*np.pi/nr*.56
            if r.uniform()<.015: continue
            V=k0.V*[w,.165,.24*min(1,rr/R+.2)]; M=np.c_[[0,-math.sin(a),math.cos(a)],[1,0,0],[0,math.cos(a),math.sin(a)]]; d.put('corn',V@M.T+[x,rr*math.cos(a),rr*math.sin(a)],k0.F,None,np.array(pal[0 if r.uniform()<.62 else int(r.integers(4))])*U(r,.93,1.05))
    return d
def husk(L,w,sd,up=.9):
    r=rnd(sd); ph=r.uniform(0,6.28,3); f=lambda u,v:np.stack([-u*L,(v-.5)*2*w*np.sin(np.pi*np.clip(u*.86+.12,0,1))**.6+.25*np.sin(u*3+ph[0])*u,up*L*(u**1.7)*.42+.30*w*((v-.5)*2)**2+.05*np.sin(v*25+u*3)+.12*np.sin(u*6+ph[1])*u],-1); p=sheet(f,22,13,double=True); o=Dish(); o.put('husk',p.V,p.F,None,mix((.88,.80,.52),(.66,.70,.36),np.clip(.4+.6*nz(p.V*[.3,2,1],sd,1.5),0,1)*(1-.5*p.u)+.0)); return o
MH=np.array([(1.,0),(.84,.07),(.80,.17),(.68,.12),(.52,.13),(.54,.27),(.72,.46),(.60,.47),(.56,.60),(.40,.50),(.24,.29),(.16,.36),(.20,.55),(.06,.52),(-.02,.72),(-.14,.55),(-.32,.56),(-.25,.40),(-.38,.27),(-.22,.17),(-.13,.03)])
def mleaf(sd,R=1.4,c=None):
    """a maple leaf: five toothed lobes, creased along its veins, curling as it dries"""
    r=rnd(sd); o=Dish(); B=np.vstack([MH,MH[::-1]*[1,-1]]); n=8 if LOD==1 else 5; m=len(B); q=r.uniform(0,6.28,4); k=3 if LOD==1 else 2; B=np.vstack([B[a]*(1-s)+B[(a+1)%m]*s for a in range(m) for s in np.arange(k)/k]+[B[0]]); m=len(B); c0=np.array([.04,0]); cu=U(r,.14,.34)
    def f(u,v): i=v*(m-1); b=np.stack([np.interp(i,np.arange(m),B[:,0]),np.interp(i,np.arange(m),B[:,1])],-1); p=c0+(b-c0)*(u[...,None]**.85); x,y=p[...,0]*R,p[...,1]*R; a=np.arctan2(y,x+.10*R); rr=np.hypot(x,y); va=np.min([np.abs(np.angle(np.exp(1j*(a-t)))) for t in(0,.72,-.72,1.75,-1.75)],0); return np.stack([x,y,cu*rr*rr/R*(.6+.4*np.cos(a*2+q[0]))+.16*np.minimum(va,.5)*rr+.05*np.sin(x*4+q[1])*np.sin(y*5+q[2])*rr/R],-1)
    p=sheet(f,n+1,m,double=True); c=np.array(c or ((.74,.20,.05),(.88,.47,.08),(.58,.12,.05),(.82,.62,.14))[sd%4]); a=np.arctan2(p.V[:,1],p.V[:,0]+.10*R); va=np.min([np.abs(np.angle(np.exp(1j*(a-t)))) for t in(0,.72,-.72,1.75,-1.75)],0)*np.hypot(p.V[:,0],p.V[:,1]); C=mix(c*1.05,c*.55,np.clip(.25+.55*nz(p.V,sd,1.4/R*1.4),0,1)*p.u); C=mix(C,mix(c,(.95,.80,.42),.5),np.exp(-(va/(.035*R))**2)*.7*(1-p.u*.6)); o.put('fleaf',p.V,p.F,None,np.clip(C,0,1)); o.part('stem',tube(spl([[-.08*R,0,0],[-.45*R,.05,.04],[-.85*R,.02,.12]],7),np.linspace(.035,.05,7),5),(.50,.26,.12)); return o
def center():
    d=Dish(); d.add(pumpkin(4.15,5.25,12,sd=2,stem=1.55),t=(10.5,0,0)); d.add(corn(7.3,1.02,1),rot_z(.03),(-9.9,0,1.02)); d.add(corn(6.6,.96,2),rot_z(-.05),(-1.72,0,.96)); r=rnd(5)
    for i in range(4): d.add(husk(3.4-.3*i,.95,i,1.55-.45*i),rot_z((i-1.5)*.16),(-13.0,(i-1.5)*.28,.7)); d.add(husk(2.6,.75,9+i,1.5-.5*i),rot_z((i-1.5)*.2),(-4.7,(i-1.5)*.24,.65))
    d.add(pumpkin(2.7,3.3,9,((.90,.86,.74),(.74,.72,.58)),4,1.1),euler(.4,0,.08),(2.9,4.9,0)); d.add(pumpkin(1.9,2.2,8,((.80,.34,.08),(.62,.22,.04)),6,.8),euler(1.4,.10,0),(16.6,2.2,0)); d.add(pumpkin(1.5,2.9,7,((.45,.50,.24),(.86,.74,.36)),7,.9),euler(2,-.12,.1),(6.0,-2.9,0)); d.add(pumpkin(2.2,2.5,10,((.52,.58,.44),(.36,.44,.33)),8,.9),euler(.7,0,-.06),(-6.2,4.2,0))
    d.add(pumpkin(1.38,1.9,8,((.86,.44,.12),(.70,.28,.06)),12,.55),euler(.9,0,0),(3.85,0,0))   # the way up onto the big one
    for i in range(14): d.add(mleaf(i,U(r,1.1,1.9)),euler(U(r,0,6),U(r,-.1,.12),U(r,-.1,.1)),(U(r,-14,17),U(r,1.8,5.6) if i%3 else U(r,-3.6,-2.0),.14))
    for i in range(16): berry(d,(U(r,-3,17),U(r,-3.4,-1.9),.30),.28,80+i,.1)
    return d
# -------- the far side of the table: places laid, and everything else there is to eat
def glassware(kind,sd=0):
    o=Dish()
    if kind=='wine': pr=[(0,.02),(1.05,.02),(1.10,.07),(.30,.16),(.11,.35),(.10,2.3),(.30,2.55),(.98,3.3),(1.16,4.2),(1.02,5.4),(.90,6.1),(.875,6.12),(.865,6.05)]; o.part('glass',rv(pr,56,.16),(.95,.97,.97)); o.part('wine',rv([(0,2.62),(.28,2.62),(.93,3.32),(1.10,4.10),(1.06,4.06),(.95,4.03),(0,4.02)],52,.12),(.30,.02,.05))
    else: o.part('glass',rv([(0,.05),(.86,.05),(.90,.12),(1.05,3.4),(1.0,3.4),(.86,.35),(0,.30)],40,.2),(.94,.97,.98)); o.part('water',rv([(0,.32),(.85,.36),(.97,2.6),(0,2.6)],36,.3),(.86,.93,.95))
    return o
def votive(): o=Dish(); o.part('votive',rv([(0,.08),(.72,.08),(.80,.16),(.92,1.5),(.86,1.52),(.76,.3),(0,.26)],36,.12),(.98,.62,.28)); o.part('wax',rv([(0,.80),(.76,.80),(.76,.27)],28,.2),(1,.92,.76)); o.part('dark',tube([[0,0,.78],[.01,0,.92],[.03,0,1.0]],.028,6),(.05,.04,.03)); f=rv([(0,.94),(.12,1.02),(.185,1.20),(.15,1.42),(.07,1.72),(0,1.98)],18,.06); o.put('flame',f.V,f.F,None,mix((1,.55,.12),(1,.93,.66),np.clip((f.V[:,2]-.95)/.45,0,1))); return o
def setting(sd):
    o=Dish(); r=rnd(sd); o.add(plate(3.9,(.52,.36,.16),.34,64,(.44,.33,.22))); o.add(plate(3.2,(.36,.44,.52),.40,64),t=(.05,-.05,.26)); o.add(helping(sd*3+1,2.1),rot_z(U(r,-.6,.6)),(0,.1,.44)); o.add(napkin(sd,1.7,3.0,((.62,.20,.14),(.30,.36,.30))[sd%2]),rot_z(U(r,-.1,.1)),(-5.3,0,0)); o.add(fork(3.9),rot_z(math.pi/2+U(r,-.05,.05)),(-5.35,-1.9,.42)); o.add(fork(3.9,False),rot_z(-math.pi/2+U(r,-.05,.05)),(4.8,1.6,.05)); o.add(glassware('wine'),t=(4.9,3.0,0)); o.add(glassware('water'),t=(3.0,4.3,0)); return o
def pie(cut=True,kind=0):
    o=Dish(); R=3.3; o.part('stone',rv([(0,0),(R*.80,0),(R*.84,.08),(R*1.02,.95),(R*1.10,1.0),(R*1.10,1.08),(R*1.0,1.05),(R*.82,.2),(0,.15)],72,.12),(.80,.76,.68)); w=.62
    def top(u,v): t=w/2+(6.2832-w)*v if cut else v*6.2832; r=R*.97*u; return np.stack([r*np.cos(t),r*np.sin(t),1.02-.10*np.exp(-(u/.25)**2)+.02*np.sin(r*3+t*4)+.05*sstep(.9,.97,u)],-1)
    p=sheet(top,26,90); n=np.cross(p.V[p.F[200,1]]-p.V[p.F[200,0]],p.V[p.F[200,2]]-p.V[p.F[200,0]]); p.F=p.F if n[2]>0 else p.F[:,::-1]; o.put('custard',p.V,p.F,None,mix(np.ones((len(p.V),3))*(.72,.33,.09),(.42,.17,.05),np.clip(.35+.6*nz(p.V,3,1.6),0,1)*.6+.3*sstep(.8,.95,p.UV[:,0])))
    for s,t in ((1,w/2),(-1,-w/2)):
        if cut: f=lambda u,v:np.stack([R*.97*u*np.cos(t),R*.97*u*np.sin(t),.2+.82*v],-1); q=sheet(f,14,5,double=True); o.put('custard',q.V,q.F,None,mix(np.ones((len(q.V),3))*(.80,.42,.13),(.86,.66,.38),sstep(.18,.08,q.v)))
    n=30
    for i in range(n):
        t=w/2+.05+(6.2832-w-.1)*(i+.5)/n; P,N,F=CR; o.put('roll',P@rot_z(t+.5).T+[R*1.0*math.cos(t),R*1.0*math.sin(t),1.12],F,N@rot_z(t+.5).T,crust(P,N,(.74,.44,.17),(.92,.74,.45),i))
    if kind==0: o.add(dollopc(),t=(0,.2,1.0))
    return o
def dollopc(): o=Dish(); f=lambda p:smin(ell(p,(0,0,.18),(.9,.9,.34)),smin(ell(p,(0,0,.5),(.62,.62,.32)),cone(p,(0,0,.6),(.08,0,1.15),.34,.05),.15),.10)+.05*np.sin(np.arctan2(p[...,1],p[...,0])*7+p[...,2]*5); P,N,F=solid(f,(-1.1,-1.1,-.2),(1.1,1.1,1.3),.06,1800); o.put('mash2',P,F,N,(.98,.96,.91)); return o
CR=None
def casserole(kind=0):
    o=Dish(); r=rnd(kind+30); f=lambda p:smax(rbox(p-np.array([0,0,1.1]),(4.4,2.8,1.1),.7),-rbox(p-np.array([0,0,1.55]),(4.1,2.5,1.2),.6),.10); g=lambda p:smin(f(p),rbox(p-np.array([0,0,1.75]),(5.0,1.0,.16),.12),.15) if 1 else 0
    P,N,F=solid(lambda p:smax(smin(rbox(p-np.array([0,0,1.1]),(4.4,2.8,1.1),.7),rbox(p-np.array([0,0,1.78]),(5.1,1.1,.17),.13),.18),-rbox(p-np.array([0,0,1.75]),(4.08,2.48,1.25),.55),.10),(-5.4,-3.1,-.1),(5.4,3.1,2.5),.11,5200); o.put('stone',P,F,N,mix(((.60,.22,.14),(.30,.42,.46))[kind],(.86,.80,.70),sstep(1.95,2.15,P[:,2])))
    if kind==0:
        for i in range(9): o.add(beans(50+i,12,1.9),rot_z(U(r,0,3)),(U(r,-2.9,2.9),U(r,-1.5,1.5),1.45))
        for i in range(60): x,y=U(r,-3.6,3.6),U(r,-2.0,2.0); a=np.linspace(0,U(r,3,5.6),12); q=np.c_[.26*np.cos(a),.26*np.sin(a),.05*a]; s=tube(q,.055,6); o.put('crumb',s.V@euler(U(r,0,6),U(r,-.7,.7),0).T+[x,y,2.0+U(r,-.1,.2)],s.F,None,mix((.82,.55,.22),(.55,.30,.09),r.uniform()))
    else:
        for i in range(5): o.add(stuffing(70+i,90,1.7),t=((i-2)*1.45,U(r,-.6,.6),1.35),k=1.1)
    return o
def carrots():
    o=Dish(); pl=plate(5.2,(.36,.44,.52),.55); [q.update(P=q['P']*[1,.62,1]) for q in pl['china']]; o.add(pl); r=rnd(3)
    for i in range(11):
        L=U(r,5.2,6.6); t=np.linspace(0,1,30); b=U(r,-.35,.35); q=np.c_[(t-.5)*L,b*np.sin(t*3.1),.05*np.sin(t*6+i)]; R0=U(r,.36,.46); rd=R0*np.clip(1-t,0,1)**.42*(1-.30*t)*np.clip(t/.035,.35,1)**.5+.015; s=tube(q,rd,16); s.V+=(.018*np.sin(s.V[:,0]*U(r,14,18)+2*np.sin(s.V[:,0]*3)))[:,None]*np.array([0,0,1.]); C=mix((.93,.42,.07),(.82,.30,.05),np.clip(.5+.7*nz(s.V,i,1.6),0,1)); C=C*U(r,.74,1.10); C=C*(1-.45*np.clip(-smooth_normals(s.V,s.F)[:,2]+.15,0,1))[:,None]; C=mix(C,(.26,.11,.05),np.clip(nz(s.V,i+20,1.1)-.35,0,1)*.75); C=mix(C,(.55,.42,.14),np.exp(-((s.V[:,0]+L/2)/.16)**2)); M=rot_z(U(r,-.10,.10)+(math.pi if i%2 else 0)); c=np.array([U(r,-.35,.35),((i%6)-2.5)*.84,.62+.62*(i//6)]); o.put('glazed',s.V@M.T+c,s.F,None,C)
        for k in range(4): g=tube(spl([[-L/2,0,0],[-L/2-.35,U(r,-.10,.10),.10],[-L/2-U(r,.6,.95),U(r,-.30,.30),U(r,.05,.35)]],7),np.linspace(.075,.03,7),6); o.put('herb',g.V@M.T+c,g.F,None,(.36,.48,.16))
    for i in range(40): a,q=U(r,0,6.28),2.4*math.sqrt(U(r,0,1)); l=leaf(.26,.12,.3,.2,3); o.put('herb',l.V@euler(U(r,0,6),U(r,-.5,.5),0).T+[1.1*q*math.cos(a),q*math.sin(a)*.9,1.52-.10*(abs(q)>1.6)*4],l.F,None,mix((.18,.38,.10),(.34,.54,.18),r.uniform()))
    for i in range(4): o.add(rosemary(90+i,2.),rot_z(U(r,0,6)),(U(r,-1.5,1.5),U(r,-.8,.8),1.35))
    return o
def cornbread():
    o=Dish(); b=box(4.0,2.5,.22,.08); o.put('board',b.V+[0,0,.22],b.F,None,(.52,.31,.15)); r=rnd(2); 
    for i,(x,y,z) in enumerate(((-2.2,.2,0),(-.4,.5,0),(1.5,.1,0),(-1.2,.35,1.12),(.6,.3,1.12),(2.9,-1.0,0))): P,N,F=solid(lambda p:rbox(p,(.86,.86,.55),.14)+.03*np.sin(p[...,0]*6)*np.sin(p[...,1]*7),(-1.1,)*3,(1.1,)*3,.075,1300); C=mix((.95,.77,.36),(.70,.40,.13),sstep(.42,.55,P[:,2])); C=C*(1+.10*nz(P,i,7.))[:,None]; o.put('crumb',P@rot_z(U(r,-.3,.3)).T+[x,y,1.0+z],F,N,C)
    return o
def vino(): o=Dish(); H,R=11.,1.35; o.part('gloss',rv([(0,.1),(R*.7,.25),(R*.94,0),(R,.3),(R,H*.60),(R*.93,H*.66),(R*.55,H*.735),(R*.37,H*.79),(R*.345,H*.955),(R*.42,H*.957),(R*.42,H*.985),(R*.33,H)],40,.4),(.035,.05,.03)); o.part('foil',rv([(R*.36,H*.80),(R*.37,H*.955),(R*.43,H*.956),(R*.43,H*.99),(0,H*1.002)],28,.4),(.42,.10,.10)); w=sheet(lambda u,v:np.stack([R*1.01*np.sin((u-.5)*2.8),-R*1.01*np.cos((u-.5)*2.8),H*(.16+.34*v)],-1),17,4); o['label']=[dict(P=w.V,F=w.F,N=smooth_normals(w.V,w.F),C=np.ones((len(w.V),3))*(.92,.87,.74))]; return o
def shaker(c):
    o=Dish(); b=rv([(0,0),(.70,0),(.78,.05),(.80,.18),(.80,.95),(.72,1.35),(.60,1.72),(.565,2.0)],48,.10); C=mix(np.ones((len(b.V),3))*c,np.array(c)*.72,sstep(.30,.26,b.V[:,2])*.6); o.put('stone',b.V,b.F,None,C); o.part('silver',rv([(.60,1.98),(.62,2.02),(.62,2.34),(.58,2.50),(.42,2.66),(.20,2.74),(0,2.76)],44,.06,lambda th,t,R,z:1+.012*np.cos(th*28)*((z>2.05)&(z<2.32))),(.90,.89,.87))
    for k in range(7): a=k*1.047; q=0 if k==6 else .24; o.part('dark',rv([(0,.012),(.035,.010),(.045,0)],8,.05),(.03,.03,.03)) if 0 else o.put('dark',_revolve([(.045,-.01),(.038,.012),(0,.014)],9).V+[q*math.cos(a),q*math.sin(a),2.752-.10*(q>0)*.55],_revolve([(.045,-.01),(.038,.012),(0,.014)],9).F,None,(.03,.03,.03))
    return o
def table():
    global LOD
    LOD=.5
    try: return table_()
    finally: LOD=1.
def table_():
    d=Dish(); r=rnd(77); X=(-12,8,22,36,104,118,132,146,160,174,216,230,244,258)
    for i,x in enumerate(X): d.add(setting(i),rot_z(U(r,-.04,.04)),(x,10.4,0))
    E=[(2,22,lambda:casserole(1)),(15,19.5,lambda:pie()),(29,20.5,lambda:carrots()),(97,20,lambda:pumpkin(3.0,3.6,11,sd=21,stem=1.2)),(103,24,lambda:pie(False,1)),(111,20.5,lambda:casserole(0)),(125,21,lambda:cornbread()),(153,21,lambda:carrots()),(167,20,lambda:pie()),(181,21,lambda:casserole(1)),(192,22,lambda:pumpkin(2.6,3.0,9,((.90,.86,.74),(.74,.72,.58)),23,1.)),(197,20.5,lambda:cornbread()),(209,20.5,lambda:pie(True,1)),(223,21,lambda:casserole(0)),(238,21,lambda:carrots()),(254,23,lambda:pie())]
    for x,y,f in E: d.add(f(),rot_z(U(r,-.15,.15)),(x,y,0))
    for i,x in enumerate(VOT): d.add(votive(),t=(x,VD[i],0))
    for i,x in enumerate((-1,29.5,111.5,139.5,167,195.5,223.5,251)): d.add(shaker(((.90,.88,.82),(.20,.19,.19))[i%2]),t=(x+.9,15.2,0)); d.add(shaker(((.20,.19,.19),(.90,.88,.82))[i%2]),t=(x-.9,15.6,0))
    for i in range(60): x=U(r,-16,262); d.add(mleaf(200+i,U(r,.9,1.7)),euler(U(r,0,6),U(r,-.08,.08),U(r,-.08,.08)),(x,U(r,16,27),.12))
    return d
VOT=[1.,15.,28.5,42.,98.,110.5,125.,139.,153.,167.,181.,195.,209.,223.,237.,251.]; VD=[15.5,16.5,15.2,17.,16.,15.6,16.6,15.4,16.4,15.5,16.8,15.4,16.2,15.5,16.6,15.6]
_c=lambda p:smin(ell(p,(0,0,0),(.42,.24,.24)),ell(p,(.12,.05,.05),(.32,.24,.22)),.1)
CR=solid(_c,(-.6,-.4,-.4),(.6,.4,.4),.055,260)
# name: maker, its middle on the table
DISH=dict(rolls=(rolls,14.),cran=(cran,33.),mash=(mash,106.),gravy=(gravy,125.),ladle=(ladle,125.),turkey=(bird,143.),candle=(candle,156.),cran2=(cran,173.),plates=(plates,194.),center=(center,224.),table=(table,0.))
