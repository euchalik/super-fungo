"""his yard laid out (python3.13 scene.py -> np/scene.pkl). S: what stands still; D: what moves (each round its own origin)"""
import sys,pickle,time; from kit import *; from plan import *; import plan as PL; t0=time.time(); S=Dish(); D={}; LAMP=[]      # LAMP: (place, aim, cone, strength)
CON=(.66,.60,.58); TILE=(.80,.86,.74); WHITE=(.90,.88,.85); rr=rnd(5)
def wall(m,x0,d0,x1,d1,u0,u1,n,col=(1,1,1),st=.7):      # an upright sheet facing n
    L=math.hypot(x1-x0,d1-d0); a=max(1,int(L/st)); b=max(1,int((u1-u0)/st)); U_,V_=np.meshgrid(np.linspace(0,1,a+1),np.linspace(0,1,b+1),indexing='ij'); P=np.stack([x0+(x1-x0)*U_,d0+(d1-d0)*U_,u0+(u1-u0)*V_],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(a),np.arange(b),indexing='ij'); k=(i*(b+1)+j).ravel(); F=np.vstack([np.c_[k,k+b+1,k+b+2],np.c_[k,k+b+2,k+1]]); fn=np.cross(P[F[0,1]]-P[F[0,0]],P[F[0,2]]-P[F[0,0]]); F=F if fn@np.array(n,float)>0 else F[:,::-1]; S.put(m,P,F,np.tile(np.array(n,float),(len(P),1)),col)
def flat_(m,xs,ds,z,keep,col=(1,1,1),zf=None):
    X,Q=np.meshgrid(xs,ds,indexing='ij'); n=len(ds); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); cx=(X[:-1,:-1]+X[1:,1:])/2; cd=(Q[:-1,:-1]+Q[1:,1:])/2; a=a[keep(cx,cd).ravel()]; F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); Z_=np.full_like(X,z) if zf is None else zf(X,Q); P=np.stack([X,Q,Z_],-1).reshape(-1,3); u,iv=np.unique(F,return_inverse=True); S.put(m,P[u],iv.reshape(-1,3),np.tile([0,0,1.],(len(u),1)),col)
def coping(x0,d0,x1,d1,w,z,th,out,L=7.2,bev=.16):      # cast slabs laid end to end: (x0,d0)-(x1,d1) is the inner edge, out the way they lie
    v=np.array([x1-x0,d1-d0],float); n=max(1,round(np.linalg.norm(v)/L)); e=v/n; ln=np.linalg.norm(e); ang=math.atan2(e[1],e[0]); o=np.array(out,float); x0-=o[0]*.17; x1-=o[0]*.17; d0-=o[1]*.17; d1-=o[1]*.17; w+=.17; th=min(th,.62) if z<1 else th
    for i in range(n): c=np.array([x0,d0])+e*(i+.5)+o*w/2; k=U(rr,.92,1.05); bx(S,'conc',(c[0],c[1],z-th/2),(ln/2-.012,w/2,th/2),tuple(q*k for q in CON),min(bev,.075),rot_z(ang+U(rr,-.002,.002)),3)
