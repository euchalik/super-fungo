# roof.py : (v1251, Eric: "The cabin needs a physical roof where the baggage and seatbelt signs are above... Swing is important and an open bins would be fun. Swinging = lasso")
# The ceiling over the front row: bins he can walk in (left and middle, doors up), a shut one by the window, their undersides for his lasso, what lies in them,
# a puffer jacket whose sleeve hangs out (the way up), and the housings of the seat-belt signs. Numbers from spec.py (BIN). Built in the cabin's own place, group 'roof'.
RM=dict(white=((238,240,243),.38,0,.001),inn=((104,122,164),.8,0,.006),trim=((164,171,186),.35,.6,.001),dark=((44,48,60),.45,0,.002),lamp=((250,248,240),.3,0,0),brush=((206,206,206),.28,1,.003),
  teal=((36,150,150),.36,0,.002),teald=((22,96,100),.45,0,.001),rose=((222,128,138),.6,0,.002),cream=((244,232,206),.6,0,.002),rib=((150,44,66),.5,0,.002),puff=((226,84,52),.42,0,.004),knit=((70,40,44),.9,0,.03),lining=((250,190,92),.6,0,.003),
  tan=((166,98,52),.52,0,.012),tand=((96,52,28),.5,0,.006),gold=((222,176,86),.25,1,.001),tweed=((92,70,58),.85,0,.02),mat=((132,92,190),.8,0,.008),matd=((86,56,140),.8,0,.004),red=((206,54,44),.4,0,0),blue=((52,96,178),.5,0,0))
RC={}
def rm(k):
    if k not in RC: c,r,m,n=RM[k]; RC[k]=metal('rf_'+k,c,r,m,n,18)
    return RC[k]
R_=[]
def put(o,k,wt=1): o=giv(suv(o),rm(k)); o['wt']=wt; R_.append(o); return o
def glow(o,c,e):
    m=bpy.data.materials.new('rf_glow'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*lin(c),1); b.inputs['Emission Strength'].default_value=e; o=giv(suv(o),m); o['wt']=.3; R_.append(o); return o
Y0_,Y1_=-2.8,9.4; ZU,ZF,ZC=38.0,39.0,47.0
mir=lambda P,c: [(2*c-x,z) for x,z in P][::-1]
def slabp(n,prof,k,y0=Y0_,y1=Y1_,bev=.10,wt=1): return put(prism(n,prof,y0,y1,bev,3),k,wt)
FL=[(-3.4,38.10),(26,37.95),(31.5,38.10),(33.8,38.62),(34.65,39.25),(34.7,39.62),(34.35,39.70),(33.9,39.45),(33.2,39.0),(-3.4,39.0)]
CE=[(-3.4,47.0),(31.6,47.0),(33.2,47.2),(33.9,47.7),(33.2,48.5),(-3.4,48.7)]
def door(hx,sg,open_=True):             # the lid, hinged at the top, swung up under the ceiling
    P=[(0,0),(.62,-1.0),(.95,-3.2),(.95,-5.2),(.60,-7.0),(.25,-7.55)]; Q=[tuple(p) for p in lp([(a,0,b) for a,b in P],22)]; out=[]; A=math.radians(87) if open_ else 0
    rows=[]
    for y,d in ((Y0_+.15,.10),(Y0_+.25,0),(Y1_-.25,0),(Y1_-.15,.10)):
        up=[];dn=[]
        for i,q in enumerate(Q):
            a=Q[max(0,i-1)]; b=Q[min(len(Q)-1,i+1)]; tx,tz=b[0]-a[0],b[2]-a[2]; l=math.hypot(tx,tz); nx,nz=-tz/l,tx/l; th=.17-d
            for s_,L in ((1,up),(-1,dn)): x,z=q[0]+nx*th*s_,q[2]+nz*th*s_; x,z=x*math.cos(A)-z*math.sin(A),x*math.sin(A)+z*math.cos(A); L.append(V((hx+sg*x,y,47.42+z)))
        rows.append(up+dn[::-1])
    o=loft('door',rows); put(o,'white'); c=lambda x,z:(x*math.cos(A)-z*math.sin(A),x*math.sin(A)+z*math.cos(A)); a,b=c(.62,-6.8); p=(hx+sg*a,3.3,47.42+b-.22); put(box('latch',p,(.42,1.3,.09),.06,3),'dark',.6); put(box('latch2',(p[0],3.3,p[2]-.08),(.22,.9,.05),.04,2),'brush',.5)
    for y in (0.,6.6): put(cyl('gas',(hx-sg*.6,y,46.9),(hx+sg*3.2,y,47.42+c(.9,-3.4)[1]-.18),.09,10),'brush',.5)       # the struts that hold it up
