"""Eric's own kitchen, behind the bouquet (v1272), from his five photos: dimpled white tile lit from under the cabinets, glossy uppers, frosted pair over the
sink, dark straight-grain drawers with little steel tabs, the dishwasher, his wine, espresso machine, faucet. 1 inch = 1.5 tiles, u = 0 is the table top, d = away."""
import numpy as np, math
from meshlib import *; from meshlib import densify
G={}
def add(m,p,c=None):
    p=p.copy(); p.C=np.broadcast_to(np.array(c if c is not None else (1,1,1),float),(len(p.V),3)).copy(); G.setdefault(m,[]).append(p)
def grid(o,a,b,na,nb,flip=False):
    """a flat patch o + s a + t b, cut fine enough to hold the light"""
    o,a,b=map(lambda v:np.array(v,float),(o,a,b)); p=sheet(lambda s,t:o+s[...,None]*a+t[...,None]*b,na+1,nb+1); p.F=p.F[:,::-1] if flip else p.F; return p
def slab(x0,x1,d0,d1,u0,u1,bv=.25,st=6.):
    """a box with soft edges whose faces are cut into cells about st wide"""
    c=np.array([(x0+x1)/2,(d0+d1)/2,(u0+u1)/2]); H=np.array([x1-x0,d1-d0,u1-u0])/2; bv=min(bv,H.min()*.9); o=[]
    for ax in range(3):
        a1,a2=(ax+1)%3,(ax+2)%3
        for sg in (-1,1):
            def ls(h): n=max(1,int(round(2*(h-bv)/st))); e=[] if bv<.12 else [h-bv*.45]; return np.r_[-h,[-v for v in e],np.linspace(-(h-bv),h-bv,n+1),e,h]
            A,B=np.meshgrid(ls(H[a1]),ls(H[a2]),indexing='ij'); q=np.zeros(A.shape+(3,)); q[...,ax]=sg*H[ax]; q[...,a1]=A; q[...,a2]=B; q=q.reshape(-1,3); inn=H-bv; k=np.clip(q,-inn,inn); d=q-k; L=np.linalg.norm(d,axis=1,keepdims=True); q=k+np.where(L>1e-9,d/np.maximum(L,1e-9),0)*bv
            F=grid_faces(*A.shape,False); N=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); F=F if (N[:,ax].sum()*sg)>0 else F[:,::-1]; o.append(Part(q+c,F,UV=np.c_[(A.ravel()/H[a1]+1)/2,(B.ravel()/H[a2]+1)/2]))
    return join(o)
