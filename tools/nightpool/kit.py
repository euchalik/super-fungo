"""the things in his yard, modeled from his photos. Each stands on z=0. Colors are plain (the light is traced after)."""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import *; import bpy,bmesh
def arr(o,mod=True):      # a Blender object -> arrays, corners split at hard edges
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); nl=len(m.loops); vi=np.zeros(nl,int); m.loops.foreach_get('vertex_index',vi); N=np.zeros(nl*3); m.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); P=np.zeros(len(m.vertices)*3); m.vertices.foreach_get('co',P); P=P.reshape(-1,3); T=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('loops',T); K=np.c_[vi,np.round(N*50).astype(int)]; u,ix,iv=np.unique(K,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); return P[vi[ix]],iv[T].reshape(-1,3),N[ix]
def bpyobj(V,F,bev=0.,seg=2,sub=0,smooth=True,ang=40):
    me=bpy.data.meshes.new('q'); me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); me.update(); o=bpy.data.objects.new('q',me); bpy.context.scene.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(30); m.harden_normals=True
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=sub
    for p in me.polygons: p.use_smooth=True
    try: me.set_sharp_from_angle(angle=math.radians(ang))
    except Exception: pass
    bpy.context.view_layer.update(); r=arr(o); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r
def put3(o,m,r,c,M=np.eye(3),t=(0,0,0)): P,F,N=r; o.put(m,P@np.asarray(M).T+np.array(t,float),F,N@np.asarray(M).T,c)
def bx(o,m,c,h,col,bev=.06,M=np.eye(3),seg=2):      # a real block: its edges eased
    a,b,e=h; V=[(i*a,j*b,k*e) for i in(-1,1) for j in(-1,1) for k in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; put3(o,m,bpyobj(V,F,min(bev,min(h)*.9),seg),col,M,c)
def extr(o,m,prof,d0,d1,col,bev=.08,seg=2):      # a side profile (x,z) carried from d0 to d1
    n=len(prof); V=[(x,d0,z) for x,z in prof]+[(x,d1,z) for x,z in prof]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; put3(o,m,bpyobj(V,F,bev,seg),col)
def sweep(o,m,path,hw,th,col,nsec=28,p=4.,puff=None,uvk=None,wr=0.,sd=0):
    """a cushion: a rounded flat section carried along a side path (x,z); ends rounded shut"""
    S=res(np.c_[path[:,0],0*path[:,0],path[:,1]],len(path)); n=len(S); T=nrm(np.gradient(S,axis=0)); N=np.c_[-T[:,2],0*T[:,0],T[:,0]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; L=s[-1]; a=np.linspace(0,TAU,nsec,endpoint=False); ca,sa=np.cos(a),np.sin(a); sq=lambda c,q:np.sign(c)*np.abs(c)**(2/q); V=[]
    for i in range(n): e=min(s[i],L-s[i]); k=min(1,math.sqrt(max(0,1-(1-min(1,e/(th*.9)))**2))+.02); w=hw-(1-k)*th*.7; h=th*k*(puff(s[i]/L) if puff else 1); V.append(S[i]+np.outer(sq(ca,p),[0,w,0])+np.outer(sq(sa,2.6),N[i]*h))
    V=np.array(V); q=V.reshape(-1,3)
    if wr: q=q+np.repeat(N,nsec,0)*(wr*smooth_noise(q,sd,.55)+wr*.5*smooth_noise(q,sd+1,1.6))[:,None]*np.clip(np.tile(sa,n),0,1)[:,None]
    F=[]; 
    for i in range(n-1):
        for k in range(nsec): A,B=i*nsec+k,i*nsec+(k+1)%nsec; F+=[[A,B+nsec,B],[A,A+nsec,B+nsec]]
    for e,fl in((0,0),(n-1,1)):
        for k in range(1,nsec-1): f=[e*nsec,e*nsec+k,e*nsec+k+1]; F.append(f if fl==0 else f[::-1])
    F=np.array(F); fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); cen=np.repeat(S,nsec,0); 
    if (fn*(q[F].mean(1)-cen[F].mean(1))).sum()<0: F=F[:,::-1]
    Q=dict(P=q,F=F,N=smooth_normals(q,F),C=np.tile(np.asarray(col,float),(len(q),1))); Q['UV']=np.stack([np.repeat(s,nsec),np.tile(ca*hw,n)],-1); o.setdefault(m,[]).append(Q); return S,N,s
WICK=(.30,.25,.22); GREEN_=(.60,.70,.16); BRONZE=(.16,.13,.12)
def chaise():      # foot at x=0, head at x=25; seat 4, head 11
    o=Dish(); w=4.0
    extr(o,'wicker',[(.9,.15),(20.5,.15),(20.5,2.9),(.9,2.9)],-w+.25,w-.25,WICK,.28,3); bx(o,'dark',(10.5,0,.1),(9.4,w-.6,.12),(.10,.09,.09),.04)
    extr(o,'wicker',[(14.9,2.5),(25.2,9.75),(24.8,10.35),(14.5,3.1)],-w+.2,w-.2,WICK,.14,2)
    for sg in(-1,1): bx(o,'wicker',(19.3,sg*(w-.9),4.2),(.28,.24,1.75),WICK,.08,rot_y(.10))      # what props the back up
    t=np.linspace(0,1,60); P=spl(np.array([[-.55,2.05,0],[-.45,2.95,0],[.9,3.42,0],[5,3.46,0],[10,3.46,0],[14.2,3.50,0],[17.2,5.25,0],[21,8.1,0],[24.6,10.72,0]])[:,[0,1]],60) if 0 else None
    k=np.array([[-.62,1.75],[-.66,2.35],[-.50,2.92],[-.02,3.32],[.8,3.46],[2.4,3.48],[6,3.47],[11,3.46],[13.6,3.50],[15.2,4.10],[18.5,6.35],[22,8.85],[24.9,10.85]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(k,axis=0).T))]; from scipy.interpolate import PchipInterpolator as PI; u=np.linspace(0,s[-1],400); k=np.c_[PI(s,k[:,0])(u),PI(s,k[:,1])(u)]
    for _ in range(60): k[1:-1]=(k[:-2]+k[1:-1]*2+k[2:])/4
    path=res(np.c_[k[:,0],0*k[:,0],k[:,1]],130)[:,[0,2]]
    S,N,L=sweep(o,'green',path,w-.15,.52,GREEN_,34,6.,lambda t:1-.07*math.exp(-((t-.30)/.012)**2)-.07*math.exp(-((t-.78)/.012)**2),None,.035,3)
    for h in(-.40,.40):      # one cord, round the whole edge
        a=S[4:-4]+N[4:-4]*h*.94; e0=a[0]; e1=a[-1]; T0=nrm(S[0]-S[6])*.22; T1=nrm(S[-1]-S[-7])*.22; b=w-.25; y=lambda q,v:q+np.array([0,v,0]); C=np.vstack([y(a,b),y(e1+T1,b-.35),y(e1+T1,0),y(e1+T1,-b+.35),y(a[::-1],-b),y(e0+T0,-b+.35),y(e0+T0,0),y(e0+T0,b-.35),y(a[:1],b)]); C=res(C,190); C[1:-1]=(C[:-2]+C[1:-1]+C[2:])/3; tb=tube(C,.065,6,None,False); o.put('green',tb.V,tb.F,None,tuple(c*.80 for c in GREEN_))
    for x in(1.6,19.6):
        for sg in(-1,1): bx(o,'dark',(x,sg*(w-.8),.08),(.35,.35,.1),(.06,.06,.06),.03)
    return o
