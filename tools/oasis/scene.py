"""the oasis laid out. World tiles: x, d (away), u (up). python3.13 scene.py -> po/scene.pkl + po/marks.json; then light.py, pack.py"""
import sys,json,pickle,time; from palm import *; import plan as PL_; from plan import *; from plan import LAND as L_,BOULD,SLAB,LOG,LEAF as LV,VINE; t0=time.time()
S=Dish(); LIB={}; INST=[]; PIECE={}; CARD=[]; MK=dict(leaves=[]); PLC=[]
lz=lambda x,d:float(land(np.array([x]),np.array([d]))[0]); ins=lambda x,d:float(inside(np.array([x]),np.array([d]))[0])
def put(o,x,d,az=0.,k=1.,u=None): S.add(o,rot_z(az),(x,d,lz(x,d) if u is None else u),k)
def inst(nm,x,d,az=0.,k=1.,u=None): INST.append(dict(nm=nm,p=[x,d,lz(x,d) if u is None else u],az=az,k=k))
def free(x,d,w): return not any(math.hypot(x-a,d-b)<w+c for a,b,c in PLC)
def tag(x,d,w): PLC.append((x,d,w))
# ---------------------------------------------------------------- the library: things that stand in more than one place
LIB.update(palmA=palm(26.,2.5,0,1),palmB=palm(16.,2.2,5.5,2),palmC=palm(9.5,1.95,0,3,1,(.5,0),crownR=2.7,nl=18,dead=14),palmD=palm(21.,2.3,0,4,1,(-.6,0)),farA=palm(26.,2.4,0,1,2),farB=palm(16.,2.1,5.,2,2),farD=palm(21.,2.2,0,4,2),young1=young(4.6,3),young2=young(3.4,8,8,1.9),hog1=hedgehog(13,1.,1),hog2=hedgehog(8,.85,2),buck1=buckhorn(7.,1),buck2=buckhorn(5.5,4),creo=creosote(9.,5,.8),brit1=brittle(3.,6),brit2=brittle(2.6,7,True,.8),grey=brittle(3.8,8,False,1.1),dry=drybrush(6.,9,.8),bar1=barrel(3.2,1.2,5,1,.06),aga=agave(4.,26,11,2))
for l in LIB['grey'].get('leafk',[]): l['C']=mix(l['C'],(.60,.66,.58),.5)
print('lib',{k:sum(len(q['F']) for l in o.values() for q in l) for k,o in LIB.items()},round(time.time()-t0),flush=True)
# ---------------------------------------------------------------- stones
GRAY=np.array([.92,.98,1.05])
def boulder(xc,d,hx,hd,top,foot,sd,tris=2600,flat=1.,col=GRAY):
    H=top-foot; o=rock(hx,hd,H*1.10,sd,flat,tris,H,.12)
    for l in o.values():
        for q in l: u=q['P'][:,2]+foot; q['C']=q['C']*col*(1-.0*u[:,None])
    S.add(o,np.eye(3),(xc,d,foot))
def small(x,d,z,sd,col=GRAY,sink=.3): o=rock(z*1.3,z,z*.95,sd%60,tris=90 if z<.3 else 260 if z<.7 else 900); [q.__setitem__('C',q['C']*col*(.85+.3*((sd*.37)%1))) for l in o.values() for q in l]; put(o,x,d,(sd*1.7)%6.28,u=lz(x,d)-z*sink)
for i,(a,b,t) in enumerate(BOULD):
    xc=(a+b+1)/2; hw=(b-a+1)/2; f=min(lz(xc,0),lz(a-.5,0),lz(b+1.5,0))-.4; h=t-f; warm=np.array([1.08,1.0,.90]) if xc<66 else GRAY; boulder(xc,.35,hw+.38+.035*h,hw*.55+1.5,t,f,300+i*3,4600 if hw>1 else 3000,1.,warm); tag(xc,.4,hw+1.4)
