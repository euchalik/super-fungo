"""The groceries on the checkout belt, made one at a time at full detail (v1271, Eric: the cheese "needs to be better quality", the egg carton "looks bad can't read it",
"more object with better quality"). Molded and cut things are carved as solids (distance fields -> marching cubes -> Blender's decimate), so holes, pulp and film have true depth.
Each maker returns pieces dict(m=skin, P,N,UV,C,F), standing on u=0, facing the camera (-d)."""
import sys; sys.path.insert(0,'.'); from stage import *; import packs as K, produce as PR, bpy
from skimage.measure import marching_cubes
K.DIM['B']=(2048,2560); rc=K.rc
EGG,BRD,CHZ,PULP,DONF,DONL,KET,PBL,TPL,CLIP=rc('B',0,0,1024,320),rc('B',1024,0,1024,512),rc('B',0,512,512,512),rc('B',512,512,512,512),rc('B',1024,512,1024,304),rc('B',1024,816,1024,640),rc('B',0,1024,1024,512),rc('B',0,1536,1024,512),rc('B',1024,1456,1024,904),rc('B',0,2048,256,256)
W1=PR.flat(Part([[0,0,0]],np.zeros((0,3),int)),'white').UV[0]
def pc(m,P,F,N=None,UV=None,C=None):
    P=np.asarray(P,float); n=len(P); return dict(m=m,P=P,F=np.asarray(F,np.int64),N=smooth_normals(P,F) if N is None else N,UV=np.tile(W1,(n,1)) if UV is None else UV,C=np.ones((n,3)) if C is None else np.broadcast_to(np.asarray(C,float),(n,3)).copy())
def parts(d): return [pc(m,p.V,p.F,None,p.UV,p.C) for m,p in d.items()]
def mv(l,M=np.eye(3),t=(0,0,0),s=(1,1,1)):
    s=np.asarray(s,float); return [dict(q,P=(q['P']*s)@np.asarray(M).T+np.asarray(t,float),N=(lambda n:n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9))((q['N']/s)@np.asarray(M).T)) for q in l]