def strap(o,m,P,W,w,th,col):      # a flat woven strap along P, its width along W
    P=np.asarray(P,float); W=nrm(np.broadcast_to(W,P.shape)); T=nrm(np.gradient(P,axis=0)); N=nrm(np.cross(T,W)); V=np.stack([P-W*w-N*th*.3,P-W*w*.55+N*th,P+W*w*.55+N*th,P+W*w-N*th*.3,P+W*w*.55-N*th,P-W*w*.55-N*th],1); n=len(P); F=[]
    for i in range(n-1):
        for k in range(6): a,b=i*6+k,i*6+(k+1)%6; F+=[[a,b,b+6],[a,b+6,a+6]]
    V=V.reshape(-1,3); F=np.array(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); 
    if (fn*(V[F].mean(1)-np.repeat(P,6,0)[F].mean(1))).sum()<0: F=F[:,::-1]
    o.put(m,V,F,None,col)
def weave(o,f,nu,nv,w,col,th=.05,amp=.07,k=3):      # straps over and under one another on the surface f(u,v)
    eps=1e-3; nn=lambda u,v:nrm(np.cross(f(u+eps,v)-f(u-eps,v),f(u,v+eps)-f(u,v-eps)))
    for i in range(nu):
        u=(i+.5)/nu; v=np.linspace(0,1,nv*k+1); U_=np.full_like(v,u); p=f(U_,v); n=nn(U_,v); p=p+n*(amp*np.cos(v*nv*math.pi)*(1 if i%2 else -1))[:,None]; strap(o,'wicker',p,f(U_+eps,v)-f(U_-eps,v),w,th,tuple(c*(.9+.2*((i*7)%3)/2) for c in col))
    for j in range(nv):
        v=(j+.5)/nv; u=np.linspace(0,1,nu*k+1); V_=np.full_like(u,v); p=f(u,V_); n=nn(u,V_); p=p-n*(amp*np.cos(u*nu*math.pi)*(1 if j%2 else -1))[:,None]; strap(o,'wicker',p,f(u,V_+eps)-f(u,V_-eps),w,th,tuple(c*(.9+.2*((j*5)%3)/2) for c in col))