# ---- the split red rock: plates lying on one another, all dipping the same way
def uvslab(o,ang,sh=0.):
    for q in o['slab']: P=q['P']; c,s=math.cos(ang),math.sin(ang); al=P[:,0]*c+P[:,2]*s; pe=-P[:,0]*s+P[:,2]*c; q['UV']=np.c_[(al+.25*P[:,1])/9.5+sh,(pe+.42*P[:,1])/9.5+sh*1.7]
def plates(Q,ang,sd,lo,hi,tris,flat=None,k=.035):
    """Q: (center, half length, half depth, half thickness, extra tilt)"""
    r=rnd(sd); M=[rot_y(-(ang+q[4])) for q in Q]
    def f(p):
        d=None; w=.085*smooth_noise(p.reshape(-1,3),sd,.9).reshape(p.shape[:-1])+.045*smooth_noise(p.reshape(-1,3),sd+1,2.6).reshape(p.shape[:-1])
        for q,m in zip(Q,M): l=inv(p,q[0],m); e=rbox(l,(q[1],q[2],q[3]),.06)+w*(1.0+.0*l[...,0]); d=e if d is None else smin(d,e,k)
        if flat is not None:
            for a,b,t in flat: g=np.maximum(np.maximum(a-.25-p[...,0],p[...,0]-b-1.25),np.abs(p[...,1])-1.5); d=np.maximum(d,np.minimum(p[...,2]-t-.02*w-0*g,1e3)*1.0*(g<0)+(g>=0)*-9.)
        return d*.8
    P,N,F=solid(f,lo,hi,.21 if hi[0]-lo[0]<13 else .23,tris); o=Dish(); C=mix((.86,.80,.76),(1.10,1.02,.94),np.clip(.5+.6*nz(P,sd+2,.5),0,1)); var=np.clip(nz(P*[.5,.5,1.4],sd+3,.8)-.15,0,1)[:,None]; C=C*(1-.55*var)+np.array([.36,.27,.24])*.9*var; C*=(1-.35*np.clip(-N[:,2:],0,1)); o.put('slab',P,F,N,C); uvslab(o,ang,sd*.13%1); return o
DIP=.42
for i,(a,b,t) in enumerate(SLAB):
    f=lz((a+b+1)/2,0)-.5 if a>50 else 6.3; xc=(a+b+1)/2; hl=(b-a+1)/2+.30; r=rnd(40+i); Q=[]; z=t; k=0
    while z>f-.6: th=U(r,.42,.75); Q.append((np.array([xc+U(r,-.22,.30)-.0*k,.55+U(r,-.1,.5),z-th]),hl+U(r,-.02,.45)+.10*k,2.05+U(r,0,.5)+.1*k,th+.12,U(r,-.045,.03)-DIP+.0)); z-=2*th-.05; k+=1
    # treads stay nearly level: only the seams and the ends show the dip
    Q=[(c,h,d,th,e) for c,h,d,th,e in Q]; o=plates(Q,DIP,500+i,(xc-hl-1.2,-2.6,f-.8),(xc+hl+1.2,3.6,t+.5),5200,None); S.add(o); tag(xc,.6,hl+1.2)
def crag(cx,cd,cu,w,h,sd,tris=9000,dp=5.):
    r=rnd(sd); Q=[]; n=int(h/1.05)
    for i in range(n):
        v=i/n; z=cu+h*v; ww=w*(1-.62*v**1.5)*U(r,.75,1.05); Q.append((np.array([cx+U(r,-.10,.16)*w+v*w*.28,cd+U(r,-.8,.8)+v*1.6,z]),ww,dp*(1-.45*v)*U(r,.8,1.05),U(r,.5,.95),U(r,-.06,.06)))
    # broken blocks thrown off the face
    for i in range(5): Q.append((np.array([cx+U(r,-.9,.9)*w,cd-dp*.8,cu+U(r,.2,h*.35)]),U(r,1.2,2.6),1.4,U(r,.5,1.),U(r,-.3,.3)))
    return plates(Q,DIP,sd,(cx-w*1.35,cd-dp-2.5,cu-1.5),(cx+w*1.55,cd+dp+2.5,cu+h+w*.55),tris)