# ---- solids
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b+(a-b)*h+k*h*(1-h)
def smin(a,b,k): return -smax(-a,-b,k)
def rbox(p,h,r): q=np.abs(p)-(np.asarray(h)-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def solid(f,lo,hi,st,tris):
    """surface of f<0, thinned to about tris triangles; normals straight from the solid"""
    g=[np.arange(a-2*st,b+2.5*st,st) for a,b in zip(lo,hi)]; X=np.stack(np.meshgrid(*g,indexing='ij'),-1); v=np.concatenate([f(x) for x in np.array_split(X,max(1,len(X)//16))]); V,F,_,_=marching_cubes(v,0,spacing=(st,)*3); V=V+[a[0] for a in g]
    me=bpy.data.meshes.new('s'); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(F)); m.use_collapse_triangulate=True; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(e.vertices); P=np.zeros(n*3); e.vertices.foreach_get('co',P); P=P.reshape(-1,3); e.calc_loop_triangles(); T=np.zeros(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); bpy.data.objects.remove(o)
    h=.012; N=np.stack([f(P+np.eye(3)[i]*h)-f(P-np.eye(3)[i]*h) for i in range(3)],-1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); bad=(fn*N[T].mean(1)).sum(1)<0; T[bad]=T[bad][:,::-1]; return P,N,T
def boxmap(P,N,T,r,sc):
    """a texture laid on from the six sides: corners are parted where the side changes"""
    fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); ax=np.abs(fn).argmax(1); O=[]; lo=P.min(0)
    k=T*3+ax[:,None]; u,inv=np.unique(k,return_inverse=True); vi,a=u//3,u%3; p=P[vi]-lo; q=np.where(a[:,None]==0,p[:,[1,2]],np.where(a[:,None]==1,p[:,[0,2]],p[:,[0,1]]))/sc; return P[vi],N[vi],inv.reshape(-1,3),K.uv(r,q[:,0],q[:,1])
# ---- the groceries
def cheese():
    """a cut of Swiss: eyes scooped out of the paste with thin lips, a waxy rind round the back, a little bow in the cut faces"""
    A=.80; R=4.05; H=2.05; r=rng(11); eyes=[]
    n2=np.array([-math.sin(A),math.cos(A)])        # the far cut
    for x,z,q,dp in ((.95,.62,.27,.05),(1.45,1.36,.36,.10),(2.12,.62,.46,.10),(2.72,1.45,.33,.06),(3.20,.70,.30,.08),(1.86,1.72,.13,.0),(2.62,.98,.12,.02),(3.42,1.42,.16,.02),(1.52,.52,.13,.02),(2.36,1.62,.10,.0),(.62,1.12,.11,.0),(3.02,.28,.12,.0),(1.02,1.62,.15,.02),(3.66,1.02,.09,0),(2.72,.40,.08,0),(1.72,.98,.09,0)): eyes.append(((x,-dp*.4+q*.18,z),(q*r.uniform(.95,1.15),q*.95,q*r.uniform(.88,1.05))))
    for x,y,q in ((1.6,.55,.24),(2.4,1.25,.32),(2.7,.45,.20),(3.2,1.7,.26),(3.3,.75,.14),(2.0,1.05,.12),(1.1,.5,.10),(3.0,1.2,.10)): eyes.append(((x,y,H-.02+q*.12),(q*1.1,q,q*.8)))
    def f(p):
        x,d,z=p[...,0],p[...,1],p[...,2]; bow=.035*np.sin(np.clip(z/H,0,1)*np.pi)+.012*np.sin(x*5+z*2)
        s=smax(-d+bow-.0,x*n2[0]+d*n2[1]+bow,.05); rr=np.hypot(x,d); s=smax(s,rr-R-.05*np.sin(np.clip(z/H,0,1)*np.pi),.10); s=smax(s,z-H+.02*np.sin(x*2.1),.09); s=smax(s,-z,.05)
        for c,q in eyes: e=(np.linalg.norm((p-np.array(c))/np.array(q),axis=-1)-1)*min(q); s=smax(s,-e,.028)
        return s
    P,N,T=solid(f,(-.05,-.1,-.05),(4.2,3.0,2.2),.034,15000); rr=np.hypot(P[:,0],P[:,1]); dep=np.zeros(len(P)); 
    for c,q in eyes: e=np.linalg.norm((P-np.array(c))/np.array(q),axis=1); dep=np.maximum(dep,np.exp(-((e-1)/.10)**2)*np.clip((P[:,1]*(c[2]<H-.1)+(H-P[:,2])*(c[2]>=H-.1))/.22,0,1))
    rind=sstep(R-.17,R-.05,rr); C=np.ones((len(P),3))*[1.03,1.0,.92]; C=C*(1-dep[:,None]*[.02,.10,.26]); C=lerp(C,np.array([.86,.60,.30]),rind)
    P2,N2,T2,UV=boxmap(P,N,T,CHZ,4.4); key={tuple(np.round(p,6)):i for i,p in enumerate(P)}; ix=[key[tuple(np.round(p,6))] for p in P2]
    l=[pc('B_cheese',P2,T2,N2,UV,C[ix])]; return mv(l,rot_z(-.13),(-2.05,-.95,0),(.98,.98,1.08))
def eggs():
    """half a dozen in a molded pulp carton: six cups below, the rim, the sloped lid with its latch and finger notches; the label is glued to the lid's front"""
    cx=(-1.42,0,1.42); cd=(-.72,.72)
    def f(p):
        x,d,z=p[...,0],p[...,1],p[...,2]; s=np.full(x.shape,9.)
        for a in cx:
            for b in cd:
                w=.40+.24*np.clip(z,0,1.1); q=((np.abs(x-a)/w)**3+(np.abs(d-b)/w)**3)**(1/3); e=(q-1)*w*.93; e=smax(e,-z,.10); e=smax(e,z-1.08,.04); s=smin(s,e,.13)
        rib=smax(np.abs(d)-.10,np.abs(z-.72)-.30,.05); s=smin(s,smax(rib,np.abs(x)-1.9,.05),.10)
        s=smin(s,rbox(p-np.array([0,0,1.10]),(2.28,1.52,.075),.05),.045)
        k=np.clip(z-1.12,0,2); lx=2.17-.13*k; ld=1.42-.27*k; q=np.stack([x/lx*2.17,d/ld*1.42,z-1.88],-1); lid=rbox(q,(2.17,1.42,.80),.20); lid=smax(lid,-(z-1.13),.03)
        for a in (-.71,.71): lid=smax(lid,-(np.sqrt((x-a)**2+(d*.8)**2+(z-3.0)**2)-.56),.10)      # dents pressed in the top
        s=np.minimum(s,lid)
        for a in (-1.42,1.42): s=smin(s,rbox(p-np.array([a,-1.50,1.16]),(.26,.085,.15),.06),.05)   # the latches
        return s+.008*np.sin(x*17+z*9)*np.sin(d*15+z*13)
    P,N,T=solid(f,(-2.4,-1.7,0),(2.4,1.6,2.75),.042,13000); P2,N2,T2,UV=boxmap(P,N,T,PULP,4.7); sh=.80+.20*sstep(0,.5,P2[:,2]); l=[pc('B_matte',P2,T2,N2,UV,np.outer(sh,[1.02,1.0,.97])*1.05)]
    def lab(u,v): z=1.33+1.21*v; k=z-1.12; x=(u-.5)*2*(2.17-.13*k)*.955; e=np.clip((np.abs(u-.5)-.46)/.04,0,1)**2*.05; return np.stack([x,-(1.42-.27*k)-.016+e+.10*sstep(.90,1.0,v)**2,z],-1)
    s=sheet(lab,41,17); return l+parts(K.D(('B_paint',K.lay(s,EGG))))
def bread():
    """a sandwich loaf in its bag: muffin-topped slices, film pulled into creases, the neck twisted and clipped"""
    pr=np.array([(0,0),(-.80,0),(-.97,.10),(-1.0,.45),(-1.0,1.30),(-1.12,1.52),(-1.15,1.75),(-1.0,2.05),(-.70,2.25),(-.35,2.33),(0,2.35)]); from scipy.interpolate import PchipInterpolator as PI; q=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]; q/=q[-1]; fx,fz=PI(q,pr[:,0]),PI(q,pr[:,1]); r=rng(5); ph=r.uniform(0,6.28,8)
    def f(u,v):
        s=np.where(v<=.5,v*2,2-v*2); X=fx(s)*np.where(v<=.5,1,-1); Z=fz(s); x=-2.1+u*4.75; ne=sstep(.80,.915,u); tail=sstep(.925,1,u); L=np.sqrt(np.clip(u/.045,0,1)); a=2*np.pi*v
        k=(.62+.38*L)*(1-ne)+ne*(.145+.33*tail); sl=1-.020*np.abs(np.sin(np.pi*u*22))**8*(1-ne)*np.clip((Z-.1)*2,0,1); cr=.05*np.sin(a*11+ph[0]+u*9)*(sstep(.60,.90,u)*(1-.6*tail)+.35*sstep(.12,0,u))+.012*np.sin(a*7+u*31+ph[1])+.09*tail*np.sin(a*9+ph[2]); cz=1.12+.10*ne+.12*tail
        zz=np.where(ne>0,Z*(1-ne)+(cz+(Z-1.17)*k)*ne,(Z-1.17)*(.80+.20*L)+1.17); zz=np.where(u<.05,zz*L**.0,zz); return np.stack([x,X*k*sl*(1+cr),np.maximum(cz+(zz-cz)*sl*(1+cr*.8*(zz>.25)),.0)],-1)
    p=sheet(f,133,64); u,v=p.UV[:,0],p.UV[:,1]; q=K.lay(p,BRD,u,np.where(v<=.5,v*2,2-2*v)); e=revolve([(0,0),(1,0)],2)
    # the closed end: the film folded over the heel of the loaf
    ring=p.V[:64]; c=ring.mean(0); cap=sheet(lambda a,b:np.stack([np.full(a.shape,0.),a*0,a*0],-1),2,2); n=64; V=[];U=[]
    for k in (1,.7,.35,0): V.append(np.c_[ring[:,0]-.05*math.sqrt(1-k*k)-.012*np.sin(np.arange(n)*1.7)*(k<1)*(k>0),(ring[:,1:]-c[1:])*k+c[1:]]); U.append(np.c_[np.full(n,.05+.02*(1-k)),np.clip(((ring[:,2]-c[2])*k+c[2])/2.35,0,1)])
    V=np.vstack(V);U=np.vstack(U);F=[]
    for j in range(3):
        for i in range(n-1): a,b=j*n+i,j*n+i+1; F+=[[a,b,b+n],[a,b+n,a+n]]
    cp=Part(V,F,UV=K.uv(BRD,U[:,0],U[:,1])); nn=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]]); cp.F=cp.F if nn[0]<0 else cp.F[:,::-1]
    cl=K.paint(box(.055,.30,.27,.03).xf(t=(2.24,-.02,1.24)),(.88,.16,.13)); pl=K.panel(.34,.30,CLIP,(0,0,0)).xf(t=(2.24,-.335,1.09)); return mv(parts(K.D(('B_foil',q),('B_foil',cp),('F_paint',cl),('B_paint',pl))),t=(-.25,0,0),s=(.94,1.05,1.08))