def inside(x0,x1):                      # the far side of a bin: ribbed panel, a warm strip of light, a rail
    put(box('back',((x0+x1)/2,Y1_,43),((x1-x0)/2,.14,4.1),.05,2),'inn'); n=int((x1-x0)//4)
    for k in range(n+1): x=x0+.5+(x1-x0-1)*k/n; put(box('rib',(x,Y1_-.20,43),(.16,.10,3.9),.08,2),'inn',.8)
    put(box('rail',((x0+x1)/2,Y1_-.34,40.3),((x1-x0)/2-.4,.07,.16),.06,2),'trim',.6); glow(box('led',((x0+x1)/2,Y1_-.55,46.86),((x1-x0)/2-.8,.22,.07),.05,2),(255,226,180),3)
# ---- left bin
slabp('floorL',FL,'white'); slabp('ceilL',CE,'white'); inside(2,33.4); door(33.7,1); put(box('sideL',(-.62,3.3,43),(2.66,6.12,4.2),.06,2),'inn')      # (v1251) solid to the wall: there was a gap he could get out by
# ---- middle bin, a door on either side
m0=[(x-mxx,z) for mxx in (0,) for x,z in FL]; MX=82.; rgt=[(MX+(x-10.0),z) for x,z in FL if x>2]; lft=mir(rgt,MX); und=[p for p in lft if p[1]<39.0 or p[0]<MX-20]; 
FM=[(MX-(x-10.0),z) for x,z in FL[1:9]]; FM=[(MX+(x-10.0),z) for x,z in FL[1:9]]+[(MX-(x-10.0),z) for x,z in FL[1:9]][::-1]; slabp('floorM',FM,'white')
CM=[(MX+(x-10.0),z) for x,z in CE[1:5]]+[(MX-(x-10.0),z) for x,z in CE[1:5]][::-1]; slabp('ceilM',CM,'white'); inside(MX-23.6,MX+23.6); door(MX+23.7,1); door(MX-23.7,-1)
# ---- the shut one by the window
RP=[(162.3,37.95),(134,37.95),(131,38.25),(129.4,39.3),(128.9,41.5),(129.0,44.6),(129.9,47.2),(131.2,48.5),(162.3,48.7)]; RPs=[(p[0],p[2]) for p in lp([(a,0,b) for a,b in RP[1:8]],40)]
o=loft('shut',[[V((x+(0 if x>160 else d*(1 if x<140 else 0)),y,z+(d if z<40 else -d if z>46 else 0))) for x,z in [RP[0]]+RPs+[RP[-1]]] for y,d in ((Y0_,.55),(Y0_+.08,.30),(Y0_+.30,.08),(Y0_+.62,0),(Y1_,0))]); put(o,'white')
fr=[V((a,Y0_-.02,b)) for a,b in rrect(146,43.2,13.6,3.6,1.3,8)]; fr.append(fr[0]); put(tube('frame',fr,lambda t:.10,8),'trim',.5); put(box('plate',(152.5,Y0_-.04,41.0),(2.0,.06,.62),.05,2),'trim',.6)
for x0_,s_ in ((133.2,1),): put(box('hinge',(x0_,Y0_-.03,46.9),(.8,.06,.12),.04,2),'brush',.4)
# ---- the undersides: reading lamps, air nozzles, a seam; signs' housings
for i in range(9):
    x=S.PX[i]; put(box('psu',(x,4.6,37.93),(4.6,1.9,.09),.08,3),'trim',.8)
    for dx in (-2.6,-.9,.9,2.6):
        lens=abs(dx)<1; put(lathe('ringl',(x+dx,4.6,37.84),[(.30,0),(.62,0),(.74,-.06),(.70,-.20),(.42,-.24),(.30,-.12)],26),'dark' if not lens else 'brush',.6)
        if lens: glow(lathe('lens',(x+dx,4.6,37.78),[(0,-.10),(.30,-.08),(.40,-.02),(.40,.02)],20),(255,232,190),5)
        else: put(lathe('noz',(x+dx,4.6,37.78),[(0,-.30),(.16,-.30),(.30,-.16),(.34,0)],18),'inn',.5)
for i in (1,4,7): x=S.PX[i]; put(box('sign',(x,8.6,36.85),(3.95,.36,1.12),.18,4),'dark',.8); put(box('signt',(x,8.2,36.85),(3.78,.04,.96),.03,2),'trim',.5); [put(box('signa',(x+a,8.6,37.95),(.3,.25,.2),.05,2),'brush',.3) for a in (-2.6,2.6)]
x=140.5; put(box('signc',(x,Y0_-.10,43.6),(3.95,.14,1.12),.10,3),'dark',.8); put(box('signd',(x,Y0_-.26,43.6),(3.78,.04,.96),.03,2),'trim',.5)
# ---- what is in them
def shellbox(n,x0,x1,y0,y1,z0,z1,k,bev=.7,ribs=0,rk=None,wt=1.2):
    c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); h=((x1-x0)/2,(y1-y0)/2,(z1-z0)/2); put(box(n,c,h,bev,6),k,wt)
    for q in range(ribs): x=x0+bev+.5+(x1-x0-2*bev-1)*q/(ribs-1); put(tube('rb',[V((x,y0-.01,z0+bev)),V((x,y0-.05,c[2])),V((x,y0-.01,z1-bev))],lambda t:.13,8),rk or k,.5); put(tube('rbt',[V((x,y0+bev,z1)),V((x,c[1],z1+.0)),V((x,y1-bev,z1))],lambda t:.10,8),rk or k,.4)