for cx,cd,w,h,sd in ((9,17,7.5,10,701),(27,11.5,8.5,12.5,702),(42,15,7,9,703),(-9,20,9,15,704),(55,20,6.5,7,705)): S.add(crag(cx,cd,lz(cx,cd)-1.2,w,h,sd,7600)); tag(cx+1.,cd,w*.85)
print('stone',round(time.time()-t0),flush=True)
# the dam the water comes over, and stones all through the stream
r=rnd(71)
for d,x,t,hx in ((-2.6,121.0,4.4,1.2),(-5.4,120.4,2.4,1.2),(-7.4,119.4,1.0,1.1),(-3.6,118.4,.8,.9),(2.3,121.0,5.0,1.2),(6.4,110.4,4.9,2.0),(5.8,115.9,4.7,1.6),(4.2,117.7,1.0,.85),(4.7,113.6,.9,.8),(6.6,121.9,5.1,2.0),(9.4,108.9,5.6,2.3),(11.2,115,5.2,1.3),(4.0,110.4,1.2,1.1),(4.4,120.6,1.6,1.0)):
    f=max(min(lz(x,d-1.2),lz(x-1.,d),lz(x,d))-.5,t-(5.5 if x==115.9 or t<1.7 else 1.9*hx)); boulder(x,d,hx,hx*.85,t,f,800+int(d*7+x),1500,0.,GRAY*U(r,.82,1.08)); tag(x,d,hx*1.1)
n=0
for i in range(4000):
    if n>=62: break
    x,d=U(r,80,156),U(r,-15.5,12); z=U(r,.55,1.5); s_=ins(x,d)
    if abs(d)<2.3+z or (109<x<122 and d>3) or s_<-.8 or not free(x,d,z*1.1) or (x>143 and x<150 and d>0 and d<8): continue
    b=lz(x,d); lv=float(level(x,d)); tp=min(b+z*1.5,lv+U(r,-.9,.75)) if d>2 else min(b+z*1.4,lv-.5+U(r,-1,.9)*(d<-9)); tp=max(tp,b+.5); o=rock(z*1.25,z,(tp-b)+.5,900+i%25,tris=700); [q.__setitem__('C',q['C']*GRAY*U(r,.78,1.12)) for l in o.values() for q in l]; put(o,x,d,U(r,0,6),u=b-.4); tag(x,d,z*1.1); n+=1
n=0
for i in range(9000):      # cobbles on the bed and along the shore
    if n>=900: break
    x,d=U(r,72,162),U(r,-16,12) if r.uniform()<.7 else U(r,-6,5); s_=ins(x,d); z=abs(r.normal(0,.20))+.09
    if s_<-1.6 or (abs(d)<1.1 and z>.22): continue
    small(x,d,min(z,.62),i,GRAY*np.array([1.,.97,.90]) if s_>0 else GRAY,.35); n+=1
for i in range(700):      # grit and stones of the trail
    x,d=U(r,-10,68),U(r,-13,8); z=abs(r.normal(0,.13))+.06
    if abs(d)<1.1 and z>.13: continue
    small(x,d,min(z,.5),i+50,np.array([1.10,.98,.84]),.3)
for i in range(26):
    x,d=U(r,-6,68),U(r,2.6,9) if r.uniform()<.6 else U(r,-9,-3); z=U(r,.5,1.2)
    if free(x,d,z): small(x,d,z,i+400,np.array([1.08,.98,.87])); tag(x,d,z)