# ---------------------------------------------------------------- the ground
SB=lambda x,d:(x>91.7)&(x<129.3)&(d>-6.5)&(d<11.3)
pool_=lambda x,d:inpool(x,d)
xs=np.unique(np.r_[np.arange(-60,-8,2.),np.arange(-8,199.01,.5),[100.,129.,197.]]); ds=np.unique(np.r_[np.arange(-26,-8,1.),np.arange(-8,10,.5),np.arange(10,30.1,1.),[-6.2,9.5]])
flat_('deck',xs,ds,0.,lambda x,d:~pool_(x,d)&~SB(x,d)&(x<199.0)&~((d>10.5)&(x<26)),CON)
flat_('soil',np.arange(-40,200,1.),np.arange(10.5,31,1.),-.02,lambda x,d:(x<26)|(d>19.5),(.42,.34,.28),lambda X,Q:-.02+.20*np.sin(X*.9+Q)*np.sin(Q*1.3)*.5+.15+np.where(Q>19,.2,0))
flat_('lawn',np.arange(199,262,.6),np.arange(-26,31,.6),-.12,lambda x,d:x>198,(.16,.26,.07))
PAV=[]
x=200.2
while x<238: w=5.4; PAV.append((x,x+w,-3.1,3.2)); x+=w+1.25
PAV+=[(203,212,7.2,11.5),(214.5,224,8.2,12.5)]
for a,b,c,d in PAV: bx(S,'conc',((a+b)/2,(c+d)/2,-.22),((b-a)/2,(d-c)/2,.24),tuple(q*U(rr,.9,1.04) for q in CON),.10,rot_z(U(rr,-.012,.012)),2)
# ---------------------------------------------------------------- the pool: floor, walls, the steps, its stone edge
BOT=-12.
flat_('shell',np.arange(100,189,1.5),np.arange(-26,9.6,1.5)[:-1].tolist()+[9.5],BOT,lambda x,d:(x<188)&((x>129)|(d<-5)))
def W2(x0,d0,x1,d1,n,top=-.0): wall('tile',x0,d0,x1,d1,WL-1.5,top,n,TILE,.6); wall('shell',x0,d0,x1,d1,BOT,WL-1.5,n,(1,1,1),1.5)
W2(129,9.5,197,9.5,(0,-1,0)); W2(100,-26,100,-6.2,(1,0,0)); W2(129,-6.2,129,9.5,(-1,0,0) if 0 else (1,0,0),5.5); W2(100,-6.2,129,-6.2,(0,-1,0),5.5); W2(197,-26,197,9.5,(-1,0,0))
for x1,z,b in((195.,-1.03,2.),(187.,-2.02,8.),(184.6,-5.0,2.5),(182.2,-8.2,2.5)):      # the last step, the shelf he wades, the steps down
    flat_('shell',np.linspace(x1,x1+b,int(b)+1),np.arange(-26,9.51,1.),z,lambda x,d:x>0); wall('shell',x1,-26,x1,9.5,z-3.4,z,(-1,0,0),(1.04,1.04,1.04),1.)