def bar(o,P,r,col=BRONZE,m='dark',sq=.5):      # a frame member: one bent piece, softly square
    Q=res(spl(np.asarray(P,float),40) if len(P)>2 else np.asarray(P,float),max(10,int(len(P)*6))); t=tube(Q,r,10,lambda a:1/(np.abs(np.cos(a))**5+np.abs(np.sin(a))**5)**(1/5.)*.94); o.put(m,t.V,t.F,None,col)
def chair(set_=0.):      # (set_: how far back the arms' front posts stand) side on, looking right: seat 3, back 9.4; x 0..8
    o=Dish(); w=3.7
    for sg in(-1,1):
        d=sg*w; bar(o,[(7.6,d,0),(7.35,d,2.4),(7.3,d,2.7)] if set_ else [(7.6,d,0),(7.35,d,2.4),(7.2,d,5.55)],.27); (bar(o,[(7.3-set_,d,2.5),(7.25-set_,d,5.5)],.25) if set_ else 0); bar(o,[(-.5,d,0),(.35,d,1.9),(1.1,d,2.7),(.9,d,4.2),(.1,d,7.),(-1.0,d,9.5)],.27); bar(o,[(7.5-set_,d,5.7),(5.-set_*.6,d,5.85),(2.,d,5.6),(.55,d,5.35)],.30); bar(o,[(.9,d,2.5),(4,d,2.35),(7.3,d,2.55)],.24)
    for x,z in((7.25,2.5),(1.15,2.6),(-1.0,9.45)): bar(o,[(x,-w,z),(x,w,z)],.25)
    weave(o,lambda u,v:np.stack([1.2+6.0*v,-w+.25+(2*w-.5)*u,2.78-.16*np.sin(math.pi*u)*np.sin(math.pi*v)],-1),11,9,.235,WICK); weave(o,lambda u,v:np.stack([1.05-.2*v-1.75*np.maximum(v,0)**1.7-.30*np.sin(math.pi*u)*np.sin(math.pi*np.clip(v,0,1)),-w+.25+(2*w-.5)*u,2.95+6.35*v],-1),11,10,.235,WICK)
    return o
def table_(wd=6.,h=3.):      # the little slatted side table
    o=Dish(); n=6; w=2.7
    for i in range(n): x=wd*(i+.5)/n; bx(o,'dark',(x,0,h-.14),(wd/n/2-.05,w,.14),(.20,.17,.15),.05)
    for x in(.35,wd-.35):
        for d in(-w+.35,w-.35): bx(o,'dark',(x,d,h/2-.14),(.2,.2,h/2-.14),(.17,.14,.13),.05)
    bx(o,'dark',(wd/2,-w+.35,h-.5),(wd/2-.4,.12,.18),(.17,.14,.13),.04); bx(o,'dark',(wd/2,w-.35,h-.5),(wd/2-.4,.12,.18),(.17,.14,.13),.04); return o
