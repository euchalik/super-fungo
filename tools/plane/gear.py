# gear.py : (v1250, Eric: "The headphones are clipping and their scale doesn't match the size of people... I have no idea what these tube rope objects are.
# Use the headphones and its wire cord as a climbing object up the chair") two things anybody knows, at the size people have them (1 tile = 4 cm):
# seat 7: studio headphones, 19 cm, leaning on the backrest, their coiled cord up over the seat; window seat: a camera on the backpack, its leather strap up over the seat.
from mathutils.bvhtree import BVHTree
def gleather(n,c,r=.55): return metal(n,c,r,0,.010,16)
GM=dict(cream=lambda:metal('g_cream',(236,226,206),.36,0,.001),tan=lambda:gleather('g_tan',(176,106,58)),pipe=lambda:metal('g_pipe',(120,66,34),.5,0,0),brush=lambda:metal('g_brush',(208,206,202),.28,1,.003,60),cloth=lambda:metal('g_cloth',(34,34,40),.95,0,.02,40),gold=lambda:metal('g_gold',(226,178,84),.22,1,0),wire=lambda:metal('g_wire',(238,228,206),.46,0,.001),
  red=lambda:metal('g_red',(206,52,40),.4,0,0),silver=lambda:metal('g_silver',(205,206,208),.30,1,.002,70),leat=lambda:metal('g_leat',(34,33,36),.62,0,.030,13),blk=lambda:metal('g_blk',(26,26,30),.38,0,.001),ink=lambda:metal('g_ink',(240,240,240),.5,0,0))
GC={}
def gm(k):
    if k not in GC: GC[k]=GM[k]()
    return GC[k]
def gg(o,k): return giv(suv(o),gm(k))
def _seat(i):
    o=seatcol(i); T=BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); bpy.data.objects.remove(o); return T
def yb(T,x,z):                       # how deep the front of the backrest lies there
    h=T.ray_cast(V((x,-3,z)),V((0,1,0)))[0]; return h.y if h else 4.4
def ybm(T,x,z,w=.5):                 # the nearest it comes over a strip that wide, a little above and below too
    return min(yb(T,x+a,z+c) for a in (-w,-w/2,0,w/2,w) for c in (-.25,0,.25))
def tch(o,T): return len(BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]).overlap(T))
def ribbon(n,P,hw,ht,K=20):           # a flat band lying on what is behind it: its face turned to us going up, upward over the top
    rows=[]; N_=len(P)
    for i,p in enumerate(P):
        T=(P[min(N_-1,i+1)]-P[max(0,i-1)]).normalized(); nn=V((1,0,0)).cross(T).normalized(); w=T.cross(nn).normalized(); t=i/(N_-1); q=gflat(hw(t),ht); rows.append([p+(nn*math.cos(a)+w*math.sin(a))*q(t,a) for a in [2*math.pi*k/K for k in range(K)]])
    return smooth(grid(n,rows,True,[(k/K,i/(N_-1)) for i in range(N_) for k in range(K)],True))
def ztop(T,x,y):
    h=T.ray_cast(V((x,y,34)),V((0,0,-1)))[0]; return h.z if h else 28
def oval(n,prof,cx,cz,sg,ky=.90,kz=1.06,K=48):  # rings about the ear: (out from the head, radius)
    return loft(n,[[V((cx+sg*a,ky*r*math.cos(t),cz+kz*r*math.sin(t))) for t in [2*math.pi*k/K for k in range(K)]] for a,r in prof])