rv=lambda pr,n=28,st=.8,rad=None:revolve(densify(pr,st),n,rad)
X0,X1=-34.,300.; W=134.; CF=96.; CT=9.; UB=36.; UT=99.; UD=114.5; S=1.5
STEEL=(.74,.73,.71); 
def room():
    add('tile',grid((X0,W,CT-1),(X1-X0,0,0),(0,0,UB+4-CT),240,26)); add('tile',grid((103,W,UB+3),(98,0,0),(0,0,39),70,30))
    for z in (27.,45.,63.): add('groove',grid((X0,W-.04,z),(X1-X0,0,0),(0,0,.16),60,1),(.62,.62,.64))
    # counter with its sink cut in, front edge, splash
    sx0,sx1=138.,186.
    for a,b,c,d in ((X0,sx0,CF,W),(sx1,X1,CF,W),(sx0,sx1,CF,CF+7),(sx0,sx1,W-9,W)): add('quartz',grid((a,c,CT),(b-a,0,0),(0,d-c,0),max(2,int((b-a)/1.6)),max(2,int((d-c)/1.6))))
    add('quartz',slab(X0,X1,CF-.6,CF+1,CT-2.3,CT,.35,4.))
    for (a,b,c,d) in ((sx0,sx1,CF+7,CF+7),(sx0,sx1,W-9,W-9)): add('steel',grid((a,c,CT-14),(b-a,0,0),(0,0,14),20,6,c<110),STEEL)
    add('steel',grid((sx0,CF+7,CT-14),(sx1-sx0,0,0),(0,W-9-CF-7,0),20,8),STEEL)
    # lowers: four small drawers over deep ones, then the dishwasher, the sink doors, more drawers
    add('void',slab(X0,X1,CF+3.2,CF+4.2,-46,CT-2.4,.05,12.),(.035,.03,.028)); add('void',slab(X0,X1,CF+7,CF+8,-54,-45,.05,12.),(.02,.02,.02)); gp=.16
    def front(a,b,u0,u1,m='wood',c=(.25,.185,.135)): add(m,slab(a+gp,b-gp,CF+1.0,CF+3.1,u0+gp,u1-gp,.14,2.6),c)
    def tab(x,u,w=3.6): add('steel',slab(x-w/2,x+w/2,CF-.3,CF+1.4,u-.25,u+.55,.12,3.),(.86,.86,.87))
    def bank(a,b):
        m=(a+b)/2; front(a,m,-3.6,6.4); front(m,b,-3.6,6.4); front(a,b,-24.4,-3.6); front(a,b,-45,-24.4); [tab((a+m)/2,5.7),tab((m+b)/2,5.7),tab(m-3,-4.3),tab(m-1,-25.1)]
    bank(X0,16.); bank(16.,60.); bank(60.,102.); front(102.,138.,-45,6.0,'brushed',(.66,.61,.57)); add('brushed',slab(105,135,CF-2.4,CF-.8,1.6,3.6,.7,2.),(.86,.80,.72)); [add('brushed',slab(x-1,x+1,CF-1.6,CF+1.4,1.8,3.4,.4,2.),(.8,.75,.7)) for x in (107.5,132.5)]; add('dark',slab(116,124,CF+.85,CF+1.2,4.1,5.3,.1,3.),(.05,.02,.02)); add('led',slab(118.4,119.2,CF+.7,CF+.9,4.35,5.05,.05,3.),(1.0,.10,.06))
    front(138,186,-3.6,6.4); front(138,162,-45,-3.6); front(162,186,-45,-3.6); tab(158.6,-4.3); tab(165.4,-4.3); bank(186.,230.); bank(230.,274.); bank(274.,X1+20)
    # uppers: five tall doors, the frosted pair, five more; a light rail under them and the strip behind it
    def door(a,b,u0,u1): add('cab',slab(a+gp,b-gp,UD,UD+1.2,u0+gp,u1-gp,.12,2.8),(.80,.79,.76))
    def run(a,b,n):
        w=(b-a)/n; add('cabin',slab(a,b,UD+1.4,W-.1,UB,UT,.1,6.),(.70,.69,.66)); add('cab',slab(a-.3,b+.3,UD-.4,UD+1.,UB-3.4,UB-.25,.15,2.6),(.80,.79,.76))
        for i in range(n):
            door(a+i*w,a+(i+1)*w,UB,UT)
            if i%2==0 or i==n-1: add('steel',slab(a+(i+(.985 if i%2==0 else .015))*w-.55,a+(i+(.985 if i%2==0 else .015))*w+.55,UD-.9,UD+.3,UB+.6,UB+5.0,.12,2.),(.62,.66,.74))
        add('strip',slab(a+3,b-3,UD+3.2,UD+4.4,UB-.75,UB-.3,.1,6.),(1.0,.84,.58))
    run(X0,103.,5); run(201.,X1,4)
    for a,b in ((103.,152.),(152.,201.)):
        add('alu',slab(a+.3,b-.3,UD,UD+1.2,73,UT-.3,.15,3.),(.62,.63,.63)); add('frost',slab(a+4,b-4,UD-.12,UD+.3,77,UT-4,.08,2.4),(.40,.41,.40))
    add('cabin',slab(103,201,UD+1.4,W-.1,73.2,UT,.1,6.),(.70,.69,.66)); add('cab',slab(103,201,UD-.4,UD+1.,69.6,73.,.15,2.6),(.80,.79,.76)); add('strip',slab(107,197,UD+3.2,UD+4.4,72.2,72.7,.1,6.),(1.0,.84,.58))
    # the ceiling and its cans; the left wall, a frame on it, the linen curtain
    add('ceil',grid((X0,-46,UT+.4),(X1-X0,0,0),(0,W+46,0),110,60,True))
    for x in (4.,62.,120.,178.,236.,290.):
        for d in (64.,8.): add('ceil',revolve([(6.2,UT+.35),(6.9,UT+.1),(7.6,UT+.05),(8.0,UT+.35)],36).xf(t=(x,d,0)),(1.05,1.05,1.03)); add('lamp',Part(*(lambda p:(p.V,p.F[:,::-1]))(revolve([(0,UT+.3),(6.2,UT+.3)],30))).xf(t=(x,d,0)),(1.0,.90,.74))
    add('wall',grid((X0+12,W,-46),(0,-70,0),(0,0,146),34,60,True),(.86,.85,.82))
    fr=[]; o=(X0+12.2,104.,40.)
    for (a,b,c,d) in ((-9,9,-11,-8.6),(-9,9,8.6,11),(-9,-6.8,-11,11),(6.8,9,-11,11)): add('gloss',slab(o[0],o[0]+1.4,o[1]+a,o[1]+b,o[2]+c,o[2]+d,.3,4.),(.20,.07,.05))
    add('pic',grid((o[0]+.5,o[1]+6.8,o[2]-8.6),(0,-13.6,0),(0,0,17.2),8,8,True))
    r=rng(3); ph=r.uniform(0,6.28,6)
    def cu(u,v): y=60+u*34; z=-46+v*140; f=np.sin(u*2*np.pi*6.5+ph[0]+.5*np.sin(u*9)); pl=sstep(.90,1,v); return np.stack([X0+17.5+(2.6+.5*np.sin(v*5+u*8))*f*(1-.25*pl)+.35*np.sin(u*60+v*7),y+.8*np.sin(v*3+u*20),z],-1)
    c=sheet(cu,150,46); add('cloth',c,(.88,.84,.76)); add('wall',slab(X0+12,X0+22,58,97,92,UT,.3,6.),(.86,.85,.82))
