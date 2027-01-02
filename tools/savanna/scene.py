"""the savanna laid out. python3.13 scene.py -> sav/scene.pkl + marks.json"""
import sys,json,pickle,time; sys.argv=['x']; from flora_sv import *; from plan import *; from plan import BOULD,LOG,THORN; t0=time.time()
S=Dish(); LIB={}; INST=[]; PIECE={}; CARD=[]; MK={}; PLC=[]
lz=lambda x,d:float(land(np.array([x]),np.array([d]))[0]); ins=lambda x,d:float(inside(np.array([x]),np.array([d]))[0])
def put(o,x,d,az=0.,k=1.,u=None): S.add(o,rot_z(az),(x,d,lz(x,d) if u is None else u),k)
def inst(nm,x,d,az=0.,k=1.,u=None): INST.append(dict(nm=nm,p=[x,d,lz(x,d) if u is None else u],az=az,k=k))
WARM=np.array([1.10,.99,.88])
def boulder(xc,d,hx,hd,top,foot,sd,tris=2600,col=WARM):
    H=top-foot; o=rock(hx,hd,H*1.10,sd,1.,tris,H,.10)
    for l in o.values():
        for q in l: u=q['P'][:,2]; q['C']=q['C']*col*(1-.22*np.exp(-np.clip(u,0,None)/1.2))[:,None]
    S.add(o,np.eye(3),(xc,d,foot))
def granite(a,b,t,f,sd,d0=-2.1,d1=3.,tris=6000):
    """a block of the kopje: weathered granite split along level joints. Its top and its sides are where he stands and where he bumps, exactly"""
    r=rnd(sd); H=t-f; L=[]; z=t; k=0
    while z>f+.2: th=min(U(r,1.7,3.1) if H>4 else H,z-f); th=z-f if z-f-th<1. else th; L.append((z-th/2,th/2,U(r,-.25,.35),U(r,-.3,.3),k)); z-=th; k+=1
    x0,x1=a-.06,b+1.06; xc=(x0+x1)/2; hw=(x1-x0)/2
    def g(p):
        Q=p.reshape(-1,3); n1=smooth_noise(Q,sd,.55).reshape(p.shape[:-1]); n2=smooth_noise(Q,sd+1,1.7).reshape(p.shape[:-1]); n3=smooth_noise(Q,sd+2,4.5).reshape(p.shape[:-1]); d=None; near=np.exp(-(np.clip(np.abs(p[...,1])-1.,0,9)/.9)**2)
        for zc,h,df,db,k in L:
            q=p-np.array([xc,(d0+df+d1+db)/2,zc]); e=rbox(q,(hw+.02*k,(d1+db-d0-df)/2,h+.02),min(.34,h*.5)); d=e if d is None else smin(d,e,.10)
        d=d+.05*n3+(.16*n1+.09*n2)*(1-.72*near)
        top=p[...,2]-t-.05*n2*(1-near); return smax(d,top,.16)*.85
    P,N,F=solid(g,(x0-.6,d0-.9,f-.2),(x1+.6,d1+.9,t+.4),.20 if H*hw<30 else .25,tris); C=mix((.60,.52,.43),(.82,.72,.59),np.clip(.5+.6*nz(P,sd+7,.9),0,1)); C=mix(C,(.56,.40,.27),np.clip(nz(P,sd+8,1.3)-.2,0,1)*.75); C=mix(C,(.34,.30,.27),np.clip(nz(P*[1,1,.25],sd+9,2.4)-.45,0,1)[...]*1.1*np.clip(1-N[:,2],0,1)); C=mix(C,(.50,.53,.33),np.clip(nz(P,sd+10,3.2)-.62,0,1)*1.3*np.clip(N[:,2],0,1)); C=C*(1-.25*np.exp(-np.clip(P[:,2]-f-.4,0,None)/1.1))[:,None]; S.put('rock',P,F,N,C)
for i,(a,b,t) in enumerate(BOULD):
    xc=(a+b+1)/2; hw=(b-a+1)/2; f=min(lz(xc,0),lz(a-.5,0),lz(b+1.5,0))-.7; bb=b+1 if i+1<len(BOULD) and BOULD[i+1][0]==b+1 and BOULD[i+1][2]>t else b; granite(a if not(i and BOULD[i-1][1]>=a) else a,bb,t,f,300+i*3,-1.9-(i%3)*.25,(1.2 if a==182 else 3.+(i%2)*.7),int(3200+(t-f)*hw*90)); PLC.append((xc,hw+1.5,0))