coping(129.4,9.5,199,9.5,2.3,.06,1.0,(0,1)); coping(100,-26,100,-6.6,2.3,.06,1.0,(-1,0)); coping(197,-26,197,-3.9,2.3,.06,1.,(1,0)); coping(197,3.6,197,9.5,2.3,.06,1.,(1,0)); coping(197,-3.9,197,3.6,2.3,.02,1.,(1,0),3.8)
# ---------------------------------------------------------------- the hot tub
wall('wallc',92,-6.2,92,11,0,5.6,(-1,0,0),CON,.5); wall('wallc',92,-6.2,100,-6.2,0,5.6,(0,-1,0),CON,.5); wall('wallc',92,11,129,11,0,5.6,(0,1,0),CON,1.5)
IN=(95.6,125.4,-3.4,8.2)      # inside edges
for a,b,c,d,n in((IN[0],IN[2],IN[0],IN[3],(1,0,0)),(IN[1],IN[2],IN[1],IN[3],(-1,0,0)),(IN[0],IN[3],IN[1],IN[3],(0,-1,0)),(IN[0],IN[2],IN[1],IN[2],(0,1,0))): wall('tile',a,b,c,d,4.6,5.7,n,TILE,.6); wall('shell',a,b,c,d,-1.,4.6,n)
flat_('shell',np.arange(95.6,125.41,1.49),np.arange(-3.4,8.21,1.45),-1.,lambda x,d:x>0); flat_('shell',np.arange(95.6,125.41,1.49),np.arange(6.2,8.21,1.),2.6,lambda x,d:x>0); wall('shell',95.6,6.2,125.4,6.2,-1,2.6,(0,-1,0))
bx(S,'dark',(0,0,-40),(.1,.1,.1),(0,0,0))
NX=(114.2,119.)      # where it spills over
for (a,b) in((91.7,NX[0]),(NX[1],129.3)): coping(a,-3.4,b,-3.4,3.2,7.,1.4,(0,-1),6.)
bx(S,'tilec',((NX[0]+NX[1])/2,-5.0,5.55),((NX[1]-NX[0])/2+.05,1.35,.30),TILE,.06); wall('tile',NX[0],-6.5,NX[0],-3.4,5.5,6.4,(1,0,0),TILE); wall('tile',NX[1],-6.5,NX[1],-3.4,5.5,6.4,(-1,0,0),TILE)
coping(95.6,-3.4,95.6,8.2,3.9,7.,1.4,(-1,0),5.8); coping(125.4,-3.4,125.4,8.2,3.9,7.,1.4,(1,0),5.8); coping(91.7,8.2,129.3,8.2,3.1,7.,1.4,(0,1),6.3)
bx(S,'conc',(89.85,2.4,2.),(1.85,4.,2.),CON,.14,np.eye(3),3); bx(S,'conc',(87.0,2.4,1.),(1.0,4.,1.),CON,.12,np.eye(3),3)      # the block he climbs in by
bx(S,'conc',(131.2,2.9,-3.2),(1.8,4.5,4.2),CON,.14,np.eye(3),3); bx(S,'conc',(130.2,2.9,1.2),(.8,4.5,2.8),CON,.14,np.eye(3),3)      # the way back up out of the pool
# ---------------------------------------------------------------- the house
wall('stucco',-60,12.5,26,12.5,-.5,26,(0,-1,0),(.80,.68,.62),.8); wall('stucco',26,12.5,26,40,-.5,26,(1,0,0),(.80,.68,.62),1.2)
extr(S,'white',[(-62,21.),(28.4,21.),(28.4,22.6),(-62,22.6)],8.6,42,WHITE,.1)
for i in range(17): bx(S,'white',(-44+i*4.4,10.8,20.3),(.45,2.2,.75),WHITE,.06)
def window(x,z,w,h):
    for a,b,c,e in((x,z,w+.5,.28),(x,z+h,w+.5,.28)): bx(S,'white',(a+w/2,12.35,b),(c/2,.38,e),WHITE,.07)
    for a in(x,x+w/2,x+w): bx(S,'white',(a,12.35,z+h/2),(.24,.36,h/2),WHITE,.07)
    for k,(a,b) in enumerate(((x+.2,x+w/2-.2),(x+w/2+.2,x+w-.2))):
        S.put('glow',[(a,12.44,z+.2),(b,12.44,z+.2),(b,12.44,z+h*.52),(a,12.44,z+h*.52)],[[0,1,2],[0,2,3]],np.tile([0,-1.,0],(4,1)),(1.,.50,.20)); 
        for j in range(9): bx(S,'white',((a+b)/2,12.36,z+h*.55+j*h*.049),((b-a)/2,.05,h*.021),(.78,.72,.66),.01)
window(12.,7.2,8.4,5.); window(-22,7.2,9,5.)
bx(S,'white',(-2.2,12.45,6.),(3.,.10,6.2),(.72,.66,.60),.05); bx(S,'dark',(-.1,12.2,5.6),(.16,.2,.55),(.15,.13,.12),.05); bx(S,'dark',(-.5,12.0,5.3),(.5,.1,.08),(.15,.13,.12),.04)
t=revolve([(0,-.95),(.62,-.95),(.66,-.9),(.66,.9),(.62,.95),(0,.95)],22); S.put('dark',t.V+[4.4,11.55,11.2],t.F,None,(.09,.08,.09)); bx(S,'dark',(4.4,12.2,11.2),(.3,.35,.3),(.09,.08,.09),.04); S.put('glow',[(4.4+.55*math.cos(a),11.55+.55*math.sin(a),10.22) for a in np.linspace(0,TAU,16,endpoint=False)],[[0,i+1,i] for i in range(1,15)],np.tile([0,0,-1.],(16,1)),(2.2,1.3,.6)); LAMP+=[((4.4,11.3,10.),(0,-.10,-1),.50,95.),((4.4,11.3,10.2),(0,-.5,-1),.0,26.),((16,11.,9),(0,-1,-.45),.15,26.)]
bar(S,[(23.6,12.2,0),(23.6,12.2,15.),(23.6,11.6,16.3),(23.6,10.6,16.5),(23.6,9.9,15.9)],.17,(.45,.30,.22)); S.part('dark',revolve([(0,0),(.2,0),(.75,-.35),(.72,-.45),(0,-.42)],20).xf(t=(23.6,9.8,15.9)),(.45,.30,.22)); bx(S,'dark',(23.6,12.1,7.),(.5,.3,.3),(.45,.30,.22),.06)
for x,h,s in((9.2,6.,1),(21.,5.2,2),(27.5,5.6,3),(-6,5.,4)):
    for k in range(3): S.add(grass(h*U(rr,.8,1.1),s*7+k,60,((.30,.30,.14),(.66,.58,.36)),.42),np.eye(3),(x+U(rr,-.5,.5),11.3+U(rr,-.4,.4),0))