def gflat(hw,ht,p=5): return lambda t,a:1/((abs(math.cos(a))/ht)**p+(abs(math.sin(a))/hw)**p)**(1/p)
def gcoil(n,P,R,r,pitch,seg=13,K=6):
    P=[V(p) for p in P]; cum=[0]
    for a,b in zip(P,P[1:]): cum.append(cum[-1]+(b-a).length)
    L=cum[-1]; N=int(L/pitch*seg); out=[]; u=None
    for i in range(N+1):
        s=L*i/N; k=min(max(0,int(np.searchsorted(cum,s))-1),len(P)-2); f=(s-cum[k])/max(1e-6,cum[k+1]-cum[k]); p=P[k].lerp(P[k+1],f); T=(P[k+1]-P[k]).normalized(); u=(u-T*u.dot(T)).normalized() if u else (V((1,0,0))-T*T.x).normalized(); w=T.cross(u); a=2*math.pi*s/pitch; q=min(1,s/.5,(L-s)/.5); out.append(p+(u*math.cos(a)+w*math.sin(a))*R*q)
    return tube(n,out,lambda t:r,K)
if dt('gear'):
    # ---------- headphones
    T7=_seat(7); cx=S.sc(7); L=[]; cz=1.45
    for sg in (-1,1):
        x0=sg*1.18
        ring=[V((x0+sg*.26,.90*1.0*math.cos(t),cz+1.06*1.0*math.sin(t))) for t in [2*math.pi*k/56 for k in range(57)]]; o=tube('pad',ring,lambda t:.36,14,caps=False); L.append(gg(o,'tan'))
        L.append(gg(oval('grille',[(.30,.02),(.30,.72),(.36,.78)],x0,cz,sg),'cloth'))
        L.append(gg(oval('shell',[(.42,.60),(.44,1.22),(.52,1.29),(.66,1.30),(.70,1.27),(.72,1.22),(.76,1.22),(.79,1.26),(.90,1.22),(1.02,1.08),(1.08,.90),(1.09,.86)],x0,cz,sg),'cream'))
        L.append(gg(oval('plate',[(1.07,.87),(1.105,.84),(1.10,.60),(1.06,.55),(1.055,.02)],x0,cz,sg),'brush'))
        yk=[V((x0+sg*.78,1.30*math.cos(t),cz+1.50*math.sin(t))) for t in [math.pi*k/28 for k in range(29)]]; L.append(gg(tube('yoke',yk,lambda t:.10,10),'brush'))
        for s2 in (-1,1): L.append(gg(cyl('piv',(x0+sg*.78,s2*1.10,cz),(x0+sg*.78,s2*1.42,cz),.15,14),'brush'))
        L.append(gg(box('slide',(x0+sg*.74,0,3.28),(.08,.24,.42),.06,3),'brush')); L.append(gg(box('end',(x0+sg*.70,0,3.62),(.15,.44,.34),.10,4),'cream')); L.append(gg(cyl('dot',(x0+sg*.84,0,3.62),(x0+sg*.875,0,3.62),.11,14),'red' if sg>0 else 'cloth'))
    arc=[V((1.89*math.cos(t),0,3.62+1.46*math.sin(t)**.82)) for t in [math.pi*k/48 for k in range(49)]]
    L.append(gg(tube('band',arc,lambda t:1,20,gflat(.46,.10),up=(1,0,.01)),'cream')); inn=[V((1.68*math.cos(t),0,3.60+1.27*math.sin(t)**.82)) for t in [math.pi*(k+3)/54 for k in range(49)]]; L.append(gg(tube('bpad',inn,lambda t:1,16,lambda t,a:gflat(.44,.10+.13*math.sin(math.pi*t),2.6)(t,a),up=(1,0,.01)),'tan'))
    for s2 in (-1,1): L.append(gg(tube('pipe',[p+V((0,s2*.40,0))+(p-V((0,0,3.3))).normalized()*.10 for p in arc],lambda t:.035,6),'pipe'))
    HX,HY=cx-3.15,1.55; Z0=max(ztop(T7,HX+a,HY+b) for a in (-2,0,2) for b in (-.8,0,.8) if ztop(T7,HX+a,HY+b)<14); yaw=math.radians(20); best=0
    for k in range(0,45):                                   # it leans back until the band rests on the seat
        A=math.radians(k); y=HY+5.15*math.sin(A); 
        if y+.12+.46*math.cos(A)>=yb(T7,HX,Z0+5.1*math.cos(A)): break
        best=k
    A=math.radians(best); dz=0; ok=False
    for hy in np.arange(1.75,.4,-.09):
        for hx in (3.15,2.95,2.75):
            for le in (A,A*.6,A*.25):
                M=Matrix.Translation((cx-hx,hy,Z0+.02))@Matrix.Rotation(-le,4,'X')@Matrix.Rotation(yaw,4,'Z')
                for o in L: o.data.transform(M); o.data.update()
                low=min(v.co.z for o in L for v in o.data.vertices); dz=Z0+.06-low; D_=Matrix.Translation((0,0,dz))
                for o in L: o.data.transform(D_); o.data.update()
                if not any(tch(o,T7) for o in L): ok=True; print('clear at',round(hy,2),hx,round(math.degrees(le))); break
                for o in L: o.data.transform((D_@M).inverted()); o.data.update()
            if ok: break
        if ok: break
    assert ok
    top=M@V((0,0,5.14)); print('headphones lean',best,'cushion',round(Z0,2),'band top',[round(c,2) for c in (top.x,top.y,top.z+dz)])
    jack=M@V((1.95,-.95,.55)); jack.z+=dz; dn=(M.to_3x3()@V((.1,-.75,-.6))).normalized(); e=jack+dn*.55; L.append(gg(cyl('strain',jack-dn*.1,e,.16,12,.09),'blk'))
    fl=Z0+.40; path=[e,e+dn*.25,V((cx-.75,.35,fl+.02)),V((cx-.10,.72,fl)),V((cx+.12,ybm(T7,cx,13.2)-.75,fl+.42)),V((cx+.05,ybm(T7,cx,14.3)-.45,Z0+2.4))]+[V((cx+.13*math.sin(z*.9),ybm(T7,cx,z)-.42,z)) for z in (16.5,19,21.5,24,26)]
    Q=lp(path,260); n0=10; L.append(gg(tube('lead',Q[:n0+1],lambda t:.08,8),'wire')); L.append(gg(gcoil('coil',Q[n0:],.27,.078,.215),'wire'))
    ov=lambda x,y,d: V((x,y,max(ztop(T7,x+a,y+b_) for a in (-.2,0,.2) for b_ in (-.3,0,.3))+d))
    up=lp([Q[-1],V((cx+.05,ybm(T7,cx,26.8)-.24,26.8)),V((cx+.05,ybm(T7,cx,27.4)-.22,27.6)),ov(cx+.2,5.9,.14),ov(cx+.9,6.75,.12),ov(cx+1.9,6.5,.20)],70); L.append(gg(tube('lead2',up,lambda t:.08,8),'wire'))
    d=(up[-1]-up[-4]).normalized(); d.z=0; d.normalize(); a=up[-1]; a=V((a.x,a.y,max(ztop(T7,a.x+d.x*k,a.y+d.y*k) for k in (0,.4,.8,1.4))+.19)); L.append(gg(cyl('jk1',a-d*.05,a+d*.25,.10,12,.16),'blk')); L.append(gg(cyl('jk2',a+d*.25,a+d*.80,.17,18),'cream')); L.append(gg(cyl('jk3',a+d*.80,a+d*1.42,.085,14),'gold')); L.append(gg(sphere('jk4',a+d*1.46,.095,seg=12),'gold')); [L.append(gg(cyl('jk5',a+d*k,a+d*(k+.05),.089,14),'blk')) for k in (1.05,1.24)]
    own(L,'gear',1.,1.25); [o.__setitem__('hi','aisle') for o in L]
    # ---------- the camera on the backpack
    T8=_seat(8); cx=S.sc(8); C=[]; k_=1.12
    C.append(gg(box('cbody',(0,0,1.12),(1.76,.46,.98),.16,4),'leat')); C.append(gg(box('cbase',(0,0,.10),(1.77,.47,.11),.09,3),'silver')); C.append(gg(box('ctop',(0,0,2.30),(1.77,.47,.32),.13,4),'silver')); C.append(gg(prism('hump',[(-.72,2.50),(.72,2.50),(.44,2.92),(-.44,2.92)],-.50,.40,.07,3),'silver')); C.append(gg(box('shoe',(0,.02,2.95),(.24,.22,.03),.015,2),'blk')); C.append(gg(box('grip',(-1.42,-.50,1.12),(.26,.20,.90),.16,4),'leat'))
    def ring(n,prof,m,K=56,kn=0): C.append(gg(loft(n,[[V((.22+r*(1+(kn if (k%2) and f else 0))*math.cos(2*math.pi*k/K),-y,1.18+r*(1+(kn if (k%2) and f else 0))*math.sin(2*math.pi*k/K))) for k in range(K)] for y,r,f in prof],caps=False),m))
    ring('mount',[(.44,1.02,0),(.56,1.02,0),(.58,.98,0),(.58,.80,0)],'silver'); ring('barrel',[(.55,.90,0),(.78,.90,0),(.80,.86,0)],'blk'); ring('knurl',[(.79,.86,0),(.81,.93,1),(1.08,.93,1),(1.10,.86,0)],'blk',72,.035); ring('front',[(1.09,.86,0),(1.12,.88,0),(1.28,.88,0),(1.31,.85,0),(1.31,.78,0),(1.18,.66,0),(1.10,.60,0)],'blk'); ring('trim',[(1.115,.884,0),(1.15,.892,0),(1.165,.884,0)],'silver')
    gl=bpy.data.materials.new('g_glass'); gl.use_nodes=True; b=gl.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.020,.030,.075,1); b.inputs['Roughness'].default_value=.05; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Tint'].default_value=(.70,.55,1,1); C.append(giv(suv(loft('glass',[[V((.22+.62*s*math.cos(2*math.pi*k/40),-1.10-.12*(1-s*s),1.18+.62*s*math.sin(2*math.pi*k/40))) for k in range(40)] for s in (1,.9,.75,.55,.35,.15,.03)])),gl))
    def dial(x,y,z,r,h,m): K=36; C.append(gg(loft('dial',[[V((x+r*s*(1+(.05 if k%2 and f else 0))*math.cos(2*math.pi*k/K),y+r*s*(1+(.05 if k%2 and f else 0))*math.sin(2*math.pi*k/K),z+q)) for k in range(K)] for s,q,f in ((1,0,1),(1,h*.85,1),(.93,h,0),(.05,h,0))]),m))
    dial(1.12,.02,2.60,.33,.20,'silver'); dial(-1.02,.10,2.60,.27,.15,'blk'); C.append(gg(cyl('btn',(-1.38,-.10,2.58),(-1.38,-.10,2.74),.14,18),'silver')); C.append(gg(cyl('btn2',(-1.38,-.10,2.73),(-1.38,-.10,2.77),.085,14),'red'))
    C.append(gg(box('win',(1.28,-.48,2.22),(.20,.03,.11),.02,2),'blk')); C.append(gg(cyl('lamp',(-.98,-.45,2.24),(-.98,-.50,2.24),.075,14),'gold'))
    for sg in (-1,1): C.append(gg(cyl('lug',(sg*1.72,0,2.22),(sg*1.92,0,2.22),.07,10),'silver')); C.append(gg(tube('sring',[V((sg*1.93,.17*math.cos(t),2.13+.17*math.sin(t))) for t in [2*math.pi*k/20 for k in range(21)]],lambda t:.03,7,caps=False),'silver'))
    KX,KY=cx-2.4,1.72; PK=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('grp')=='pack']
    pz=[]; dgq=bpy.context.evaluated_depsgraph_get()
    for o in PK:
        BT=BVHTree.FromObject(o,dgq)
        for a in np.linspace(-1.9,1.9,9):
            for b_ in np.linspace(-.45,.45,4):
                h=BT.ray_cast(V((KX+a,KY+b_,22)),V((0,0,-1)))[0]
                if h: pz.append(h.z)
    KZ=max(pz) if pz else 15.05; print('camera stands at',round(KZ,2),len(pz)); yw=math.radians(9); M=Matrix.Translation((KX,KY,KZ-.03))@Matrix.Rotation(yw,4,'Z')@Matrix.Scale(k_,4)
    for o in C: o.data.transform(M); o.data.update()
    SL=[]; lr=M@V((1.95,0,2.0)); ll=M@V((-1.95,0,2.0))
    def strapp(n,pts,seed,tail=0):
        P=lp(pts,120); hw=(lambda t:.44) if tail else (lambda t:.13+.35*gsst(.05,.13,t)); ln=sum((b-a).length for a,b in zip(P,P[1:])); h=int(ln*70); w=640; y,x=np.mgrid[:h,:w].astype(np.float32); u=x/w; C_=np.ones((h,w,3),np.float32)*np.array((150,84,44),np.float32)*(1+.05*rn(h,w,200,160,seed)+.03*rn(h,w,5,14,seed+1))[:,:,None]; H=.0012*rn(h,w,4,10,seed+2)
        for u0 in (.236,.764):
            d=np.abs(u-u0); s=(d<.0046)&(((y/70)%.26)<.17); C_[s]=(240,222,186); H[s]+=.012; e=(d>.0075)&(d<.012); C_[e]*=.72
        o=ribbon(n,P,hw,.055); giv(o,pmat('strap'+n,C_.clip(0,255),H,.5,bump=1.0)); tubeuv(o,2.0,ln); return o
    gsst=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a)))); b8=lambda x,z,d=.20: V((x,ybm(T8,x,z)-d,z)); tp=lambda x,y,d=.17: V((x,y,max(ztop(T8,x+a,y+b_) for a in (-.5,-.25,0,.25,.5) for b_ in (-.3,0,.3))+d))
    zs=[19.2,20.5,22,23.5,25,26.2]; x1=cx; SL.append(strapp('sr',[lr,lr+V((.12,0,.55))]+[b8(x1,z) for z in zs]+[b8(x1,27.3,.18),tp(x1,5.7,.14),tp(x1,6.6),tp(x1,7.5),V((x1,8.75,27.2))],210))
    x2=cx-1.35; SL.append(strapp('sl',[ll,ll+V((-.10,.1,.55))]+[b8(ll.x+(x2-ll.x)*f_,z) for z,f_ in zip([19.0]+zs[1:],(.10,.27,.48,.68,.85,.96))]+[b8(x2,27.3,.18),tp(x2,5.7,.14),tp(x2,6.6),tp(x2,7.5),V((x2,8.75,27.2))],220))
    # the slider on the right-hand strap, and the strap's loose end hanging from it beside the camera
    bk=b8(x1,19.7,.20); C.append(gg(box('bk',(bk.x,bk.y,19.7),(.60,.085,.30),.06,3),'brush')); C.append(gg(cyl('bkb',(bk.x-.5,bk.y-.10,19.7),(bk.x+.5,bk.y-.10,19.7),.055,10),'blk'))
    SL.append(strapp('tail',[V((x1+.02,min(bk.y-.12,ybm(T8,x1,z)-.22),z)) for z in (19.5,18.6,17.4,16.3,max(15.4,KZ+.3))][::-1],230,1))
    own(C+SL,'gear',1.,1.25); [o.__setitem__('hi','aisle') for o in C+SL]
    # nothing may cut into anything: against the belts, the pack and the seat
    dgq=bpy.context.evaluated_depsgraph_get()
    for nm,LL,TT in (('phones',L,T7),('camera',C,T8),('strap',SL,T8)):
        for o in LL:
            n_=len(BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]).overlap(TT)); 
            if n_: print('  touches the seat:',nm,o.name,n_)