# the kopje: granite heaped up round the last climb and standing about on the plain
r=rnd(5)
def kopje(cx,cd,w,h,n,sd):
    r=rnd(sd)
    for i in range(n): k=i/max(1,n-1); x=cx+U(r,-1,1)*w*(1-.6*k); d=cd+U(r,-.5,.7)*w*.6*(1-.5*k); hx=w*U(r,.28,.5)*(1-.35*k); b=lz(x,d)+h*k*.72-.8; boulder(x,d,hx,hx*U(r,.8,1.1),b+hx*U(r,1.,1.5),b,sd*7+i,1500,WARM*U(r,.86,1.08))
for c in ((333,12,7,13,8,1),(346,11,7,10,6,2),(20,13,5,7,6,3),(90,12.5,5,9,6,4),(150,24,8,11,7,5),(322,46,11,14,7,6),(60,40,10,13,7,7),(300,36,9,11,6,8)): kopje(*c); PLC.append((c[0],c[2]*1.2,c[1]))
for i in range(170):
    x,d=U(r,-8,W+6),U(r,2.,15) if r.uniform()<.6 else U(r,-8,-2); z=abs(r.normal(0,.28))+.12
    if ins(x,d)>-1 and ins(x,d)<2: z=z*1.3
    o=rock(z*1.3,z,z*.95,i%40,tris=120 if z<.4 else 400); [q.__setitem__('C',q['C']*WARM*U(r,.75,1.1)) for l in o.values() for q in l]; put(o,x,d,U(r,0,6),u=lz(x,d)-z*.3)
for i in range(60):      # wet stones along the river
    x,d=U(r,183,268),U(r,-9,22); z=U(r,.3,1.1); s=ins(x,d)
    if s<-1 or s>4 or abs(d)<2.5: continue
    o=rock(z*1.3,z,z*1.1,i%40,tris=420); [q.__setitem__('C',q['C']*WARM*U(r,.7,1.0)) for l in o.values() for q in l]; put(o,x,d,U(r,0,6),u=lz(x,d)-z*.35)
# the acacia that fell across the trail
for a,b,t in LOG:
    o=Dish(); L=b-a+1; P=np.c_[np.linspace(-.12,L+.12,9),.12*np.sin(np.arange(9)*1.3)+.3,1.02+.05*np.sin(np.arange(9))]; k_=np.linspace(0,1,9); P=spl(P,16); q_=np.linspace(0,1,16); s_=tube(P,1.02*np.interp(q_,[0,.02,.05,.2,.9,.98,1],[.80,.95,1.,1.,1.,.95,.78]),22,lambda a:1+.035*np.sin(a*5+1)+.03*np.sin(a*9)); o.put('barkh',s_.V+nrm(s_.V-np.c_[s_.V[:,0],np.interp(s_.V[:,0],P[:,0],P[:,1]),np.interp(s_.V[:,0],P[:,0],P[:,2])]+1e-6)*(.05*nz(s_.V*[.4,1.6,1.6],7,1.6))[:,None],s_.F,None,mix((.26,.20,.155),(.56,.46,.37),np.clip(.5+.8*nz(s_.V*[.22,2.2,2.2],3,1.8)+.35*nz(s_.V*[.3,5,5],5,1.8),0,1))); rr=rnd(3)
    for k in range(4): s=-1 if k%2 else 1; x=1.2+k*1.5; limb(o,spl([[x,.3,1.],[x+1.,.4+s*1.3,1.3+.3*k],[x+2.2,.5+s*2.6,1.9+.5*(k%3)]],6),.34,.14,8,k)
    S.add(o,rot_z(.02),(a,0,t-2.02))
for i,(a,b) in enumerate(THORN):
    for k in range(3): put(thorn(U(r,3.6,4.8),40+i*5+k),(a+b+1)/2+(k-1)*1.25,U(r,-.7,.9),U(r,-.5,.5)+(3.1 if k%2 else 0),1.,lz((a+b)/2,0)-.05)