def donut(k,ic,spr=True):
    r=rng(k); R,a=.43,.262; o=[]
    p=sheet(lambda u,v:np.stack([(R+a*np.cos(v*6.2832))*np.cos(u*6.2832),(R+a*np.cos(v*6.2832))*np.sin(u*6.2832),a*.86*np.sin(v*6.2832)],-1),41,21); p.V+=(smooth_noise(p.V,k,3)*.010)[:,None]; h=p.V[:,2]; c=lerp((.80,.47,.17),(.97,.80,.50),np.exp(-((h+.02)/.055)**2)); q=K.paint(p,c); o.append(('F_skin',q)); ph=r.uniform(0,6.28,4); O=lambda t:.10*np.sin(3*t+ph[0])+.12*np.sin(5*t+ph[1])+.08*np.sin(8*t+ph[2])
    if ic is None: o[-1]=('F_wax2',K.paint(p,c*np.array([1.02,.96,.86]))); return K.D(*o)
    def g(u,v): t=u*6.2832; e0=-.30+O(t); e1=np.pi+.22-O(t*1.0+1); w=e0+(e1-e0)*v; d=.038*np.clip(np.minimum(v,1-v)*9,0,1)**.5-.004; return np.stack([(R+(a+d)*np.cos(w))*np.cos(t),(R+(a+d)*np.cos(w))*np.sin(t),(a*.86+d)*np.sin(w)],-1)
    i=sheet(g,49,15); o.append(('F_wax2',K.paint(i,ic)))
    if spr:
        cs=[(.98,.84,.22),(.98,.97,.94),(.25,.70,.90),(.92,.22,.26),(.45,.78,.30),(.60,.30,.85)]
        for j in range(34): t=r.uniform(0,6.28); w=r.uniform(.45,2.6); N=np.array([np.cos(w)*np.cos(t),np.cos(w)*np.sin(t),np.sin(w)]); c0=np.array([R*np.cos(t),R*np.sin(t),0])+N*[a+.034,a+.034,a*.86+.034]; tg=np.cross(N,r.normal(size=3)); tg/=np.linalg.norm(tg); o.append(('F_wax2',K.paint(tube(np.array([c0-tg*.05,c0-tg*.044,c0+tg*.044,c0+tg*.05]),[.008,.018,.018,.008],6),cs[int(r.integers(6))])))
    return K.D(*o)