shellbox('case1',7.2,16.8,.4,7.4,39.12,41.95,'teal',.75,7); put(tube('zip1',[V((a,b,40.55)) for a,b in rrect(12,3.9,4.83,3.53,.75,8)]+[V((16.83,3.9,40.55))][:0]+[V((rrect(12,3.9,4.83,3.53,.75,8)[0][0],rrect(12,3.9,4.83,3.53,.75,8)[0][1],40.55))],lambda t:.10,8),'teald',.5)
put(tube('hd1',lp([(10.4,.35,40.55),(10.6,-.25,40.55),(12,-.42,40.55),(13.4,-.25,40.55),(13.6,.35,40.55)],20),lambda t:.15,10),'dark',.5); [put(cyl('wh',(17.05,y,39.55),(17.05,y+.4,39.55),.42,18),'dark',.4) for y in (.9,6.4)]
TG=[V((9.2,-.15,40.0)),V((10.2,-.22,39.6))]; put(box('tag1',(9.3,-.10,40.25),(.42,.04,.62),.05,2),'red',.6); put(box('tag2',(9.3,-.15,40.15),(.30,.01,.36),.0,1),'cream',.4)
k0_=len(R_); put(lathe('hat',(24,3.6,39.03),[(0,0),(2.9,0),(3.0,.08),(3.0,3.2)],56),'rose',1.2); put(lathe('hatl',(24,3.6,39.03),[(3.16,2.9),(3.2,2.95),(3.2,3.72),(3.08,3.88),(0,3.92)],56),'cream',1.2); put(lathe('hatr',(24,3.6,39.03),[(3.03,1.25),(3.06,1.3),(3.06,1.85),(3.03,1.9)],56),'rib',.6)
for sg in (-1,1): put(tube('bow',lp([(24,.50,40.6),(24+sg*.8,.30,41.25),(24+sg*1.65,.22,41.1),(24+sg*1.55,.24,40.35),(24+sg*.7,.34,40.35),(24,.50,40.6)],30),lambda t:1,10,lambda t,a:1/((abs(math.cos(a))/.06)**4+(abs(math.sin(a))/.34)**4)**.25,up=(0,0,1)),'rib',.6); put(tube('bowt',lp([(24,.46,40.6),(24+sg*.55,.40,39.9),(24+sg*.9,.36,39.25)],14),lambda t:1,10,lambda t,a:1/((abs(math.cos(a))/.05)**4+(abs(math.sin(a))/.28)**4)**.25,up=(1,0,0)),'rib',.5)
put(sphere('knot',(24,.36,40.6),.24,(1,.8,1),14),'rib',.3)
for o in R_[k0_:]: o.data.transform(Matrix.Translation((0,0,39.03))@Matrix.Diagonal((1,1,.755,1))@Matrix.Translation((0,0,-39.03))); o.data.update()      # he can hop onto it: 3 tiles
# a beach towel dropped on the edge, its end hanging down in front: the way up. Terry, woven stripes, a fringe
def towel(x0,w):
    # (v1251, Eric: "The scarf up to the bin should be on the right not the center ... it makes no sense to climb through the underside vs the open compartment") thrown over the
    # raised lid of the first bin, beside its opening: he climbs it past the edge of the floor and steps in at the side
    P=lp([(0,2.2,48.42),(0,.4,48.42),(0,-1.6,48.42),(0,-2.62,48.38),(0,-3.0,48.02),(0,-3.08,47.0),(0,-3.10,44.5),(0,-3.06,41.0),(0,-3.10,37.5),(0,-3.06,34.0),(0,-3.08,31.4),(0,-3.10,29.75)],200); L=sum((b-a).length for a,b in zip(P,P[1:])); nx=40; rows=[]; uv=[]; s_=0
    lidz=lambda x: float(np.interp(x-33.7,[0,2.3,4.5,5.6,6.7,7.6],[-.20,-.02,0,-.12,-.42,-.85]))
    for r,p in enumerate(P):
        s_+=0 if r==0 else (p-P[r-1]).length; hg=min(1,max(0,(47.6-p.z)/7)); dn=min(1,max(0,(p.z-44.5)/3)); row=[]
        for c in range(nx+1):
            u=c/nx-.5; x=x0+u*w*(1-.05*hg)+.10*hg*math.sin(p.z*.5); f=(.03+.34*hg)*(math.sin(u*2*math.pi*1.7+.7+.05*p.z)+.45*math.sin(u*2*math.pi*3.4+2+.11*p.z)); row.append(V((x,p.y-(f+.28*hg if p.z<47.9 else 0),p.z+lidz(x)*dn))); uv.append((c/nx,1-s_/L))
        rows.append(row)
    h,wd=int(L*70),int(w*70); y,x=np.mgrid[:h,:wd].astype(np.float32); t=(h-y)/70; C=np.ones((h,wd,3),np.float32)*np.array((246,238,220),np.float32)      # t: from the hidden end to the hanging hem
    e=L-t
    for a,b,c in ((.55,.95,(232,98,70)),(1.5,3.1,(30,146,150)),(3.35,3.6,(246,190,84)),(5.0,6.6,(232,98,70)),(6.85,7.1,(30,146,150)),(8.5,10.1,(246,190,84)),(10.35,10.6,(232,98,70)),(12,13.6,(30,146,150)),(15.5,17,(232,98,70)),(17.25,17.5,(246,190,84)),(19,20.6,(30,146,150))): C[(e>a)&(e<b)]=c
    edge=np.minimum(x,wd-x)/70; n=rn(h,wd,2.2,2.2,31); C*=(1+.085*n+.03*rn(h,wd,30,30,32))[:,:,None]; C[(edge<.10)]*=.86; H=.006*n+.006*(edge<.10)
    o=grid('towel',rows,False,uv); giv(o,pmat('towel',C.clip(0,255),H,.95,bump=1.4,sheen=.35)); o['sheet']=1; o['sw']=w; o['sh']=L; mod(o,'SOLIDIFY',thickness=.15,offset=0); smooth(o); o['wt']=1.5; R_.append(o)
    for c in range(0,nx+1): p=rows[-1][c]; k=default_rng(c); put(tube('fr',[p+V((0,0,.1)),p+V((k.uniform(-.05,.05),0,-.3)),p+V((k.uniform(-.09,.09),k.uniform(-.05,.05),-.72))],lambda t:.055*(1-.3*t),5),'cream',.35)
    return o