# ---------------------------------------------------------------- furniture
for i,(c,an) in enumerate((((.93,.91,.86),.04),((.20,.62,.66),-.07),((.93,.91,.86),.03),((.96,.52,.30),-.03))):      # pool towels, folded and stacked: a step up to the lounger
    z=.02+i*.5; t_=np.linspace(0,1,64); a_=np.pi*np.clip((t_-.47)/.06,0,1); x_=np.where(t_<.47,-1.28+2.5*t_/.47,np.where(t_>.53,1.22-2.5*(t_-.53)/.47,1.22+.12*np.sin(a_))); zz=.125+np.where(t_<.47,0,np.where(t_>.53,.25,.125-.125*np.cos(a_))); o_=Dish(); sweep(o_,'towel',np.c_[x_,zz],2.5-.06*i,.125,c,26,8.,None,None,.014,i); S.add(o_,rot_z(an*.45),(29.38,.9,z))
S.add(chair(3.2),rot_z(-math.pi/2+.0),(14.5,6.2,0)); S.add(table_(5.3,3.),rot_z(.0),(20.85,1.2,0)); S.add(cup(),rot_z(.5),(22.4,2.9,3.)); CH=chaise(); S.add(CH,np.eye(3),(32.,2.2,0)); S.add(chaise(),rot_z(.05),(62.,13.6,0)); S.add(table_(6.3,3.),rot_z(.0),(64.85,1.2,0)); S.add(bench(10.3,3.),rot_z(.0),(203.85,1.1,0)); S.add(chair(),rot_z(2.5),(226.5,8.8,0)); S.add(chair(),rot_z(.9),(-7,6.,0))
for u in UMB: S.add(pole(u['hub']),np.eye(3),(u['x'],u['d'],0))
for x,d,nx in((143.5,-3.2,0),(152.,-7.5,1),(171.,-4.8,2),(160.5,-11.,0)):      # his dive rings, on the bottom
    a=np.linspace(0,TAU,41); t=tube(np.stack([x+1.25*np.cos(a),d+1.25*np.sin(a),np.full(41,BOT+.16)],-1),.15,7,None,False); S.put('dark',t.V,t.F,None,[(.1,.25,.9),(.95,.75,.1),(.9,.15,.3)][nx])