def bench(L=10.,h=3.):
    o=Dish()
    for i in range(5): bx(o,'wood',(L/2,-2.2+1.1*i,h-.17),(L/2,.5,.17),(.46,.32,.21),.07)
    for x in(1.2,L-1.2):
        for d in(-1.9,1.9): bx(o,'dark',(x,d,h/2-.17),(.26,.26,h/2-.17),(.2,.17,.15),.06)
        bx(o,'dark',(x,0,h-.55),(.2,2.,.2),(.2,.17,.15),.05)
    return o
def cup():      # the clear plastic cup somebody left
    o=Dish(); o.part('clearc',rv([(0,.06),(.62,.06),(.66,.16),(.86,1.9),(.93,1.95),(.90,2.0),(.82,1.94),(.60,.2),(0,.16)],28,.12),(.85,.9,.92)); o.part('ice',rv([(0,.18),(.60,.2),(.70,1.05),(.5,1.16),(0,1.08)],24,.15),(.85,.45,.30)); t=tube([(.1,0,.3),(.5,.1,2.0),(.75,.15,3.0)],.07,8); o.put('canvas',t.V,t.F,None,(.95,.93,.9)); return o
# ---------------------------------------------------------------- the umbrella: one skin, folded and open
NT,NV=64,26
def skin(op,R=9.2,hub=15.2,drop=.20):
    a=np.linspace(0,TAU,NT,endpoint=False); v=np.linspace(0,1,NV); A,Vv=np.meshgrid(a,v,indexing='ij'); k=8; seg=(A*k/TAU)%1; rib=np.abs(seg-.5)*2      # 1 on a rib, 0 between two
    if op: oc=np.cos(math.pi/k)/np.cos((seg-.5)*TAU/k); r=.10+Vv*(R-.1)*(oc+(1-oc)*0); z=hub-drop*r-.25*(1-rib)*np.sin(math.pi*np.clip(Vv,0,1))*Vv*1.2-.9*np.clip((Vv-.955)/.045,0,1)*1.0; r=np.where(Vv>.955,(.10+.955*(R-.1))*oc*1.012,r)
    else: L=.93*R; t=Vv; prof=np.interp(t,[0,.05,.3,.55,.66,.70,.74,.85,1.],[.14,.34,.66,.84,.72,.55,.70,1.02,1.28]); pl=.5-.5*np.cos(seg*TAU); tw=.16*np.sin(t*5+1)*t; r=prof*(1-.50*pl*np.clip(t*3,0,1)*(1+.3*np.sin(seg*TAU*2+t*9)*.5)); A=A+tw+.10*np.sin(A*3+t*6)*t; z=hub+.3-t*L*1.02-.45*pl*np.clip((t-.9)/.1,0,1)
    P=np.stack([r*np.cos(A),r*np.sin(A),z],-1); return P