towel(38.2,4.4)
# a ukulele case against the back
def uke(inset,y):
    out=[]
    for k in range(120):
        t=k/120*2*math.pi; c,s_=math.cos(t),math.sin(t); u=(c+1)/2; w=np.interp(u,[0,.03,.12,.24,.36,.44,.55,.62,.70,.80,.95,1],[.0,1.0,2.15,2.55,2.05,1.78,2.0,1.95,1.25,1.0,1.0,.0]) if 0 else None
        out.append((u,s_))
    xs=np.linspace(0,1,70); wd=np.interp(xs,[0,.015,.05,.12,.22,.32,.41,.50,.58,.66,.74,.97,.99,1],[0,.9,1.7,2.35,2.62,2.35,1.82,1.90,1.95,1.55,1.05,1.0,.75,0]); wd=np.convolve(np.pad(wd,3,mode='edge'),np.ones(7)/7,'valid'); wd[0]=wd[-1]=0
    P=[(x,w) for x,w in zip(xs,wd)]+[(x,-w) for x,w in zip(xs[::-1],wd[::-1])][1:-1]; cz=39.0+2.66
    return [V((62.5+14.2*x+(inset if x<.5 else -inset)*(1-min(1,abs(w)/.8)),y,cz+(w-math.copysign(min(inset,abs(w)),w)))) for x,w in P]