# ---------------------------------------------------------------- hedge, fence, what grows
def hedge(x0,x1,d,h,sd,dens=4.6):
    r=rnd(sd); xs=np.arange(x0,x1+.1,1.); zs=np.linspace(-.2,1,16); X,Z_=np.meshgrid(xs,zs,indexing='ij'); hh=h+1.1*np.sin(X*.21+sd)+.7*np.sin(X*.53); P=np.stack([X,d+1.1*smooth_noise(np.stack([X,Z_*h,0*X],-1).reshape(-1,3),sd,.45).reshape(X.shape)+3.*np.clip(Z_-.80,0,1)**1.4*4,Z_*hh],-1).reshape(-1,3); n=len(zs); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); N=smooth_normals(P,F); N=N if N[:,1].mean()<0 else -N; S.put('hedge',P,F,N,(.40,.40,.40))
    k=int((x1-x0)*h*dens); q=r.integers(0,len(F),k); w=r.dirichlet((1,1,1),k); C0=(P[F[q]]*w[...,None]).sum(1); NN=nrm((N[F[q]]*w[...,None]).sum(1)); nn=nrm(NN+r.normal(0,.42,(k,3))+[0,-.25,.25]); up_=nrm(np.array([0,0,1.])+r.normal(0,.75,(k,3))); ax=nrm(up_-nn*(up_*nn).sum(1,keepdims=True)); sd_=np.cross(ax,nn); L=r.uniform(.85,1.55,k)[:,None]; c=C0+NN*r.uniform(.05,.70,k)[:,None]; V=np.stack([c-sd_*L*.5-ax*L*.5,c+sd_*L*.5-ax*L*.5,c+sd_*L*.5+ax*L*.5,c-sd_*L*.5+ax*L*.5],1).reshape(-1,3); b=np.arange(k)[:,None]*4; F2=np.vstack([b+[0,1,2],b+[0,2,3]]); ce=r.integers(0,4,k); cx=(ce%2)*.5; cy=(ce//2)*.5; e=.006; uv=np.stack([np.c_[cx+e,cy+.5-e],np.c_[cx+.5-e,cy+.5-e],np.c_[cx+.5-e,cy+e],np.c_[cx+e,cy+e]],1).reshape(-1,2); tn=np.repeat(r.uniform(.45,1.,k),4)[:,None]; S.setdefault('sprig',[]).append(dict(P=V,F=F2,N=np.repeat(nn,4,0),C=np.repeat(tn,3,1),UV=uv))
hedge(25,126,23.5,13.,1); hedge(166,262,23.5,13.2,2); hedge(118,172,33.,15.5,3,2.6)
wall('fence',124,24.,169,24.,-.5,11.,(0,-1,0),(1,1,1),.7)
for x in np.arange(126,169,8.): bx(S,'wood',(x,24.25,5.),(.35,.3,6.2),(.40,.34,.30),.05)
q=dict(P=np.array([[151.5,23.85,6.6],[156.7,23.85,6.66],[156.64,23.85,10.5],[151.44,23.85,10.44]]),F=np.array([[0,1,2],[0,2,3]]),N=np.tile([0,-1.,0],(4,1)),C=np.ones((4,3)),UV=np.array([[0,1],[1,1],[1,0],[0,0.]])); S.setdefault('sign',[]).append(q)
for x,d,f in((131,20.5,lambda:agave(3.6,24,11,2)),(137.5,20.,lambda:barrel(3.2,1.5,5,1,.05)),(141.3,21.,lambda:barrel(4.6,1.0,6,1,.06)),(146,20.2,lambda:ocotillo(10.,4,7)),(160,20.4,lambda:barrel(2.8,1.35,8,1,-.05)),(164.5,20.6,lambda:agave(3.2,22,13,2))): f=f(); S.add(next(q for q in f if hasattr(q,"items")) if isinstance(f,tuple) else f,rot_z(x),(x,d,.1))
for i in range(130): x=U(rr,126,167); z=abs(U(rr,-.5,.5))+.12; S.add(rock(z*1.3,z,z*.9,i%30,tris=50),rot_z(i*1.3),(x,U(rr,18.5,22.5),.0))
# lights set in the ground behind, shining up into the leaves
def up(x,d,I=60.,aim=(0,.42,1)):
    t=revolve([(0,0),(.42,0),(.50,.15),(.38,.55),(.34,.8),(.28,.82),(0,.7)],16); S.put('dark',t.V+[x,d,0],t.F,None,(.08,.08,.08)); S.put('glow',[(x+.27*math.cos(a),d+.27*math.sin(a),.84) for a in np.linspace(0,TAU,10,endpoint=False)],[[0,i,i+1] for i in range(1,9)],np.tile([0,0,1.],(10,1)),(2.2,1.6,.8)); LAMP.append(((x,d,.9),aim,.30,I))
for x in(33,47,62,76,90,104,119): up(x,20.3,U(rr,70,120))
for x in(128.5,143,158,176,190,205,222,236): up(x,19.6 if x>168 else 18.6,U(rr,60,110))
up(214.6,4.4,95.,(.12,.10,1)); up(219.3,4.2,60.,(-.22,.12,1))
S.add(baretree(3),rot_z(-.4),(217.2,6.8,-.1))
# palms past the hedge, lit from below
for x,d,k,s,I in((58,37,1.0,2,420),(134,42,1.15,5,520),(184,38,.95,8,420)): S.add(feather(30.,s),rot_z(x),(x,d,-1),k); LAMP.append(((x+1.5,d-5,.5),(-.03,.14,1),.80,I*1.5))
for x,d,h,s in((18,44,40,11),(39,52,46,12),(88,48,42,13),(109,56,50,14),(152,54,46,15),(171,60,52,16),(206,46,40,17),(228,54,47,18),(246,46,40,19),(74,66,56,20)): S.add(palm(h,1.5,h*.72,s,2,(U(rr,-1.5,1.5),0),crownR=3.4,nl=18,dead=10),np.eye(3),(x,d,-2)); LAMP.append(((x,d-6,0),(0,.11,1),.90,I*1.5))
# the lines overhead
bx(S,'wood',(122,46,17),(.55,.5,19),(.24,.19,.17),.06); bx(S,'wood',(122,45.6,33.),(4.4,.25,.25),(.24,.19,.17),.05)
for k,(z,d) in enumerate(((33.4,45.6),(33.4,46.4),(30.2,46))):
    for a,b in((-60,122),(122,290)): t_=np.linspace(0,1,30); P=np.stack([a+(b-a)*t_,np.full(30,float(d)),z-26.*t_*(1-t_)*((b-a)/182)**2*.5+(0 if 1 else 0)],-1); tb=tube(P,.07,4,None,False); S.put('dark',tb.V,tb.F,None,(.05,.045,.06))
# ---------------------------------------------------------------- grass underfoot
r=rnd(77); n=30000; X=r.uniform(199,240,n); Q=np.where(r.uniform(0,1,n)<.80,r.uniform(-19,4.6,n),r.uniform(4,17,n)); ok=np.ones(n,bool)
for a,b,c,d in PAV: ok&=~((X>a-.05)&(X<b+.05)&(Q>c-.05)&(Q<d+.05))
X,Q=X[ok],Q[ok]; n=len(X); a=r.uniform(0,6.28,n); h=r.uniform(.30,.62,n); w=r.uniform(.035,.06,n); ln=r.normal(0,.16,(n,2)); V=np.stack([np.stack([X-np.cos(a)*w,Q-np.sin(a)*w,0*X-.1],-1),np.stack([X+np.cos(a)*w,Q+np.sin(a)*w,0*X-.1],-1),np.stack([X+ln[:,0],Q+ln[:,1],h],-1)],1).reshape(-1,3); c=mix((.22,.38,.08),(.50,.68,.20),r.uniform(0,1,n)); C=np.repeat(c,3,0); C[::3]*=.5; C[1::3]*=.5; S.put('leafk',V,np.arange(n*3).reshape(-1,3),np.tile([0,-.35,.94],(n*3,1)),C)
r=rnd(8)      # a few dry leaves blown about, each curled its own way
for i in range(70):
    x=U(r,-5,236); d=U(r,-9,11)
    if pool_(np.array([x]),np.array([d]))[0] or SB(np.array([x]),np.array([d]))[0] or abs(d)<1.1 or (8<x<58 and -3<d<9) or (62<x<92 and -3<d<9) or 199<x: continue
    V,F=dryleaf(U(r,.5,.95),i); V=V@rot_z(U(r,0,6.28)).T+[x,d,.02]; S.put('leafk',V,F,np.tile([0,0,1.],(len(V),1)),mix((.46,.27,.11),(.70,.50,.22),np.array(U(r,0,1))))
# lamps under water: a bright lens in a ring
for x,d,z in LAMPS: t=revolve([(0,0),(1.0,0),(1.05,.05)],28); M=rot_x(math.pi/2); S.put('lens',t.V@M.T+[x,d-.12,z],t.F,np.tile([0,-1.,0],(len(t.V),1)),(1,1,1)); a=np.linspace(0,TAU,33); t=tube(np.stack([x+1.18*np.cos(a),np.full(33,d-.1),z+1.18*np.sin(a)],-1),.17,8,None,False); S.put('shell',t.V,t.F,None,(.8,.85,.88))
print('still',sum(len(q['F']) for l in S.values() for q in l),round(time.time()-t0),flush=True)
# ---------------------------------------------------------------- what moves
D['orange']=disc(3.7,.85,'orange',1); D['lime']=disc(3.4,.75,'lime',2); D['bolster']=bolster(); D['mat']=mat_(); D['ball']=ball(); D['board']=board(); D['flamingo']=flamingo()
for i,u in enumerate(UMB):
    for k,q in umbskin(u['R'],u['hub'],DROP).items(): D['umb%d%s'%(i,k)]={'canvas':[q]}
def plane(x0,x1,d0,d1,z,st,keep=None):
    xs=np.linspace(x0,x1,int((x1-x0)/st)+1); ds=np.linspace(d0,d1,int((d1-d0)/st)+1); X,Q=np.meshgrid(xs,ds,indexing='ij'); n=len(ds); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); P=np.stack([X,Q,np.full_like(X,z)],-1).reshape(-1,3); return dict(P=P,F=F,N=np.tile([0,0,1.],(len(P),1)),C=np.ones((len(P),3)),raw=1)