def donuts():
    """a pink bakery box with its lid thrown back: six of them on paper, leaning so you see what you are getting"""
    w,d,h=4.2,2.7,1.22; t=.045; o=[]; pk=(1.0,.56,.72); inn=(.97,.93,.90)
    o.append(('B_paint',K.panel(w,h,DONF,(0,-d/2,0)))); o.append(('F_paint',K.paint(sheet(lambda u,v:np.stack([(u-.5)*w,-d/2+t*v,h+v*0],-1),2,2),pk)))
    for sx in (-1,1): o.append(('F_paint',K.paint(box(t/2,d/2,h/2).xf(t=(sx*(w/2-t/2),0,h/2)),pk)))
    o.append(('F_paint',K.paint(box(w/2-t,t/2,h/2).xf(t=(0,d/2-t/2,h/2)),inn))); o.append(('F_matte',K.paint(box(w/2-t,d/2-t,.03).xf(t=(0,0,.05)),inn))); b=box(w/2-t,.012,h/2).xf(t=(0,-d/2+t,h/2)); o.append(('F_paint',K.paint(b,inn)))
    M=rot_x(-.20); L=2.55; o.append(('B_paint',K.panel(w,L,DONL).xf(M=M,t=(0,d/2-.03,h)))); o.append(('F_paint',K.paint(box(w/2,.02,L/2).xf(t=(0,.028,L/2)).xf(M=M,t=(0,d/2-.03,h)),pk)))
    for sx in (-1,1): g=Part(np.array([[0,0,0],[0,0,L*.92],[0,-.42,L*.80],[0,-.42,.16]]),[[0,1,2],[0,2,3],[2,1,0],[3,2,0]]); o.append(('F_paint',K.paint(g.xf(M=M,t=(sx*w/2,d/2-.03,h)),(1.0,.66,.78))))
    def cr(u,v): x=(u-.5)*(w-.16); return np.stack([x,-d/2+.10+v*.50,h-.16+.20*(1-v)*1.0+.05*np.sin(u*41)+.04*np.sin(u*67+v*5)],-1)
    o.append(('F_matte',K.paint(sheet(cr,60,5,double=True),(.99,.98,.95)))); l=parts(K.D(*o)); ic=[(.98,.50,.68),(.27,.12,.06),(.99,.95,.86),(.42,.76,.95),None,(.98,.50,.68)]
    for i in range(6): x=(i%3-1)*1.34; y=-.42+(i//3)*.98; l+=mv(parts(donut(i+3,ic[(i*5+1)%6],(i%3)!=1 or i==4)),rot_y(.05*(i%3-1))@rot_x(1.02-.10*(i//3))@rot_z(i*1.1),(x,y,.98+.42*(i//3)),(1.02,)*3)
    return l
def ketchup():
    H=3.25; pr=densify([(0,.03),(.62,0),(.74,.06),(.76,.22),(.75,1.0),(.69,1.55),(.70,1.72),(.74,1.95),(.70,2.20),(.52,2.42),(.36,2.52),(.34,2.60)],.09); sq=lambda th,t,R,z:(np.abs(np.cos(th))**2.6+np.abs(np.sin(th))**2.6)**(-1/2.6); b=revolve(pr,56,sq).xf(s=(1,.72,1)); z=b.V[:,2]
    w=revolve(densify([(.772,.24),(.762,1.0),(.727,1.42)],.12),56,sq); lb=K.lay(w,KET,None,(w.V[:,2]-.24)/1.18).xf(M=rot_z(-math.pi)).xf(s=(1,.72,1)); cp=revolve(densify([(.40,2.52),(.42,2.54),(.42,2.80),(.40,2.84),(.30,2.86),(.27,2.90),(.17,3.12),(.13,3.22),(.10,3.25),(0,3.25)],.06),48,lambda th,t,R,z:1+.022*np.cos(26*th)*(z<2.8)*(z>2.55)); hg=box(.13,.05,.10,.02).xf(t=(0,.40,2.84)); return parts(K.D(('F_gloss',K.paint(b,np.array([.86,.075,.05]))),('B_paint',lb),('F_paint',K.paint(join([cp,hg]),(.97,.96,.93)))))
def pbjar():
    n=52; g=revolve(densify([(0,.05),(.80,0),(.98,.08),(1.03,.26),(1.03,1.74),(.98,1.90),(.88,1.98)],.10),n); w=revolve(densify([(1.045,.30),(1.045,1.68)],.2),n); ld=revolve(densify([(.93,1.94),(1.0,1.96),(1.02,2.02),(1.02,2.42),(.98,2.50),(.88,2.52),(.84,2.49),(0,2.49)],.06),104,lambda th,t,R,z:1+.014*np.cos(52*th)*(z<2.42)*(z>2.0)); v=(w.V[:,2]-.30)/1.38; r=PBL
    q=K.paint(g,(.74,.46,.19)); q.C*=(1+.10*smooth_noise(g.V,3,4))[:,None]; return parts(K.D(('F_gloss',q),('B_paint',K.lay(w,r,None,v).xf(M=rot_z(-math.pi))),('F_paint',K.paint(ld,(.80,.11,.09)))))
def jam():
    r=K.NB['jam']; n=52; fl=lambda th,t,R,z:1+.012*np.cos(12*th)*((z<.34)|(z>2.0)); g=revolve(densify([(0,.05),(.86,0),(1.05,.10),(1.09,.34),(1.09,2.0),(1.0,2.24),(.86,2.36)],.10),n,fl); w=revolve([(1.10,.42),(1.10,1.90)],n); ld=revolve(densify([(.90,2.34),(.98,2.36),(1.0,2.44),(1.0,2.84),(.95,2.95),(.86,2.97),(.82,2.93),(.40,2.935),(.36,2.96),(0,2.965)],.06),96,lambda th,t,R,z:1+.012*np.cos(46*th)*(z<2.82)*(z>2.46)); lb=K.lay(w,r).xf(M=rot_z(-math.pi)); q=K.paint(g,(.62,.04,.07)); q.C*=(1+.25*np.clip(smooth_noise(g.V,8,3.5),-.6,1))[:,None]; return parts(K.D(('F_gloss',q),('N_paint',lb),('F_metal',K.flat(ld,'brass'))))
def tub():
    n=60; R,H=1.36,2.35; w=revolve(densify([(R*.86,.05),(R*.985,H*.80)],.2),n); b=revolve([(0,.03),(R*.80,.03),(R*.83,0),(R*.875,.03),(R*.875,.09)],n); ld=revolve(densify([(R*1.0,H*.775),(R*1.045,H*.78),(R*1.05,H*.80),(R*1.05,H*.955),(R*1.03,H*.99),(R*.98,H),(R*.95,H*.99),(R*.93,H*.965),(0,H*.965)],.06),120,lambda th,t,r_,z:1+.007*np.cos(60*th)*(z<H*.95)*(z>H*.80)); return parts(K.D(('N_paint',K.lay(w,K.NB['tub']).xf(M=rot_z(-math.pi))),('F_paint',K.paint(b,(.92,.92,.90))),('F_paint',K.paint(ld,(.98,.48,.12)))))
def tpack():
    """four rolls shrunk into printed film: the film sinks between them and puckers at the seams"""
    ce=[(x,z) for x in (-.86,.86) for z in (.80,2.40)]
    def f(p):
        x,d,z=p[...,0],p[...,1],p[...,2]; s=np.full(x.shape,9.)
        for a,b in ce: q=np.stack([np.hypot(x-a,d)-.86,np.abs(z-b)-.79],-1)+.13; e=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-.13; s=smin(s,e,.30)
        return s+.010*np.sin(x*9+z*21)*np.exp(-((np.abs(z-1.6))/.25)**2)+.012*np.sin(z*15+d*6)*np.exp(-(x/.22)**2)
    P,N,T=solid(f,(-1.8,-1,-.05),(1.8,1,3.3),.045,9000); u=(P[:,0]+1.74)/3.48; v=(P[:,2]+.0)/3.2; l=[pc('B_foil',P,T,N,K.uv(TPL,u,v))]; o=[]
    for a in (-.86,.86): c=revolve([(0,3.10),(.24,3.10),(.25,3.205),(.29,3.21),(.30,3.195)],20).xf(t=(a,0,0)); o.append(('F_matte',K.paint(c,(.70,.58,.42))))
    return l+parts(K.D(*o))
def netbag():
    """oranges in a red net: every strand lies on the fruit it touches"""
    r=rng(2); C=[(-1.02,-.42,.66),(.0,-.62,.66),(1.02,-.40,.66),(-.52,.55,.66),(.55,.55,.66),(-.52,-.28,1.66),(.54,-.30,1.68),(.0,.55,1.62)]; Rr=.70; l=[]
    for i,c in enumerate(C): l+=mv(parts(PR.orange(20+i,2)),euler(i*1.3,.7*i,.4*i),c,(Rr,)*3)
    C=np.array(C); 
    def rad(th,z):
        D_=np.stack([np.cos(th),np.sin(th)],-1); best=np.zeros(th.shape)+.10
        for c in C: h2=(Rr+.028)**2-(z-c[2])**2; b=D_@c[:2]; di=b*b-(c[:2]@c[:2])+h2; best=np.maximum(best,np.where((h2>0)&(di>0),b+np.sqrt(np.maximum(di,0)),0))
        return best
    nt,nz=144,64; th=np.linspace(0,6.2832,nt+1)[:-1]; z=np.linspace(.0,3.05,nz); TH,Z=np.meshgrid(th,z,indexing='ij'); G=rad(TH,Z); top=np.clip((Z-2.15)/.55,0,1); from scipy.ndimage import gaussian_filter as gf, maximum_filter as mf
    S=np.maximum(gf(mf(G,(9,7),mode=('wrap','nearest')),(5,3),mode=('wrap','nearest'))*.985,G); S=np.where(Z>2.05,np.minimum(S,1.25*(1-sstep(2.05,2.72,Z))+.10+.22*sstep(2.74,3.05,Z)),S); S=np.where(Z<.10,np.minimum(S,G+.25),S)
    from scipy.interpolate import RegularGridInterpolator as RI; g=RI((np.r_[th,6.2832],z),np.vstack([S,S[:1]])); st=[]; n=26
    for sg in (1,-1):
        for i in range(n): zz=np.linspace(.03,3.05,46); a=(i/n*6.2832+sg*zz*.95)%6.2832; q=g(np.c_[a,zz]); st.append(tube(np.c_[q*np.cos(a),q*np.sin(a),zz],.017,4,caps=False))
    net=K.paint(join(st),(.90,.14,.07)); cl=revolve([(.20,2.70),(.23,2.71),(.23,2.82),(.20,2.83)],16); tg=K.panel(.95,.95,K.NN(6)).xf(M=rot_x(-.42)@rot_y(-.14),t=(.42,-.92,1.86)); bk=K.paint(Part(tg.V+[0,.012,0],tg.F),(.95,.92,.85)); return l+parts(K.D(('F_paint',net),('F_metal',K.flat(cl,'steel')),('N_paint',tg)))
def sixpack():
    l=[]; s=.655
    for i in range(6): x=(i%3-1)*1.22; y=-.61+(i//3)*1.22; l+=mv(parts(K.can(K.G(0,2,2),.9,3.2,1,soda=True,yaw=(-.16,.0,.18)[i%3])),t=(x,y,0),s=(s,)*3)
    def ring(p): x,d,z=p[...,0],p[...,1],p[...,2]; s_=rbox(p-np.array([0,0,1.86]),(1.86,1.24,.035),.03); 
    H=1.90; o=[]
    for i in range(6): x=(i%3-1)*1.22; y=-.61+(i//3)*1.22; o.append(revolve([(.50,H-.03),(.60,H-.045),(.615,H-.03),(.60,H-.015),(.50,H),(.49,H-.015),(.50,H-.03)],28).xf(t=(x,y,0)))
    for i in range(2): o.append(box(.10,.10,.012,.005).xf(t=((i-.5)*1.22,-.61,H-.02))); o.append(box(.10,.10,.012,.005).xf(t=((i-.5)*1.22,.61,H-.02)))
    for i in range(3): o.append(box(.10,.10,.012,.005).xf(t=((i-1)*1.22,0,H-.02)))
    return l+parts(K.D(('F_gloss',K.paint(join(o),(.93,.95,.96)))))
def chips():
    r=K.BAG(0); w,h,dp=2.9,3.3,1.25; q=rng(8); ph=q.uniform(0,6.28,9)
    def f(u,v,s):
        x=(u-.5)*2;y=(v-.5)*2; e=np.clip(1-np.abs(y)**4.5,0,1)**.62*np.clip(1-np.abs(x)**3.4,0,1)**.55; c=0
        for k in range(5): a=ph[k]; cx,cy=np.cos(a)*.95,np.sin(a)*.95; dl=np.arctan2(y-cy,x-cx); rr=np.hypot(x-cx,y-cy); c=c+.09*np.sin(dl*13+ph[(k+3)%9])*np.exp(-rr*1.7)
        c=c+.05*np.sin(x*16+ph[5]+y*3)*np.abs(y)**3; cr=.022*np.sin(u*w*26)*(np.abs(y)>.90); wd=1-.085*np.cos(y*1.57); return np.stack([x*w/2*wd,s*(dp/2*e*(1+c)+.012)+cr,v*h],-1)
    a=sheet(lambda u,v:f(u,v,-1),65,73); b=sheet(lambda u,v:f(u,v,1),33,37); b.F=b.F[:,::-1]; b.UV[:,0]=1-b.UV[:,0]; return parts({'C_foil':K.lay(join([a,b]),r)})
def pine(): return mv(parts(PR.pineapple(4,2)),rot_z(.6),s=(.80,.80,.60))
def box_(w,h,d,a,b,t,**k):
    o=K.carton(w,h,d,a,b,t,1,.045,**k); f=K.paint(box(w*.46,.008,.0).xf(t=(0,0,h+.004)),(.4,.35,.3)); return parts(o)
KIND=dict(eggs=(eggs,4.5,2.7),cheese=(cheese,3.9,2.2),bread=(bread,4.3,2.5),donuts=(donuts,4.2,1.75),soda=(lambda:parts(K.can(K.G(0,2,2),.9,3.0,2,soda=True)),1.8,3.0),can=(lambda:parts(K.can(K.G(2,2,2),.95,2.7,2)),1.9,2.7),ketchup=(ketchup,1.52,3.25),pbjar=(pbjar,2.08,2.5),jam=(jam,2.18,2.95),tub=(tub,2.86,2.35),tpack=(tpack,3.46,3.2),netbag=(netbag,3.4,2.35),sixpack=(sixpack,3.64,2.0),chips=(chips,2.7,3.2),pine=(pine,2.1,2.2),
 cereal=(lambda:box_(2.5,3.3,.95,K.G(0,5),K.G(1,5),K.G(0,5),tsub=(.05,.72,.95,1)),2.5,3.3),milk=(lambda:mv(parts(K.milk()),s=(.63,.63,.50)),1.58,3.2),pizza=(lambda:box_(3.2,3.2,.42,K.G(0,7),K.G(1,7),K.G(1,7),tsub=(.02,.90,.06,.94)),3.2,3.2))
if __name__=='__main__':
    want=sys.argv[1:] or list(KIND); fresh(); L=[(k,KIND[k][0]()) for k in want]; bpy.ops.wm.read_factory_settings(use_empty=True); MT.clear(); x=0;row=0; tot=0
    for k,l in L:
        P=np.vstack([q['P'] for q in l]); w=np.ptp(P[:,0]); n=sum(len(q['F']) for q in l); tot+=n; print(k,'tris',n,'size',np.round(np.ptp(P,axis=0),2),'x',np.round([P[:,0].min(),P[:,0].max()],2),'u',round(P[:,2].min(),2))
        if x+w>17: x=0;row+=1
        M=rot_z(-.10)
        for i,q in enumerate(l): p=Part(q['P']@M.T+[x+w/2,0,-row*5.2],q['F'],q['C'],UV=q['UV']); m=q['m'] if q['m']!='B_cheese' else 'B_wax2'; o=ob('%s%d'%(k,i),p,m); o.data.normals_split_custom_set_from_vertices((q['N']@M.T).tolist())
        x+=w+.7
    print('total',tot); f=K.paint(box(14,.1,14).xf(t=(9,5,-6)),(.30,.27,.25)); ob('w',f,'F_matte',False)
    for r_ in range(row+1): ob('fl%d'%r_,K.paint(box(14,4,.05).xf(t=(9,1.5,-r_*5.2-.06)),(.16,.16,.17)),'F_matte',False)
    world(k=.55); area(6,-15,16,22,8,5200,(1,.95,.88),(.75,0,0)); area(-12,-10,2,4,20,1300,(.8,.9,1),(1.2,0,-1.0)); h=5.2*(row+1); render('/tmp/pr.png',(8.6,-46,-row*2.6+3.6),(8.6,0,-row*2.6+1.7),1500,int(1500*h/18),math.degrees(2*math.atan(h/2/46)),40,'Standard')