print('stone',round(time.time()-t0),flush=True)
# ---------------------------------------------------------------- grass: patches of tussocks, each patch used many times
def patch(w,dp,n,sd,hs,ncol,heads,blades=46,seg=4,ww=.062):
    r=rnd(sd); o=Dish(); pts=[]
    for i in range(400):
        if len(pts)>=n: break
        x,d=U(r,-w/2,w/2),U(r,-dp/2,dp/2)
        if all(math.hypot(x-a,d-b)>.55 for a,b in pts): pts.append((x,d))
    for i,(x,d) in enumerate(pts): h=U(r,*hs); c=ncol[int(r.integers(len(ncol)))]; o.add(tuft(h,int(blades*U(r,.7,1.1)),sd*50+i,c,U(r,.34,.55),ww*(.8+.05*h),.45,heads if r.uniform()<.6 else 0,seg),rot_z(U(r,0,6.28)),(x,d,0))
    J=o.join(); return {'grass':[dict(P=J['grass'][0],N=J['grass'][1],C=J['grass'][2],F=J['grass'][3])]}
PALE=((.40,.36,.15),(1.02,.88,.54)); DRYG=((.36,.33,.12),(.92,.76,.40)); SAGE=((.26,.32,.10),(.74,.70,.34))
for i in range(4): LIB['tall%d'%i]=patch(5.6,2.6,11,100+i,(4.2,7.2),[PALE,DRYG,DRYG,SAGE],5)
for i in range(4): LIB['mid%d'%i]=patch(5.6,2.4,12,120+i,(2.2,4.0),[PALE,DRYG,SAGE,PALE],3,40)
for i in range(3): LIB['low%d'%i]=patch(5.0,2.0,11,140+i,(.8,1.7),[DRYG,SAGE,GRN,PALE],0,30,4,.07)
for i in range(3): LIB['reed%d'%i]=patch(4.4,1.8,8,160+i,(3.0,5.6),[GRN,SAGE,GRN],2,44,4,.07)
LEAFC=None
for i,(H_,W_,s_) in enumerate(((24,15,1),(20,17,5),(27,16,9),(21,14,22))):
    a_=acacia(H_,W_,s_,4300)
    for q in a_['leafk']: c=q['P'].reshape(-1,4,3).mean(1,keepdims=True); q['P']=((q['P'].reshape(-1,4,3)-c)*1.75+c).reshape(-1,3)
    LIB['aca%d'%i]=a_
def blocked(x,d,w): return any(abs(x-a)<w+b and abs(d-c)<(3.2 if c==0 else b*.8) for a,b,c in PLC)
def row(nms,d,step,x0=-10,x1=W+8,jd=.7,js=.6,ks=(.85,1.15),skip=.0,sh=(-1.6,)):
    x=x0
    while x<x1:
        X=x+U(r,-js,js); D=d+U(r,-jd,jd); x+=step*U(r,.85,1.15)
        if ins(X,D)>-2.2 or r.uniform()<skip or (D<9 and blocked(X,D,1.5)) or (D<.4 and 255<X<270): continue
        inst(nms[int(r.integers(len(nms)))],X,D,U(r,-.25,.25)+(3.14 if r.uniform()<.5 else 0),U(r,*ks),lz(X,D)-.08)
T_=['tall0','tall1','tall2','tall3']; M_=['mid0','mid1','mid2','mid3']; L_=['low0','low1','low2']; R_=['reed0','reed1','reed2']
row(L_,2.9,5.2,jd=.4,ks=(.7,1.1),skip=.25); row(M_,4.9,5.0,skip=.12); row(T_+M_[:1],7.6,5.0); row(T_,10.8,5.2,ks=(.95,1.25)); row(T_,14.6,5.6,ks=(1.,1.3)); row(T_,19.4,6.2,ks=(1.05,1.35)); row(L_,-2.9,5.8,jd=.4,ks=(.5,.8),skip=.3); row(L_,-5.2,5.2,ks=(.7,1.0)); row(L_,-8.,5.,ks=(.9,1.2))
for d in np.arange(-10,22,1.9):      # green along the water
    for side in (0,1):
        xs=np.linspace(180,190,60) if side==0 else np.linspace(262,285,90); s=np.array([ins(x,d) for x in xs]); j=int(np.argmin(abs(s+.7)))
        if abs(d)>2.6 and r.uniform()<.85: inst(R_[int(r.integers(3))] if d>2 else L_[int(r.integers(3))],xs[j],d,U(r,0,6),U(r,.75,1.1) if d>2 else .8,lz(xs[j],d)-.1)