D['wpool']={'water':[plane(129,197,-26,9.5,WL,.8),plane(100,129,-26,-6.2,WL,.8)]}; D['wspa']={'water':[plane(95.6,125.4,-3.4,8.2,SPA,.7)]}
def spill():
    def f(u,v): t=v; d=-5.0-1.45*np.clip(t/.20,0,1)-1.5*np.clip((t-.2)/.8,0,1)**.55; z=5.98-.10*np.clip(t/.2,0,1)-6.95*np.clip((t-.2)/.8,0,1)**1.7; x=NX[0]+.15+(NX[1]-NX[0]-.3)*u+.25*(u-.5)*-t; return np.stack([x,d+.07*np.sin(u*17)*t,z],-1)
    p=sheet(f,26,26); q=dict(P=p.V,F=p.F,N=smooth_normals(p.V,p.F),C=np.c_[p.u,p.v,0*p.u],raw=1); q['N']=np.where(q['N'][:,1:2]>0,-q['N'],q['N']); fn=np.cross(p.V[p.F[:,1]]-p.V[p.F[:,0]],p.V[p.F[:,2]]-p.V[p.F[:,0]]); q['F']=q['F'] if fn[:,1].mean()<0 else q['F'][:,::-1]; return q
D['spill']={'spill':[spill()]}
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI; import json
def topline(P,F,x0,x1,st=.25):
    R=RMI(trimesh.Trimesh(P,F,process=False)); xs=np.arange(x0,x1+.01,st); o=np.c_[xs,0*xs,0*xs+60]; loc,ir,_=R.intersects_location(o,np.tile([0,0,-1.],(len(xs),1)),multiple_hits=False); z=np.full(len(xs),-99.); z[ir]=loc[:,2]; return [round(float(x0),2),st,[round(float(v),3) for v in z]]
g=CH['green'][0]; MK=dict(ch=topline(g['P']+[32.,2.2,0],g['F'],31.25,57.3)); MK['um']=[]
for i,u in enumerate(UMB): q=D['umb%dopen'%i]['canvas'][0]; n_=NT*NV; f=q['F'][(q['F']<n_).all(1)]; MK['um'].append(topline(q['P']+[u['x'],u['d'],0],f,u['x']-9.,u['x']+9.,.5))
json.dump(MK,open('/home/claude/work/np/marks.json','w')); print({k:(v if k=='ch' else v[0]) for k,v in MK.items()})
pickle.dump(dict(S=dict(S),D={k:dict(v) for k,v in D.items()},LAMP=LAMP),open('/home/claude/work/np/scene.pkl','wb')); print({m:sum(len(q['F']) for q in l) for m,l in S.items()},{k:sum(len(q['F']) for l in v.values() for q in l) for k,v in D.items()},len(LAMP),round(time.time()-t0))