print('stream',round(time.time()-t0),flush=True)
# ---------------------------------------------------------------- logs
for i,(a,b,t) in enumerate(LOG): L=b-a+1.2; R=1.; o=log(L,R,60+i); f=t-2*R; S.add(o,rot_z(.035*(1 if i else -1)),(a-.1,.35,f)); tag((a+b)/2,.5,3.4)
# ---------------------------------------------------------------- the grove
def crown_at(nm,H,x,d,cu,az=0.): b=lz(x,d)-.3; inst(nm,x,d,az,(cu-b)/H,b); tag(x,d,2.4)
HEART={}
def host(nm,H,x,d,cu,az,*lv):
    crown_at(nm,H,x,d,cu,az)
    for l in lv: HEART[l]=(x,d,cu-.2)
host('palmC',9.5,105.6,7.4,8.4,.3,'a1','a2'); host('palmB',16.,99.4,8.6,11.6,.2,'a3'); host('palmB',16.,134.6,8.8,17.3,-.3,'b1','b2'); host('palmD',21.,121.8,10.6,15.2,.1,'b3','b4'); host('palmB',16.,155.4,7.6,14.,.5,'c1','c2')
vx=VINE[0]+.5; b=lz(vx,3.9)-.3; inst('palmA',vx+.1,3.95,.4,(23.-b)/26.,b); tag(vx,3.9,3.4)      # the one he climbs
for x,d,nm,k,az in ((67,9.5,'palmC',1.05,.2),(75.8,9.,'palmD',.66,-.2),(62.,15.5,'palmB',.9,.1),(83.6,12.5,'palmB',.72,.4),(90.6,16.5,'palmA',.80,-.3),(113.5,16.5,'palmD',.90,.2),(128.4,14.5,'palmB',.78,.1),(142.4,16.4,'palmD',.74,.3),(164.8,9.4,'palmD',.62,-.2),(172.2,8.8,'palmC',1.05,.5),(180.4,9.6,'palmB',.80,.1),(188.5,10.6,'palmA',.72,.4)): inst(nm,x,d,az,k,lz(x,d)-.25); tag(x,d,3.0)
r=rnd(90); n=0
for i in range(5000):
    if n>=13: break
    x=U(r,56,222); d=U(r,20,42); 
    if any(math.hypot(x-a,(d-b))<7.5 for a,b,c in PLC if c>2) or ins(x,d)>.5 or x<60+(d-15)*.5: continue
    inst(('farA','farB','farD')[int(r.integers(3))],x,d,U(r,-.6,.6),U(r,.62,1.0)); tag(x,d,3.0); n+=1
for x,d,nm,k in ((69.8,3.6,'young2',1.),(83.0,5.0,'young1',.9),(91.5,6.2,'young1',1.05),(110.0,8.6,'young2',1.1),(125.0,6.8,'young1',.85),(129.9,4.0,'young2',.95),(136.7,5.4,'young1',.8),(151.2,9.6,'young1',1.),(159.0,4.4,'young2',1.),(166.2,4.2,'young1',.85),(178.6,3.9,'young2',1.),(187,4.6,'young1',.9)): inst(nm,x,d,(x*1.7)%6.28,k,lz(x,d)-.1); tag(x,d,1.2)
for k,(c0,c1,u,dr) in LV.items(): o=shelf(c0,c1,u,dr,sum(map(ord,k)),HEART[k]); PIECE[k]=o; h=HEART[k]; MK['leaves'].append(dict(nm=k,c0=c0,c1=c1,row=GR-u,piv=[h[0],h[1],h[2]]))
print('grove',len(INST),round(time.time()-t0),flush=True)
# ---------------------------------------------------------------- what grows on the dry side
def scatter(nms,n,rx,rd,w,sd,ks=(.8,1.2),ok=lambda x,d:True,rec=.7):
    r=rnd(sd); c=0
    for i in range(2500):
        if c>=n: break
        x,d=U(r,*rx),U(r,*rd); k=U(r,*ks)
        if not free(x,d,w*k*rec) or abs(d)<1.5+w*k*.8 or not ok(x,d): continue
        nm=nms[int(r.integers(len(nms)))]; inst(nm,x,d,U(r,0,6.28) if nm[:3] not in('hog','bar') else U(r,-.5,.5),k); tag(x,d,w*k*rec); c+=1
    return c