CELL=lambda i:((i%4)*.25,(i//4)*.25)
def lab(p,i,u=None,v=None):
    a,b=CELL(i); q=p.copy(); U=p.UV[:,0] if u is None else u; Vv=p.UV[:,1] if v is None else v; q.UV=np.c_[a+.004+.242*np.clip(U,0,1),b+.004+.242*(1-np.clip(Vv,0,1))]; return q
def bottle(x,d,H,R,cap,i,yaw=0,col=(.030,.036,.030),hl=(.16,.52)):
    pr=[(0,.1),(R*.7,.3),(R*.93,0),(R,.4),(R,H*.60),(R*.93,H*.66),(R*.55,H*.735),(R*.37,H*.79),(R*.345,H*.955),(R*.40,H*.957),(R*.40,H*.985),(R*.33,H)]
    b=rv(pr,30,1.); add('gloss',b.xf(t=(x,d,CT)),col); add('foil',rv([(R*.352,H*.80),(R*.365,H*.81),(R*.355,H*.955),(R*.415,H*.956),(R*.415,H*.988),(R*.36,H*1.002),(0,H*1.002)],24).xf(t=(x,d,CT)),cap)
    w=sheet(lambda u,v:np.stack([R*1.012*np.sin((u-.5)*2.7),-R*1.012*np.cos((u-.5)*2.7),H*(hl[0]+(hl[1]-hl[0])*v)],-1),17,4); add('label',lab(w,i).xf(M=rot_z(yaw),t=(x,d,CT)))
def things():
    K=[(.05,.05,.06),(.10,.13,.24),(.42,.16,.16),(.05,.05,.06),(.05,.05,.06),(.36,.30,.24),(.55,.06,.12),(.44,.17,.16),(.62,.62,.64),(.05,.05,.06)]
    P=[(1.,104,17.5,2.3,0,0,0),(8.4,103,18.2,2.5,1,1,.05),(15.4,104.5,17.6,2.45,2,2,-.05),(22.6,103,18.4,2.5,3,3,.06),(4.6,111,19.4,2.3,4,4,0),(12.,111.5,18.6,2.3,8,5,.1),(19.,111.5,19.2,2.35,7,6,0),(26.6,110.5,18.6,2.4,6,7,.12),(29.6,103.5,17.4,2.4,5,2,.2)]
    # (Eric: no wine bottles) in their place: boards against the tile, a crock of spoons, a bowl of oranges, stacked bowls, a pot of basil
    import random; q=random.Random(3)
    for x,w,h,c,y in ((-5,8.5,17,(.46,.26,.12),.10),(1.5,6.5,12.5,(.68,.46,.25),.16)): b=slab(-w/2,w/2,-.6,.6,0,h,.5,2.); add('woodp',b.xf(M=rot_x(-y),t=(x,126-h*.0,CT)),np.array(c)*(1+.16*np.sin(b.V[:,0]*3.1+.8*np.sin(b.V[:,2]*.35))[:,None]))
    add('ceramic',rv([(0,0),(2.9,0),(3.2,.4),(3.35,7.2),(3.15,7.4),(2.9,1),(0,.6)],36).xf(t=(9.6,118,CT)),(.90,.88,.84))
    for i in range(6): a=i*1.05; t0=(9.6+1.6*math.cos(a),118+1.6*math.sin(a),CT+1); t1=(9.6+3.3*math.cos(a),118+2.2*math.sin(a),CT+12.6+q.uniform(-1.,1.6)); add('woodp' if i%3 else 'brushed',tube([t0,t1],.30,9),((.62,.40,.20),(.75,.52,.30),(.50,.30,.14))[i%3]); add('woodp' if i%3 else 'brushed',rv([(0,-1.5),(.7,-1.1),(1.0,-.1),(.8,1.1),(0,1.6)],18,.4).xf(s=(1,.35,1),t=(t1[0],t1[1],t1[2]+1.2)),((.62,.40,.20),(.75,.52,.30),(.50,.30,.14))[i%3])
    add('ceramic',rv([(0,0),(2.4,0),(2.5,.5),(4.6,2.6),(6.0,5.2),(5.75,5.3),(4.3,2.9),(2.2,1.0),(0,.9)],44).xf(t=(19.4,112,CT)),(.30,.42,.47))
    for i,(x,y,z) in enumerate(((-2.7,-1.2,4.2),(.2,-2.6,4.1),(2.9,-.9,4.3),(1.4,1.9,4.3),(-1.6,1.8,4.2),(.1,-.4,6.5),(-1.9,-.2,6.4),(2.0,.3,6.4))): add('ceramic',rv([(0,-1.72),(.7,-1.6),(1.45,-1.0),(1.8,0),(1.5,.98),(.75,1.56),(.12,1.66),(0,1.6)],26,.4).xf(t=(19.4+x,112+y,CT+z)),((.93,.47,.07),(.95,.53,.09),(.90,.66,.14))[i%3])
    for i in range(4): add('ceramic',rv([(0,0),(1.6,0),(1.7,.35),(3.0,1.4),(3.7,3.0),(3.5,3.05),(2.6,1.6),(0,.8)],38).xf(t=(28.6+.12*i,120,CT+i*.95)),((.93,.92,.89),(.55,.66,.62),(.93,.92,.89),(.88,.62,.48))[i])
    add('ceramic',rv([(0,0),(2.0,0),(2.1,.2),(2.7,4.2),(2.9,4.3),(2.9,5.1),(2.5,5.1),(2.3,4.4),(0,4.3)],34).xf(t=(4.6,109,CT)),(.74,.40,.25))
    for i in range(46): a=q.uniform(0,6.28); r=q.uniform(.2,3.0); z=q.uniform(5.2,10.4)-r*.5; L=q.uniform(1.3,2.1); w=L*.42; f=sheet(lambda u,v,L=L,w=w:np.stack([(u-.5)*L*2,(v-.5)*2*w*np.sqrt(np.clip(1-((u-.5)*2)**2,0,1)),.28*np.abs((v-.5)*2)-.5*(u-.2)**2],-1),8,5,double=True); add('cloth',f.xf(M=rot_z(a)@rot_y(q.uniform(-.7,.2)),t=(4.6+r*math.cos(a),109+r*math.sin(a),CT+z)),(q.uniform(.16,.26),q.uniform(.40,.52),q.uniform(.12,.18)))
    # his espresso machine
    ex,ed=53.,106.; s=1.5; B=lambda a,b,c,d,e,f,m='brushed',col=STEEL,bv=.35,st=2.2:add(m,slab(ex+a*s,ex+b*s,ed+c*s,ed+d*s,CT+e*s,CT+f*s,bv,st),col)
    B(-6.2,6.2,0,11,.35,2.0); B(-6.4,6.4,-.4,2.4,.35,1.9); B(-6.2,6.2,4.6,11,2.,14.2,bv=.5); B(-6.3,6.3,-.2,11,9.3,14.4,bv=.8); B(-6.,-5.4,.6,5,2,9.4); B(5.4,6.,.6,5,2,9.4)
    B(-5.4,5.4,4.4,4.65,2,9.3,'steel',(.80,.80,.82),.05,1.2); B(-5.6,5.6,.0,4.4,1.9,2.15,'dark',(.10,.10,.10),.05)
    for i in range(12): B(-5.4+i*.94,-5.0+i*.94,-.1,4.2,2.12,2.3,'steel',(.75,.75,.76),.05)
    B(-2.4,1.9,-.42,-.1,10.4,13.2,'dark',(.012,.013,.016),.12); B(-2.6,2.1,-.32,-.05,10.2,13.4,'steel',(.55,.55,.56),.12)
    add('steel',rv([(0,-.5),(.62,-.5),(.72,-.35),(.72,.2)],22,.3).xf(M=rot_x(math.pi/2)@rot_x(math.pi),t=(0,0,0)).xf(M=rot_x(0),s=(1,1,1),t=(0,0,0)).xf(s=(s,s,s),t=(ex-4.2*s,ed-.5*s,CT+12*s)),(.8,.8,.82))
    for gx,r0 in ((-1.9,1.55),(3.0,1.35)): add('steel',rv([(0,-1.3),(r0*.95,-1.3),(r0,-1.1),(r0,.25),(0,.25)],30,.4).xf(s=(s,s,s),t=(ex+gx*s,ed+1.9*s,CT+9.0*s)),(.80,.79,.77))
    add('steel',rv([(0,-1.0),(1.25,-1.0),(1.35,-.8),(1.35,.0),(0,.0)],28,.4).xf(s=(s,s,s),t=(ex+3.0*s,ed+1.9*s,CT+7.7*s)),(.82,.81,.79)); add('dark',tube([[ex+3*s,ed+.7*s,CT+7.3*s],[ex+3.05*s,ed-.8*s,CT+7.2*s],[ex+3.1*s,ed-2.8*s,CT+6.9*s]],[.5*s,.42*s,.55*s],14),(.03,.03,.03)); add('dark',rv([(0,0),(1.5,0),(1.55,-.9),(.7,-1.3),(0,-1.3)],24,.4).xf(s=(s,s,s),t=(ex-1.9*s,ed+1.9*s,CT+7.8*s)),(.03,.03,.03))
    add('steel',tube([[ex+5.3*s,ed+1.4*s,CT+9.3*s],[ex+5.5*s,ed+.9*s,CT+7.6*s],[ex+5.35*s,ed+.7*s,CT+5.4*s],[ex+5.0*s,ed+.6*s,CT+3.7*s]],.22*s,12),(.85,.85,.86)); add('gloss',revolve(densify([(1.6,14.4),(2.6,15.2),(3.2,16.4),(3.3,17.0),(3.45,17.05),(3.45,17.35),(0,17.45)],.4),32).xf(s=(s,s,s),t=(ex-2.9*s,ed+5.4*s,CT)),(.10,.085,.075)); add('dark',tube([[ex-2.7*s,ed+6*s,CT+17*s],[ex-2.3*s,ed+9*s,CT+19*s],[ex-1.9*s,W-.6,CT+25]],.32,8),(.02,.02,.02))
    B(1.2,5.6,3.,8,14.4,14.7,'steel',(.8,.8,.82),.1)
    for i,(a,c) in enumerate(((2.1,4.4),(4.5,4.6),(3.3,6.6))): add('ceramic',rv([(0,0),(.7,0),(.85,.15),(1.05,1.5),(1.0,1.5),(.8,.25),(0,.2)],24,.4).xf(s=(s,s,s),t=(ex+a*s,ed+c*s,CT+14.7*s)),(.93,.92,.90))
    # the bag of coffee, the milk jug, the French press
    def cb(u,v): x=(u-.5)*7.6; y=(v)*15; b=2.0*np.sqrt(np.clip(1-((u-.5)*2)**4,0,1))*(1-v**2.2); return np.stack([x*(1-.08*v),-b-.05,y],-1)
    q=sheet(cb,17,17); add('label',lab(q,8).xf(M=rot_z(.22)@rot_y(-.03),t=(36.5,112,CT))); add('dark',slab(33,40,112.3,114,CT,CT+13,.4,4.),(.03,.16,.19)); add('brushed',rv([(0,0),(3.0,0),(3.2,.4),(3.1,3),(2.65,7.4),(2.9,8.2),(2.75,8.2),(2.5,7.3),(2.9,1),(0,.7)],34).xf(t=(37.,103,CT)),(.80,.80,.80)); add('brushed',tube([[39.6,103,CT+7],[42.4,103,CT+6.6],[42.6,103,CT+3],[39.9,103,CT+2]],[.4,.42,.42,.36],10),(.8,.8,.8))
    px=88.; add('steel',rv([(0,0),(4,0),(4.15,.5),(4.15,3.4),(3.9,3.5)],36).xf(t=(px,107,CT)),STEEL); add('glass',rv([(3.95,3.4),(3.95,15.6)],36,2.).xf(t=(px,107,CT)),(.9,.95,.95)); add('steel',rv([(0,16.8),(4.2,16.6),(4.25,15.4),(3.9,15.2)],36).xf(t=(px,107,CT)),(.12,.12,.13)); add('steel',rv([(2.2,6),(2.2,15)],24,2.).xf(t=(px,107,CT)),(.62,.62,.62)); add('dark',tube([[px+4,106,CT+14.6],[px+7.4,106,CT+14.4],[px+7.8,106,CT+9],[px+7.2,106,CT+3.6],[px+4,106,CT+3.2]],.7,12),(.03,.03,.03))
    # the sink's own: shakers, a bottle, the gooseneck, a brush in its pot, the spray bottle
    for x in (150.5,156.6): add('steel',rv([(0,.0),(2.35,.0),(2.35,1.0),(2.4,1.2),(2.2,6),(1.55,10.2),(1.5,11.4)],30).xf(t=(x,128,CT)),(.72,.71,.69)); add('dark',rv([(1.55,11.3),(1.62,11.5),(1.6,13.0),(1.3,13.6),(0,13.7)],28).xf(t=(x,128,CT)),(.05,.055,.06))
    add('gloss',rv([(0,0),(2.1,0),(2.2,.4),(2.2,7.4),(1.6,9),(.85,9.6),(.85,10.6)],28).xf(t=(144.6,128,CT)),(.10,.045,.02)); add('label',lab(sheet(lambda u,v:np.stack([2.24*np.sin((u-.5)*2.6),-2.24*np.cos((u-.5)*2.6),.9+6*v],-1),13,3),9).xf(t=(144.6,128,CT))); add('ceramic',rv([(1.0,10.4),(1.0,11.6),(.4,11.8),(.35,13),(0,13)],20).xf(t=(144.6,128,CT)),(.93,.93,.93)); add('ceramic',tube([[144.6,128,CT+12.8],[143.2,127,CT+13.1],[142.2,126.4,CT+12.5]],[.35,.32,.25],10),(.93,.93,.93))
    fx=168.; add('brushed',rv([(0,0),(2.7,0),(2.7,.4),(1.95,.9),(1.9,9.6),(1.45,10.2)],34).xf(t=(fx,129,CT)),STEEL); t=np.linspace(0,1,40); a=np.clip((t-.36)/.52,0,1)*3.05; px_=fx+5.6*(1-np.cos(a)); pu=CT+10+np.minimum(t/.36,1)*17.5+5.6*np.sin(a); py=129-np.linspace(0,1,40)**2*6; dn=np.clip((t-.88)/.12,0,1); add('brushed',tube(np.c_[px_,py,pu],1.12,20),STEEL); e=np.array([px_[-1],py[-1],pu[-1]]); add('brushed',tube([e,e+[-.05,-.1,-1.6],e+[.15,-.35,-6.0],e+[.2,-.4,-6.8]],[1.15,1.3,1.62,1.5],20),STEEL); add('brushed',tube([[fx+1.5,129,CT+5.6],[fx+4.8,128.4,CT+5.6]],[1.25,1.15],18),STEEL); add('brushed',tube([[fx+4.2,128.4,CT+6.2],[fx+4.0,128,CT+9],[fx+3.5,127.6,CT+12.4]],[.5,.42,.5],12),STEEL)
    add('dark',rv([(0,0),(3.0,0),(3.1,.4),(3.1,3.8),(2.7,4.0)],30).xf(t=(180.5,129,CT)),(.05,.05,.05)); add('woodp',rv([(1.5,3.8),(1.2,4.6),(1.1,5.4),(1.7,6.4),(1.6,7.6),(0,8.0)],26).xf(t=(180.5,129,CT)),(.62,.36,.16)); add('ceramic',rv([(0,0),(3,0),(3.1,.3),(3.1,4.6),(2.8,4.7)],30).xf(t=(188.4,129.5,CT)),(.93,.92,.91)); add('glass',rv([(2.7,4.6),(2.7,8.6),(1.2,11),(1,12)],28).xf(t=(188.4,129.5,CT)),(.92,.97,.95)); add('ceramic',slab(186.8,190.2,128.6,130.4,CT+12.2,CT+14.6,.5,2.),(.95,.95,.95))
    # the rack with his plates, the toaster oven with its orange glow, a canister, paper towel, a towel over the drawer pull
    for i in range(9): add('dark',tube([[198+i*2.2,104,CT+1.2],[199.2+i*2.2,108,CT+10.8]],.25,8),(.10,.11,.13))
    for (d0) in (103.6,121.): add('dark',tube([[196,d0,CT+1.2],[219,d0,CT+1.2]],.4,8),(.10,.11,.13))
    add('dark',tube([[196,104,CT+.6],[196,108,CT+11.2],[219,108,CT+11.2],[219,104,CT+.6]],.45,8),(.10,.11,.13))
    for i,(x,R,c) in enumerate(((200.6,8.4,(.95,.94,.92)),(203.2,8.2,(.93,.93,.92)),(206.8,7.,(.55,.66,.62)),(209.8,7.2,(.95,.94,.92)),(213.4,6.4,(.88,.62,.48)))): add('ceramic',revolve([(0,0),(R*.55,.05),(R*.62,.35),(R*.97,1.05),(R,1.2),(R*.95,1.25),(R*.6,.6),(0,.35)],44).xf(M=rot_y(1.33),t=(x,113,CT+R*.96+1)),c)
    ox=246.; A=lambda a,b,c,d,e,f,m,col,bv=.4,st=2.4:add(m,slab(ox+a,ox+b,c,d,CT+e,CT+f,bv,st),col)
    A(-16,16,106,128,1.2,18,'brushed',STEEL,.8); A(-14.6,8.6,105.5,106.2,2.6,16.6,'steel',(.60,.60,.60),.2); A(-13.6,7.6,105.35,105.7,3.6,14.6,'oven',(1.0,.42,.12),.1,1.4); add('brushed',tube([[ox-12.6,104,CT+15.7],[ox+6.6,104,CT+15.7]],.6,12),(.85,.85,.85)); [add('brushed',slab(ox+q-.4,ox+q+.4,104,106,CT+15.3,CT+16.1,.2,2.),(.8,.8,.8)) for q in (-12,6)]; A(9.8,15,105.6,106.2,12.6,16.2,'screen',(.50,.80,1.0),.1)
    for z in (4.2,7.2,10.2): add('steel',rv([(0,-.9),(1.05,-.9),(1.2,-.7),(1.2,.2)],22,.4).xf(M=rot_x(-math.pi/2)@rot_x(math.pi),t=(ox+12.4,105.9,CT+z)),(.8,.8,.8))
    for (a) in (-13,13): add('dark',rv([(0,0),(1,0),(1,1.3),(0,1.3)],12).xf(t=(ox+a,109,CT)),(.03,.03,.03))
    add('ceramic',rv([(0,0),(4.4,0),(4.7,.4),(4.7,9.4),(4.9,9.5),(4.9,10.6),(4.6,10.9),(0,11.1)],38).xf(t=(224.5,112,CT)),(.94,.93,.90)); add('steel',tube([[219.7,111,CT+8.6],[219,110,CT+5],[224.5,106.6,CT+3.2],[230,110,CT+5],[229.3,111,CT+8.6]],.28,8),(.8,.8,.8))
    add('ceramic',tube([[262,122,UB-6.4],[262.1,122,UB-6.4],[277,122,UB-6.4],[277.1,122,UB-6.4]],[.8,3.6,3.6,.8],30),(.96,.95,.94))
    def tw(u,v): z=5.0-26*v; return np.stack([194+(u-.5)*(8.4-1.4*np.sin(v*3)),CF-1.5-.5*np.sin(u*15+v*3)-.8*v,z],-1)
    t_=sheet(tw,30,30); st=(np.sin(t_.V[:,2]*1.6)>.72); add('cloth',t_,np.where(st[:,None],np.array([.34,.42,.48]),np.array([.88,.87,.84])))
def build():
    import counter; counter.G is G or (_ for _ in ()).throw(Exception('two kitchens')); G.clear(); room(); counter.things(); return {k:join(v) for k,v in G.items()}
if __name__=='__main__':
    o=build(); t=0
    for k,p in o.items(): t+=len(p.F); print(k,len(p.V),len(p.F))
    print('total',t)