o=loft('uke',[uke(i_,y) for y,i_ in ((6.7,.55),(6.55,.30),(6.62,.12),(6.85,0),(8.5,0),(8.8,.2),(8.85,.5))]); put(o,'tweed',1.2); q=uke(-.03,7.6); q.append(q[0]); put(tube('ukez',q,lambda t:.09,8),'gold',.5)
put(tube('ukeh',lp([(68.3,7.4,43.4),(68.5,7.3,43.95),(69.6,7.3,44.05),(70.7,7.3,43.95),(70.9,7.4,43.4)],18),lambda t:.13,10),'tand',.4); [put(box('ukel',(x,6.72,43.25),(.26,.10,.30),.05,2),'gold',.3) for x in (66.2,73.5)]
# an old leather suitcase with belts and stickers
k1_=len(R_); put(box('old',(88,3.6,41.05),(5.0,2.5,1.98),.42,5),'tan',1.6); put(tube('oldz',[V((a,1.08,b)) for a,b in rrect(88,41.05,4.75,1.72,.35,6)]+[V((rrect(88,41.05,4.75,1.72,.35,6)[0][0],1.08,rrect(88,41.05,4.75,1.72,.35,6)[0][1]))],lambda t:.05,6),'cream',.4)
for x in (85.2,90.8): put(box('belt',(x,3.6,41.05),(.42,2.58,2.04),.10,3),'tand',.8); put(box('buck',(x,.98,41.7),(.52,.05,.40),.04,2),'gold',.4); put(box('buci',(x,.94,41.7),(.30,.05,.20),.03,2),'tand',.3)
for x,z in ((83.35,39.4),(92.65,39.4),(83.35,42.7),(92.65,42.7)): put(box('corn',(x,1.3,z),(.42,.30,.40),.16,3),'tand',.4)
put(tube('oldh',lp([(86.9,1.0,42.55),(87.0,.55,42.35),(88,.42,42.2),(89.0,.55,42.35),(89.1,1.0,42.55)],18),lambda t:.16,10),'tand',.4)
def disc(x,z,r,k,y=1.085): put(loft('stk',[[V((x+r*s*math.cos(2*math.pi*i/30),y-.012*(1 if s<1 else 0),z+r*s*math.sin(2*math.pi*i/30))) for i in range(30)] for s in (1,.97,.02)]),k,.5)
disc(87.2,40.5,.72,'blue'); disc(87.2,40.5,.50,'cream',1.06); disc(89.2,40.7,.58,'red'); put(box('stk2',(88.3,1.07,39.85),(.62,.015,.30),.0,1),'teal',.4)
for o in R_[k1_:]: o.data.transform(Matrix.Translation((0,0,39.05))@Matrix.Diagonal((1,1,.745,1))@Matrix.Translation((0,0,-39.05))); o.data.update()
# a rolled mat, its coil toward us
sp=[V((100.3+(.16+1.12*t)*math.cos(t*2*math.pi*4.5),0,40.32+(.16+1.12*t)*math.sin(t*2*math.pi*4.5))) for t in np.linspace(0,1,220)]
rows=[]
for y in (.2,8.4): rows.append([p+V((0,y,0)) for p in sp])
o=grid('mat',rows); mod(o,'SOLIDIFY',thickness=.17,offset=0); smooth(o,50); put(o,'mat',1.2)
for y in (2.0,6.4): put(tube('matb',[V((100.3+1.36*math.cos(a),y,40.36+1.33*math.sin(a))) for a in [2*math.pi*k/40 for k in range(41)]],lambda t:.09,8),'matd',.3)
# the bins' end panels: shut from outside, they open round him as he steps in (build.js, uDs). Their own set 'lid', out of the way of the light while the rest is baked
N0_=len(R_)
JL=[(33.75,38.62),(34.55,39.35),(34.75,41.2),(34.72,43.6),(34.35,45.9),(33.9,47.6),(33.2,48.55)]
def endp(n,prof,cx_,w_):
    k=len(R_); rows=[]; P_=[tuple(p) for p in prof]; c_=(sum(p[0] for p in P_)/len(P_),43.3)
    def ins(d): return [((x+(d if x<c_[0] else -d)*(1 if abs(x-c_[0])>8 else 0)),z+(d if z<c_[1] else -d)*(1 if abs(z-c_[1])>3.8 else (z-c_[1])/3.8*(1 if z<c_[1] else 1)*(1 if z<c_[1] else 1)*0)) for x,z in P_]
    put(loft(n,[[V((x,y,z)) for x,z in ins(d)] for y,d in ((Y0_-.34,.42),(Y0_-.30,.20),(Y0_-.16,.05),(Y0_-.03,0))]),'white')
    fr=[V((a,Y0_-.35,b)) for a,b in rrect(cx_,43.4,w_,3.55,1.3,8)]; fr.append(fr[0]); put(tube('frame',fr,lambda t:.10,8),'trim',.6)
    for x in np.arange(cx_-w_+3.2,cx_+w_-2.9,3.2): put(box('groove',(x,Y0_-.335,43.4),(.05,.03,2.7),.02,1),'trim',.5)
    put(box('plate',(cx_,Y0_-.38,39.0 if 0 else 38.95),(2.0,.05,.42),.05,2),'trim',.5)
    for o in R_[k:]: o['grp']=n