for x,d,nm,k in ((5.6,3.6,'hog1',1.15),(11.4,3.4,'buck1',1.),(20.5,4.0,'hog2',1.2),(34.6,3.9,'hog1',1.),(46.5,3.9,'buck1',.95),(52.5,3.5,'hog1',1.1),(39.5,4.4,'buck2',1.),(56.5,4.2,'bar1',1.),(1.6,4.6,'bar1',1.1),(23.,3.2,'brit1',.9),(49.6,3.3,'brit2',1.)): inst(nm,x,d,U(r,-.5,.5),k); tag(x,d,1.6)
dry=lambda x,d:x<63
print('dry',scatter(['hog1','hog2'],6,(-8,60),(4,11),2.,21,ok=dry),scatter(['buck1','buck2'],9,(-10,62),(4,13),2.,22,(.8,1.25),dry),scatter(['creo'],5,(-10,66),(6,14),3.,23,(.6,.95),dry),scatter(['dry'],5,(-10,62),(5,13),2.6,24,(.6,1.),dry),scatter(['bar1','aga'],7,(-8,60),(3.2,11),1.8,25,(.6,1.1),dry),scatter(['brit1','brit2'],22,(-8,70),(2.8,12),1.5,26,(.7,1.2)),scatter(['brit2'],6,(-4,66),(-8,-3.8),1.2,27,(.4,.6)))
print('grey',scatter(['grey'],16,(66,186),(3.2,14),1.7,28,(.7,1.15),lambda x,d:ins(x,d)<-.6),scatter(['grey'],4,(154,186),(-9,-5),1.4,29,(.4,.55),lambda x,d:ins(x,d)<-1.))
r=rnd(33); n=0
for i in range(6000):      # gold bunches on the trail, green ones and rush by the water
    if n>=520: break
    x=U(r,-10,W+8); d=U(r,1.6,13) if r.uniform()<.72 else U(r,-10,-1.8); s_=ins(x,d); near=np.clip(1-abs(s_+.5)/2.2,0,1)
    if s_>.45 or not free(x,d,.05) or (x>66 and r.uniform()>.16+near*.9): continue
    f=d>0; h=U(r,.8,2.1) if f else U(r,.35,.75)
    if x<64: o=grass(h,3000+i,int(U(r,14,26)),((.52,.42,.20),(.92,.78,.46)),.55)
    elif near>.35 and r.uniform()<.25: o=rush(h*1.3,3000+i,26,((.42,.18,.08),(.74,.40,.18)))
    else: o=rush(h*(1.25 if near>.3 else .8),3000+i,int(U(r,16,32)))
    put(o,x,d,U(r,0,6)); n+=1
n=0; r=rnd(44)
for i in range(3000):      # fallen leaves of the palms
    if n>=52: break
    x=U(r,64,190); d=U(r,1.9,12) if r.uniform()<.6 else U(r,-10,-2.6); s_=ins(x,d)
    if s_>-.2 or not free(x,d,.4): continue
    litter(S,x,d,lz(x,d),600+i,U(r,1.8,3.2)); n+=1
P=[]
for i in range(900):
    x=U(r,62,190); d=U(r,-11,10); s_=ins(x,d)
    if (s_>-.1) or not free(x,d,-.2): continue
    P.append([x,d,lz(x,d)])
cotton(S,P,5)
Q=[]
for i in range(60): x=U(r,85,150); d=U(r,-14,7); (ins(x,d)>.5 and free(x,d,.3) and abs(x-121)>4 and abs(d)>1.2) and Q.append([x,d,float(wl(x))-.02])
cotton(S,Q,6)      # and afloat
print('small',round(time.time()-t0),flush=True)
# ---- far palms: pictures
r=rnd(55)
for i in range(4000):
    if len(CARD)>=84: break
    d=44+95*U(r,0,1)**1.3; x=U(r,50-d*.2,235+d*.8); c=int(r.integers(4)); k=U(r,.55,.95)
    if any(math.hypot(x-a,(d-b)*1.4)<6.5+d*.03 for a,b,_,_,_ in CARD) or x<62+(d-36)*.25: continue
    CARD.append((x,d,c,k,bool(r.integers(2))))