def umbskin(R,hub,drop):
    o={}; i,j=np.meshgrid(np.arange(NT),np.arange(NV-1),indexing='ij'); g=lambda i,j:(i%NT)*NV+j; F=np.vstack([np.stack([g(i,j),g(i,j+1),g(i+1,j+1)],-1).reshape(-1,3),np.stack([g(i,j),g(i+1,j+1),g(i+1,j)],-1).reshape(-1,3)])
    for nm,op in(('shut',0),('open',1)):
        P=skin(op,R,hub,drop).reshape(-1,3); N=smooth_normals(P,F); s=np.sign((N*np.c_[P[:,:2],np.full(len(P),1.)]).sum(1).mean()); N=N*(s or 1); UVs=[np.stack([np.repeat(np.arange(NT)/NT,NV),np.tile(np.linspace(0,1,NV),NT)],-1)]; parts=[(P,F,N,np.tile([.90,.87,.80],(len(P),1)))]
        Q=skin(op,R,hub,drop)
        for k in range(8):      # the ribs under it, and the struts that push them up
            i0=(k*NT//8)%NT; L=Q[i0]; inw=np.array([0,0,-.14]) if op else -np.c_[L[:,:2],0*L[:,0]]*0+np.array([0,0,0]); rp=L*np.array([1,1,1])+inw; rp=rp if op else rp*np.array([.55,.55,1]); rb=rp[1:-2:3]; t=tube(rb,.07,6); parts.append((t.V,t.F,smooth_normals(t.V,t.F),np.tile([.34,.26,.18],(len(t.V),1))))
            m=rb[len(rb)//2]; z0=(hub-3.4) if op else hub-.93*R*.62; t=tube(np.linspace([.12*math.cos(TAU*k/8),.12*math.sin(TAU*k/8),z0],m,5),.055,6); parts.append((t.V,t.F,smooth_normals(t.V,t.F),np.tile([.34,.26,.18],(len(t.V),1))))
        b=0; X=[[],[],[],[]]
        for p,f,n,c in parts: X[0].append(p); X[1].append(f+b); X[2].append(n); X[3].append(c); b+=len(p)
        o[nm]=dict(P=np.vstack(X[0]),F=np.vstack(X[1]),N=np.vstack(X[2]),C=np.vstack(X[3]),raw=1); o[nm]['UV']=np.vstack([UVs[0],np.tile([.03,.5],(len(o[nm]['P'])-NT*NV,1))])
    o['shut']['F']=o['open']['F']; return o
def pole(hub):
    o=Dish(); t=tube([(0,0,0),(0,0,hub*.5),(0,0,hub+.25)],.27,16); o.put('dark',t.V,t.F,None,(.24,.19,.16)); o.part('dark',rv([(0,hub+.1),(.34,hub+.15),(.40,hub+.35),(.22,hub+.55),(.28,hub+.8),(.12,hub+1.05),(0,hub+1.1)],20,.1),(.30,.24,.20)); o.part('dark',rv([(0,.02),(1.38,.02),(1.48,.12),(1.46,.42),(1.30,.58),(.5,.66),(0,.66)],32,.1),(.13,.12,.12)); o.part('dark',rv([(0,.6),(.5,.62),(.46,1.5),(.34,1.62),(.34,1.7),(0,1.7)],20,.12),(.16,.14,.14)); t=tube([(.2,-.3,5.2),(.2,-.9,5.2),(.2,-.95,4.5),(.2,-1.4,4.5)],.09,8); o.put('dark',t.V,t.F,None,(.2,.18,.17)); bx(o,'dark',(0,0,5.2),(.36,.42,.42),(.15,.13,.13),.1); return o
# ---------------------------------------------------------------- what floats (z=0 is the water)
def disc(hw,base,kind,sd):      # a fruit slice: a fat rim, a quilted middle
    n=10; f=lambda p:smin(np.hypot(np.hypot(p[...,0],p[...,1])-(hw-.62),p[...,2]-(base-.62))-.62,np.maximum(np.hypot(p[...,0],p[...,1])-(hw-.55),np.abs(p[...,2]-(base-.62))-(.50+.05*np.abs(np.cos(np.arctan2(p[...,1],p[...,0])*n/2))**.5*np.clip(np.hypot(p[...,0],p[...,1])/hw*2,0,1)-.10*np.exp(-(np.hypot(p[...,0],p[...,1])/.35)**2))),.10)
    P,N,F=solid(f,(-hw,-hw,base-1.5),(hw,hw,base+.25),.13,5200); o=Dish(); r=np.hypot(P[:,0],P[:,1]); a=np.arctan2(P[:,1],P[:,0]); rind,pith,pulp,lite=dict(orange=((1.,.46,.06),(1.,.93,.78),(1.,.56,.10),(1.,.74,.30)),lime=((.36,.74,.16),(.96,1.,.84),(.58,.88,.24),(.80,.97,.48)))[kind]
    o.put('vinyl',P,F,N,(1,1,1)); q=o['vinyl'][0]; q['UV']=np.c_[P[:,0]/hw*.5+.5,P[:,1]/hw*.5+.5]; q['C'][:]=rind; q['kind']=kind
    v=revolve([(0,.10),(.10,.09),(.15,.04),(.16,-.06)][::-1],14).xf(t=(hw-.62,0,base-.01)); o.put('vinyl',v.V,v.F,None,rind); o['vinyl'][1]['UV']=np.full((len(v.V),2),.99); return o
def bolster():      # his striped float: a soft bent roll
    t=np.linspace(-1,1,60); P=np.stack([3.0*np.sin(t*1.25)*1.05,1.0*(np.cos(t*1.25)-.72)*-1.6+.15,.30+.0*t],-1); r=1.18*np.sqrt(np.clip(1-np.abs(t)**6,0.02,1)); o=Dish(); tb=tube(P,r,30,None,False); q=tb.V+normals(tb)*(.05*smooth_noise(tb.V,4,1.1)+.03*smooth_noise(tb.V,5,2.6))[:,None]; o.put('vinyl',q,tb.F,None,(1,1,1)); u=o['vinyl'][0]; u['UV']=tb.UV.copy(); u['kind']='stripe'; N=u['N']
    if (N*(q-np.repeat(P[None],31,0).reshape(-1,3))).sum()<0: u['N']=-N; u['F']=u['F'][:,::-1]
    return o
def mat_():      # an air mattress: fat ribs along it, a pillow at the head
    o=Dish(); L=5.9; n=7; w=3.4; r=w/n
    def f(p):
        k=np.clip(np.round((p[...,1]+w-r)/(2*r)),0,n-1); y=p[...,1]-(-w+r+2*r*k); x=np.maximum(np.abs(p[...,0]-.5)-(L-1.1),0); body=np.sqrt(y**2+(p[...,2]-.25)**2+x**2)-r*1.12; w2=np.sqrt(np.maximum(np.abs(p[...,1])-(w-.55),0)**2+((p[...,0]+L-.85))**2+(p[...,2]-.62)**2)-.72; return smin(body,w2,.12)
    P,N,F=solid(f,(-L-.3,-w-.3,-.8),(L+.3,w+.3,1.5),.16,6000); o.put('vinyl',P,F,N,(1,1,1)); q=o['vinyl'][0]; q['UV']=np.c_[P[:,0]/12+.5,P[:,1]/w*.5+.5]; q['kind']='mat'; return o
def ball(R=2.5): p=revolve([(R*math.sin(math.pi*i/28),-R*math.cos(math.pi*i/28)) for i in range(29)],48); o=Dish(); o.put('vinyl',p.V,p.F,None,(1,1,1)); q=o['vinyl'][0]; q['UV']=p.UV; q['kind']='ball'; return o
def board(): o=Dish(); P=[(-2.5,-1.7),(1.1,-1.7),(2.1,-1.1),(2.55,0),(2.1,1.1),(1.1,1.7),(-2.5,1.7)]; V=[(x,y,-.12) for x,y in P]+[(x,y,.45) for x,y in P]; n=7; put3(o,'vinyl',bpyobj(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],.16,4),(.10,.34,.95)); q=o['vinyl'][0]; q['UV']=np.c_[q['P'][:,0]/5.2+.5,q['P'][:,1]/3.6+.5]; q['kind']='board'; return o
def flamingo():      # blown-up vinyl, one skin: body, wings, tail, the neck in an S, the bill
    nk=np.array([[3.3,0,.9],[4.35,0,2.1],[4.5,0,3.7],[3.7,0,5.2],[3.15,0,6.5],[3.55,0,7.75],[4.55,0,8.15]]); K=spl(nk,40); rr=np.interp(np.linspace(0,1,40),[0,.15,.5,.85,1],[1.25,1.0,.80,.74,.80])
    def body(p):
        b=ell(p,(-.3,0,.35),(5.1,3.9,1.75)); s=ell(p,(-.7,0,2.35),(3.9,2.5,1.05)); d=smax(b,-s,.55); rim=np.hypot(np.hypot((p[...,0]+.5)/1.28,p[...,1])-3.15,p[...,2]-.95)-.82; d=smin(d,rim*.9,.35)
        for sg in(-1,1): q=inv(p,(-1.0,sg*3.75,1.15),rot_x(sg*.35)@rot_y(.18)); w=ell(q,(0,0,0),(2.7,.62,1.15)); d=smin(d,w,.16)
        q=inv(p,(-5.0,0,1.9),rot_y(.75)); d=smin(d,ell(q,(0,0,0),(1.5,1.15,.62)),.35); return d
    def f(p):
        d=body(p); m=p[...,0]>1.2
        if m.any():
            pp=p[m]; e=None
            for i in range(0,39,1): c=cone(pp,K[i],K[i+1],rr[i],rr[i+1]); e=c if e is None else np.minimum(e,c)
            e=smin(e,ell(inv(pp,(4.75,0,8.1),rot_y(.15)),(0,0,0),(1.12,.88,.92)),.25); bl=np.minimum(cone(pp,(5.6,0,8.05),(6.55,0,7.55),.52,.44),cone(pp,(6.55,0,7.55),(6.75,0,6.55),.44,.16)); e=smin(e,bl,.10); d2=d.copy(); d2[m]=smin(d[m],e,.45); d=d2
        return d
    P,N,F=solid(f,(-6.6,-4.8,-1.7),(7.2,4.8,9.3),.17,15000); C=np.tile([1.0,.36,.50],(len(P),1)); bill=(P[:,0]-5.62)*.9-(P[:,2]-8.05)*.15; w=np.clip(bill/.10+.5,0,1)[:,None]*(P[:,2:3]>6); C=C*(1-w)+np.array([.99,.95,.86])*w; tip=np.clip(((P[:,0]-6.35)*.6-(P[:,2]-7.35))/.12+.5,0,1)[:,None]*(P[:,0:1]>5.9); C=C*(1-tip)+np.array([.06,.05,.07])*tip
    wing=np.clip(1-np.abs(np.abs(P[:,1])-4.0)/.9,0,1)*(np.abs(P[:,0]+1)<3)*(P[:,2]<2.6); C*=1-.10*wing[:,None]; o=Dish(); o.put('vinyl',P,F,N,C); o['vinyl'][0]['UV']=np.zeros((len(P),2)); o['vinyl'][0]['kind']='plain'
    for sg in(-1,1):      # an eye, a welded seam down the body
        e=revolve([(.20*math.sin(math.pi*i/10),-.20*math.cos(math.pi*i/10)) for i in range(11)],16); q=e.V*[1,.5,1]+[5.0,sg*.80,8.35]; o.put('vinyl',q,e.F,None,(.04,.03,.05)); o['vinyl'][-1]['UV']=np.zeros((len(q),2)); e=revolve([(.07*math.sin(math.pi*i/6),-.07*math.cos(math.pi*i/6)) for i in range(7)],10); q=e.V+[5.08,sg*.90,8.43]; o.put('vinyl',q,e.F,None,(1,1,1)); o['vinyl'][-1]['UV']=np.zeros((len(q),2))
    M=rot_z(.42); [q.update(P=q['P']@M.T,N=q['N']@M.T) for q in o['vinyl']]; return o
# ---------------------------------------------------------------- green things
def feather(H=30.,sd=0,nf=17):      # the queen palm over the hedge
    r=rnd(sd); o=Dish(); P=spl(np.array([[0,0,0],[.3,.1,H*.35],[-.2,0,H*.7],[.1,0,H]]),24); t=tube(P,np.interp(np.linspace(0,1,24),[0,.1,.8,.93,1],[1.25,.85,.7,.95,.6]),12); o.put('bark',t.V,t.F,None,(.58,.50,.42)); top=P[-1]; V=[];F=[];C=[];b=0
    for i in range(nf):
        a=i*GA; e=U(r,-.1,1.1) if i>4 else U(r,.9,1.35); L=U(r,8.5,11.); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); s=np.linspace(0,1,16)[:,None]; R=top+d*L*s+np.array([0,0,-1.])*(s**2.2)*L*(.55+.25*math.cos(e)); tb=tube(R,np.linspace(.20,.04,16),5); o.put('stem',tb.V,tb.F,None,(.42,.46,.20)); R=res(R,44); T=nrm(np.gradient(R,axis=0)); sdv=nrm(np.cross(T,[0,0,1.])); up=np.cross(sdv,T)
        for j in range(6,44):
            k=j/43; ll=2.3*math.sin(math.pi*min(1,.12+k*.86))**.6
            for g in(-1,1): q=nrm(sdv[j]*g+T[j]*.55+up[j]*U(r,-.1,.35)); w=T[j]*.13; m=R[j]+q*ll*.55+np.array([0,0,-.10*ll]); e_=R[j]+q*ll+np.array([0,0,-.52*ll]); V+=[R[j]-w*.4,R[j]+w*.4,m+w,m-w,e_]; F+=[[b,b+1,b+2],[b,b+2,b+3],[b+3,b+2,b+4]]; c=np.array([.30,.42,.16])*U(r,.75,1.2); C+=[c]*5; b+=5
    V=np.array(V); F=np.array(F); N=smooth_normals(V,F); N=np.where(N[:,2:]<0,-N,N); o.put('leafk',V,F,N,(1,1,1)); o['leafk'][-1]['C'][:]=np.array(C); return o