endp('lidL',[(-3.4,38.0),(26,37.9),(31.5,38.05)]+JL+[(-3.4,48.75)],17.4,14.6)
JM=[(x-10.0,z) for x,z in [(31.5,38.05)]+JL]; endp('lidM',[(MX+a,z) for a,z in JM]+[(MX-a,z) for a,z in JM][::-1],MX,22.6)
LID=R_[N0_:]
for o in R_: o.data.transform(Matrix.Translation((0,4.0,0))); o.data.update()      # everything 4 further in: its middle over the seat tops he walks on
for o in R_:
    q_=o in LID; o['hi']='lid' if q_ else 'roof'; o['ref']=1; o['thin']=1.; o['far']=0; o.hide_render=q_
    if not q_: o['grp']='roof'
# light inside the bins, for the bake only
for n,x,w in (('binA',18,28),('binB',82,44)):
    a=bpy.data.lights.new(n,'AREA'); a.shape='RECTANGLE'; a.size=w; a.size_y=1.2; a.energy=520; a.color=(1,.86,.64); ao=bpy.data.objects.new(n,a); bpy.context.scene.collection.objects.link(ao); ao.location=(x,11.6,46.6); ao.rotation_euler=(math.radians(-28),0,0)
print('roof parts',len(R_),'faces',sum(len(o.data.polygons) for o in R_))