# ---- the water: two sheets, and the fall between them
def watersheet(x0,x1,lv,st=.45):
    xs=np.arange(x0,x1+st,st); ds=np.arange(-17,18.5,st); X,D=np.meshgrid(xs,ds,indexing='ij'); s_=inside(X,D); h=land(X,D); dep=lv-h; dep=np.where(level(X,D)==lv,dep,-9); keep=(dep>-.35)&(s_>-2.5); n=len(ds); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); ok=(keep.ravel()[a]|keep.ravel()[a+1]|keep.ravel()[a+n]|keep.ravel()[a+n+1]); a=a[ok]; F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); 
    fall=np.exp(-((D-4.5)/1.15)**2)*ss(110.8,112.6,X)*(1-ss(119.4,121.,X)) if lv<1 else np.exp(-((D-6.6)/.8)**2)*ss(111,112.6,X)*(1-ss(119.6,121,X))
    V=np.stack([X,D,np.full_like(X,lv)],-1).reshape(-1,3); u,inv_=np.unique(F,return_inverse=True); C=np.c_[np.clip(dep/8,0,1).ravel(),np.clip(fall,0,1).ravel(),np.zeros(X.size)]; return dict(P=V[u],F=inv_.reshape(-1,3),N=np.tile([0,0,1.],(len(u),1)),C=C[u],raw=1)
PIECE['water0']={'water':[watersheet(60,121.6,0.)]}; PIECE['water1']={'water':[watersheet(109.8,172,4.)]}
def fall(x0,x1,sd):      # over the lip, down the face, toward us
    def f(u,v): t=v; d=7.2-2.6*t-.35*np.sin(np.clip(t*1.3,0,1)*math.pi); z=3.98-4.1*np.clip((t-.20)/.80,0,1)**1.45; x=x0+(x1-x0)*u+.35*(u-.5)*t+.12*np.sin(v*8+sd); return np.stack([x,d+.16*np.sin(u*9+sd)*t,z+.10*np.sin(u*14+sd*2)*t*(1-t)*3],-1)
    p=sheet(f,18,16); q=dict(P=p.V,F=p.F,N=smooth_normals(p.V,p.F),C=np.c_[p.u,p.v,0*p.u],raw=1); fn=np.cross(p.V[p.F[0,1]]-p.V[p.F[0,0]],p.V[p.F[0,2]]-p.V[p.F[0,0]]); q['F']=q['F'] if fn[2]>0 else q['F'][:,::-1]; q['N']=np.where(q['N'][:,2:]<0,-q['N'],q['N']); return q
PIECE['fall']={'fall':[fall(111.9,115.3,1),fall(116.5,120.3,2)]}
fi=pupfish(1); PIECE['fish']=Dish(); PIECE['fish'].add(fi,np.eye(3),(-30,0,-20))
# the ants' sand and its crumbs, as in Desert
import re as _re; src=open('/home/claude/super-fungo/tools/cactus/scene.py').read(); a=src.index('def heap('); b=src.index("pickle.dump(",a); LEAF=PIECE; ns=globals(); exec(src[a:b],ns)
pickle.dump(dict(S={m:l for m,l in S.items()},LIB=LIB,INST=INST,PIECE=PIECE,CARD=CARD),open('/home/claude/work/po/scene.pkl','wb')); json.dump(MK,open('/home/claude/work/po/marks.json','w')); tt=0
for m,l in S.items(): n=sum(len(q['F']) for q in l); tt+=n; print(m,n,end='; ')
lt={k:sum(len(q['F']) for l in o.values() for q in l) for k,o in LIB.items()}; print('\nset',tt,'lib',sum(lt.values()),'drawn',sum(lt[i['nm']] for i in INST),'inst',len(INST),'cards',len(CARD),round(time.time()-t0))