def baretree(sd=3):      # the pollarded tree, leafless, lit from the ground: every joint one skin
    r=rnd(sd); S=[]; E=[]
    def limb(p,d,L,r0,lv):
        n=5; q=[p]; dd=d
        for i in range(n): dd=nrm(dd+r.normal(0,.10,3)+np.array([0,0,.05])); q.append(q[-1]+dd*L/n)
        r1=r0*(.66 if lv else .74); 
        for i in range(n): S.append((q[i],q[i+1],r0+(r1-r0)*i/n,r0+(r1-r0)*(i+1)/n))
        if lv>=3: E.append((q[-1],dd,r1)); return
        k=3 if lv<2 else 2; a0=U(r,0,6)
        for j in range(k): s,b=frame(dd); a=a0+TAU*j/k+U(r,-.4,.4); o_=U(r,.45,.8) if lv<2 else U(r,.3,.6); limb(q[-1],nrm(dd*math.cos(o_)+(s*math.cos(a)+b*math.sin(a))*math.sin(o_)+np.array([0,0,.18])),L*U(r,.50,.72),r1*U(r,.72,.86),lv+1)
    limb(np.array([0,0,-.3]),np.array([.05,0,1.]),10.,1.10,0)
    for p,d,rr in E: S.append((p,p+d*.25,rr*1.7,rr*1.5))      # the knuckle a pollard grows at every cut
    def f(p):
        d=np.full(p.shape[:-1],9.); c=p.reshape(-1,3).mean(0) if 0 else None
        for a,b,ra,rb in S: d=smin(d,cone(p,a,b,ra,rb),.16)
        return d+.05*smooth_noise(p.reshape(-1,3),sd,1.3).reshape(p.shape[:-1])
    A=np.array([s[1] for s in S]); P,N,F=solid(f,np.minimum(A.min(0)-1.6,[-1.8,-1.8,-.35]),A.max(0)+1.2,.21,15000); o=Dish(); C=mix((.52,.44,.36),(.74,.64,.52),np.clip(.5+.7*nz(P*[1,1,.3],sd,.9),0,1)); C*=np.clip(1-.35*np.clip(nz(P*[1,1,.25],sd+4,2.4),0,1),.5,1)[:,None]; o.put('bark',P,F,N,C)
    for p,d,rr in E:
        for j in range(5): s,b=frame(d); a=U(r,0,6.3); q=nrm(d*.9+(s*math.cos(a)+b*math.sin(a))*U(r,.3,.9)+np.array([0,0,.3])); L=U(r,2.,4.5); w=nrm(q+r.normal(0,.2,3)); t=tube(np.array([p,p+q*L*.4,p+q*L*.4+w*L*.35,p+q*L*.4+w*L*.7]),[.085,.06,.04,.015],4,None,False); o.put('bark',t.V,t.F,None,(.50,.42,.35))
    return o

def dryleaf(L,sd):
    r=rnd(sd); n=7; t=np.linspace(0,1,n); w=L*.24*np.sin(math.pi*np.clip(t*.94+.03,0,1))**.75; cu=U(r,.05,.25)*L; V=[];F=[]
    for i in range(n): z=.03+cu*(t[i]*2-1)**2; V+=[[t[i]*L-L/2,-w[i],z+w[i]*.55],[t[i]*L-L/2,0,z],[t[i]*L-L/2,w[i],z+w[i]*.55]]
    for i in range(n-1):
        for k in(0,1): a=i*3+k; F+=[[a,a+3,a+4],[a,a+4,a+1]]
    return np.array(V),np.array(F)