for d in np.arange(22,64,2.3):      # and along the far shores, where they turn away
    for s0,s1 in ((180,290),(240,380)):
        xs=np.linspace(s0,s1,900); s=np.array(inside(xs,np.full(900,d))); k=np.flatnonzero((s[:-1]<-1.)&(s[1:]>=-1.)) if s0==180 else np.flatnonzero((s[:-1]>=-1.)&(s[1:]<-1.))
        if len(k): inst(('tall%d'%r.integers(4)) if r.uniform()<.6 else R_[int(r.integers(3))],xs[k[0]]+(-1.2 if s0==180 else 1.2),d,U(r,-.3,.3),U(r,.9,1.3),lz(xs[k[0]],d)-.2)
# ---------------------------------------------------------------- far things: pictures. (x, d, cell, scale, flip)
r=rnd(55)
for i in range(4000):
    if len(CARD)>=60: break
    d=24+150*U(r,0,1)**1.5; x=U(r,-60-d*.6,W+60+d*.6); k=U(r,.75,1.15)
    if ins(x,d)>-7 or any(math.hypot(x-a,(d-b)*1.2)<15+d*.05 for a,b,_,_,_ in CARD) : continue
    if d<58: inst('aca%d'%int(r.integers(4)),x,d,U(r,0,6.28),k*.92,lz(x,d)-.3)
    CARD.append((x,d,int(r.integers(4)),k,bool(r.integers(2))))
# the far bank, all the way round the bend: reeds at the waterline, tall gold grass standing on its lip
for X in np.arange(168,345,2.3):
    q=[ins(X,D) for D in np.arange(4,40,.4)]; up=[4+.4*i for i in range(1,len(q)) if q[i-1]>-.1>=q[i]] 
    if not up: continue
    D=up[-1]
    for off,nm,k in((.15,R_,1.0),(1.3,M_,1.1),(2.6,T_,1.05)):
        x_,d_=X+U(r,-.7,.7),D+off+U(r,-.3,.3); inst(nm[int(r.integers(len(nm)))],x_,d_,U(r,-.25,.25),k*U(r,.85,1.15),lz(x_,d_)-.1)
CARD=[c for c in CARD if c[1]>=58]
STRIP=[(d,k) for d,k in ((23.5,1.),(28,1.05),(34,1.1),(42,1.2),(53,1.3),(68,1.5),(90,1.8),(120,2.2))]
def watersheet(st=.6):
    xs=np.arange(168,420,st); ds=np.r_[np.arange(-17,24,st),np.arange(24,96,3.)]; X,D=np.meshgrid(xs,ds,indexing='ij'); h=land(X,D); dep=WL-h; s_=inside(X,D); keep=(dep>-.35)&(s_>-2.5); n=len(ds); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); k=keep.ravel(); a=a[k[a]|k[a+1]|k[a+n]|k[a+n+1]]; F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); V=np.stack([X,D,np.full_like(X,WL)],-1).reshape(-1,3); u,iv=np.unique(F,return_inverse=True); return dict(P=V[u],F=iv.reshape(-1,3),N=np.tile([0,0,1.],(len(u),1)),C=np.c_[np.clip(dep/8,0,1).ravel(),0*X.ravel(),0*X.ravel()][u],raw=1)
PIECE['water0']={'water':[watersheet()]}
pickle.dump(dict(S={m:l for m,l in S.items()},LIB=LIB,INST=INST,PIECE=PIECE,CARD=CARD,STRIP=STRIP),open('/home/claude/work/sav/scene.pkl','wb')); json.dump(MK,open('/home/claude/work/sav/marks.json','w'))
lt={k:sum(len(q['F']) for l in o.values() for q in l) for k,o in LIB.items()}; print('set',{m:sum(len(q['F']) for q in l) for m,l in S.items()},'lib',lt,'inst',len(INST),'drawn',sum(lt[i['nm']] for i in INST),'cards',len(CARD),round(time.time()-t0))
