"""(v1274) what stands on his counter, remade from his photo of it: espresso machine, coffee, jug, carafe, soap, the two steel bottles, faucet, brush, spray bottle, rack, toaster oven;
plus boards, spoons, basil, oranges, bowls, jars, a loaf where the wine was. x along the counter, d away, CT its top (tiles)"""
from kitchen import *; import kitchen as K; from fine import *; from sdf import *
CT,CF,UB=K.CT,K.CF,K.UB; ST=(.80,.79,.78); BLK=(.035,.037,.042); WHT=(.93,.92,.89)
def rv(pr,n=44,st=.45,rad=None): return revolve(curve(pr,st*1.7,mn=2),max(10,int(n*.72)) if n>12 else n,rad)
def rv0(pr,n,st): return revolve([tuple(a) for a in pr],n,None)
def put(m,pnf,c,t=(0,0,0),M=None,s=1.):
    P,N,F=pnf; P=P*s
    if M is not None: P=P@np.asarray(M).T
    add(m,Part(P+np.array(t,float),F),c)
def at(p,x,d,u=CT,M=None): return p.xf(M=M,t=(x,d,u))
def tb(m,P,r,c,n=12): add(m,tube(P,r,n),c)
def tone(c,V,sd,f,k=.1): return np.array(c)*(1+k*smooth_noise(V,sd,f))[:,None]
def boards():
    def bd(w,h,t,hole,c,strips,x,d,lean,yaw):
        def f(p):
            q=np.maximum(np.abs(p[...,0])-(w/2-1.1),0); zc=h/2; z=np.maximum(np.abs(p[...,2]-zc)-(zc-1.1),0); s=np.hypot(q,z)-1.1; s=smax(s,np.abs(p[...,1])-t/2,.28)
            if hole: s=smax(s,-(np.hypot(np.maximum(np.abs(p[...,0])-1.0,0),p[...,2]-(h-1.7))-.52),.22)
            g=np.abs(np.hypot(np.maximum(np.abs(p[...,0])-(w/2-2.),0),np.maximum(np.abs(p[...,2]-zc)-(zc-2.),0))-1.15); return s+.16*np.exp(-(g/.20)**2)*(p[...,1]<0)
        P,N,F=solid(f,(-w/2-.2,-t/2-.2,-.2),(w/2+.2,t/2+.2,h+.2),.17,6500); C=np.array(c)*np.ones((len(P),1))
        if strips: k=np.floor((P[:,0]+w/2)/w*7).astype(int)%7; C=np.array([(.36,.19,.09),(.70,.47,.26),(.36,.19,.09),(.52,.29,.14),(.74,.52,.30),(.36,.19,.09),(.60,.36,.18)])[k]
        put('woodp',(P,N,F),C,(x,d,CT+.05),rot_z(yaw)@rot_x(-lean))
    bd(8.8,17.6,1.1,True,(.44,.24,.12),False,-5.2,125.5,.13,0.); bd(7.0,12.6,.9,True,(.72,.50,.29),False,2.2,122.6,.17,.05)
def crock():
    x,d=9.8,117.; p=rv([(0,0),(2.75,0),(2.95,.12),(3.2,.9),(3.32,3.),(3.30,6.),(3.18,7.1),(3.30,7.5),(3.28,7.72),(3.05,7.72),(2.95,7.),(2.95,1.2),(0,.8)],60,.3); z=p.V[:,2]; C=lerp((.60,.44,.30),(.90,.87,.80),sstep(1.7,2.0,z+.10*np.sin(p.th*4)+.05*np.sin(p.th*9))); C=lerp(C,(.50,.33,.20),sstep(7.35,7.6,z)*.8); C=lerp(C,(.24,.36,.46),np.exp(-((z-5.2)/.16)**2)*.9); add('stone',at(p,x,d),C)
    W=[(.60,.38,.19),(.74,.52,.30),(.46,.26,.13)]
    def handle(a,l,lean): b=np.array([x+1.2*math.cos(a),d+1.2*math.sin(a),CT+1.2]); t=b+np.array([lean*math.cos(a)*3.6,lean*math.sin(a)*2.2,l]); return b,t
    def spoon(a,l,c,k):   # a real bowl, hollowed
        b,t=handle(a,l,.85); ax=(t-b)/np.linalg.norm(t-b)
        def f(p):
            z=p[...,2]; y=p[...,1]; s=ell(p,(0,0,1.7),(1.12,.46,1.75)); s=smax(s,-ell(p,(0,-.52,1.75),(.92,.58,1.5)),.10); s=smin(s,cone(p,(0,.05,-2.5),(0,.02,.4),.27,.24),.35)
            if k==1: s=smax(s,-np.minimum.reduce([rbox(p-np.array([q,0,1.8]),(.13,1.,.95),.1) for q in(-.45,0,.45)]),.05)
            return s
        def g(p): z=p[...,2]; w=.62+.62*np.clip((z+.2)/3.2,0,1); s=smax(smax(np.abs(p[...,0])-w,np.abs(p[...,1])-(.20-.03*z),.12),smax(z-3.4,-z,.1),.35); s=smax(s,-np.minimum.reduce([rbox(p-np.array([q,0,1.9]),(.12,1.,1.),.1) for q in(-.42,0,.42)]),.06); return smin(s,cone(p,(0,0,-2.5),(0,0,.5),.27,.25),.3)
        P,N,F=solid(f if k!=2 else g,(-1.4,-.8,-2.6),(1.4,.8,3.6),.095,2600); zx=np.cross([0,1.,0],ax); zx/=np.linalg.norm(zx); M=np.stack([zx,np.cross(ax,zx),ax],1); put('woodp',(P,N,F),c,t,M); tb('woodp',[b,t-ax*2.2],.27,c,12)
    for a,l,c,k in ((2.6,10.6,W[1],0),(1.9,12.4,W[2],1),(.9,11.6,W[0],2),(.1,10.2,W[1],0),(4.4,9.4,W[0],1)): spoon(a,l,c,k)
    b,t=handle(5.3,9.0,.8); ax=(t-b)/np.linalg.norm(t-b); tb('brushed',[b,t],.24,ST); M=np.stack([np.array([1.,0,0]),np.array([0,1.,0]),ax],1)
    for i in range(7): a=i*math.pi/7; s=np.linspace(0,1,34); r=1.35*np.sin(s*math.pi)**.8*np.where(s<.5,1,-1)*0+1.35*np.sin(s*2*math.pi)*np.abs(np.sin(s*math.pi))**.3; h=4.6*np.sin(s*math.pi)**.75; q=np.c_[r*math.cos(a),r*math.sin(a),h]; add('steel',tube(q@M.T+t,.055,6),ST)
def basil():
    x,d=3.4,108.; p=rv([(0,0),(1.9,0),(2.05,.12),(2.62,3.7),(2.66,3.8),(2.95,3.86),(3.0,4.1),(2.97,4.85),(2.85,5.0),(2.6,4.95),(2.45,4.3),(0,4.2)],56,.3); add('stone',at(p,x,d),tone((.72,.38,.23),p.V,3,.9,.07)*(1-.25*np.exp(-(p.V[:,2]/.8)**2))[:,None]); add('stone',at(rv([(0,0),(2.9,0),(3.2,.3),(3.35,.75),(3.2,.8),(2.9,.4),(0,.35)],50,.3),x,d,CT-.02),(.66,.34,.20)); P,N,F=solid(lambda q:ell(q,(0,0,0),(2.5,2.5,.42))+.10*np.sin(q[...,0]*7)*np.sin(q[...,1]*8),(-2.7,-2.7,-.6),(2.7,2.7,.7),.16,1500); put('bread',(P,N,F),(.20,.13,.08),(x,d,CT+4.35)); r=rng(5)
    def lf(L,sd):   # a basil leaf: cupped, puffed between its veins, a drawn-down tip
        q=rng(sd).uniform(0,6,3)
        def f(u,v): t=(v-.5)*2; w=L*.40*np.sin(np.pi*np.clip(u,0,1)**.80)**.62*(1-.18*u)+1e-3; vn=np.abs(np.sin((u*6.-np.abs(t)*1.6)*np.pi)); return np.stack([u*L,t*w,.34*w*t*t*1.2+.035*L*vn**.6*(1-np.abs(t))**.5*np.sin(np.pi*u)-.30*L*u*u-.03*L*np.exp(-(t/.10)**2)+.02*L*np.sin(u*9+q[0]+t)],-1)
        return sheet(f,19,11)
    for s in range(9):
        a0=s*2.4; lean=.12+.42*(s/9.)**.6; top=np.array([math.cos(a0)*lean*7.,math.sin(a0)*lean*6.,7.4-1.6*(s/9.)]); q=spl([[0,0,0],top*[.35,.35,.5],top],14)+[x+.5*math.cos(a0),d+.5*math.sin(a0),CT+4.4]; tb('leafk',q,np.linspace(.13,.07,14),(.30,.46,.16),7)
        for k,f in enumerate((.42,.66,.86,1.0)):
            c=q[int(f*13)]; a=a0+k*1.571; L=(2.5,2.6,2.0,1.15)[k]*r.uniform(.85,1.12)
            for h in range(2): e=lf(L,s*9+k*2+h); M=rot_z(a+h*math.pi+r.uniform(-.25,.25))@rot_y(-r.uniform(-.05,.55) if k<3 else -r.uniform(.6,1.0)); g=r.uniform(.85,1.12); V=e.V; vv=np.abs(e.v-.5)*2; C=lerp(np.array((.19,.41,.10))*g,np.array((.42,.62,.22))*g,.55*np.exp(-(vv/.07)**2)); C=lerp(C,(.45,.66,.22),.35*(k==3)); add('leafk',e.xf(M=M,t=c),C)
def fruit():
    x,d=19.6,111.5; p=rv([(0,0),(2.5,0),(2.6,.10),(2.6,.55),(2.75,.75),(4.4,2.2),(5.6,4.3),(5.95,5.5),(5.93,5.68),(5.72,5.66),(5.3,4.4),(4.1,2.5),(2.3,1.3),(0,1.1)],76,.3); z=p.V[:,2]; C=tone((.20,.33,.42),p.V,4,.5,.10); C=lerp(C,(.58,.62,.60),.55*sstep(.4,-.2,np.sin(z*3.2+.3*np.sin(p.th*3)))*(z>.9)*(z<5.2)); C=lerp(C,(.52,.34,.20),sstep(5.35,5.6,z)); C=lerp(C,(.60,.44,.30),z<.6); add('stone',at(p,x,d),C)
    def orange(R,c,sd,lemon=False):
        q=rng(sd).uniform(0,6,4)
        def f(p):
            a=np.arctan2(p[...,1],p[...,0]); rr=np.hypot(p[...,0],p[...,1]); z=p[...,2]
            if lemon: s=smin(ell(p,(0,0,0),(R*.92,R*.92,R*1.12)),cone(p,(0,0,R*.9),(0,0,R*1.38),R*.34,R*.13),R*.35); s=smin(s,cone(p,(0,0,-R*.9),(0,0,-R*1.18),R*.30,R*.16),R*.3); return s+.012*R*np.sin(a*3+q[0]+z)
            s=ell(p,(0,0,0),(R,R*1.01,R*.95))+.013*R*np.cos(a*5+q[1])*np.exp(-((z-R*.7)/(R*.35))**2)*1.6; return s+.10*R*np.exp(-(rr/(R*.13))**2)*(z>0)
        P,N,F=solid(f,(-R*1.1,)*2+(-R*1.35,),(R*1.1,)*2+(R*1.5,),R*.075,2600); C=tone(c,P,sd,1.1/R,.05); C=lerp(C,(.62,.62,.16),.35*np.exp(-(np.hypot(P[:,0],P[:,1])/(R*.3))**2)*(P[:,2]>0)); return P,N,F,C
    r=rng(8)
    for i,(a,b,z,R,k) in enumerate(((-2.7,-1.5,4.0,1.82,0),(.3,-2.9,3.9,1.86,0),(3.0,-1.2,4.1,1.78,1),(1.9,2.0,4.1,1.85,0),(-1.6,2.1,4.0,1.80,0),(-1.35,-.6,6.75,1.84,0),(1.75,-.75,6.7,1.80,0),(.2,1.7,6.7,1.8,1),(.15,-.35,9.35,1.72,0))):
        P,N,F,C=orange(R*(.92 if k else 1),((.95,.46,.05),(.95,.76,.13))[k],i,bool(k)); M=euler(r.uniform(0,6),r.uniform(-.5,.7),1.35 if k else r.uniform(-.5,.5)); t=np.array([x+a,d+b,CT+z]); put('peel',(P,N,F),C,t,M)
        if not k:
            u=M@np.array([0,0,R*.90]); st=rv([(0,-.05),(.20,-.05),(.24,.06),(.16,.14),(0,.17)],10,.06,lambda th,t_,r_,z_:1+.25*np.cos(5*th)); add('leafk',st.xf(M=M,t=t+u),(.34,.42,.16))
            if i in(5,8):
                for h in range(2): e=sheet(lambda uu,v:np.stack([uu*2.3,(v-.5)*1.05*np.sin(np.pi*np.clip(uu*.97+.02,0,1))**.75,.25*((v-.5)*2)**2*.6-.5*(uu-.1)**2+.35*uu],-1),17,9); add('leafk',e.xf(M=rot_z(.5+h*2.4+i)@rot_y(-.25),t=t+u*1.03),lerp((.14,.34,.08),(.36,.54,.18),np.exp(-(np.abs(e.v-.5)/.05)**2)*.6))
def bowls():
    for i,(c,b) in enumerate((((.90,.88,.82),(.55,.40,.27)),((.44,.56,.52),(.60,.44,.30)),((.90,.88,.82),(.55,.40,.27)),((.80,.50,.36),(.55,.38,.26)))):
        p=rv([(0,.1),(1.55,.1),(1.62,0),(1.8,0),(1.86,.35),(2.5,.85),(3.3,1.9),(3.66,3.0),(3.68,3.12),(3.52,3.14),(3.1,2.0),(2.2,1.05),(0,.8)],64,.22); z=p.V[:,2]; C=lerp(b,c,sstep(.55,.75,z+.06*np.sin(p.th*5+i))); C=lerp(C,(.45,.29,.17),sstep(2.98,3.10,z)*.75); add('stone',at(p,28.8+.10*math.sin(i*2),119.+.1*math.cos(i*3),CT+i*.98),C)
def coffee():
    # the bag: a soft block, its top rolled down and pinched with a tin tie
    x,d=36.6,113.; W,D,H=3.5,1.95,11.6
    def f(p): z=p[...,2]; k=np.clip((z-6.2)/5.4,0,1); hd=D*(1-k)**.75+.16; w=W*(1-.03*k)+.10*np.sin(z*1.3); q=rbox(np.stack([p[...,0],p[...,1]*1.,np.maximum(np.abs(z-5.7)-5.4,0)*0],-1),(1,1,1),.1)*0; s=smax(np.abs(p[...,0])-w,np.abs(p[...,1])-hd,.55); s=smax(s,np.abs(z-H/2)-H/2,.3); a=np.abs(p[...,0])/W; return s+.10*np.sin(z*2.2+p[...,0]*1.1)*np.sin(p[...,0]*1.7+1)*k*1.5+.16*np.exp(-((a-1.)/.12)**2)*(1-k)*0+.05*np.sin(p[...,0]*3.1+z*.8)*np.sin(z*1.9)
    P,N,F=solid(f,(-4,-2.4,-.2),(4,2.4,12),.17,7000); M=rot_z(.20); C=np.ones((len(P),1))*[.045,.25,.29]; put('foil',(P,N,F),C,(x,d,CT),M); add('foil',slab(-3.55,3.55,-.36,.36,10.9,12.0,.14,1.2).xf(M=M,t=(x,d,CT)),(.05,.27,.31)); add('brushed',slab(-3.9,3.9,-.46,.46,11.2,11.55,.10,1.6).xf(M=M,t=(x,d,CT)),(.86,.72,.42))
    def lb(u,v): X=(u-.5)*5.6; z=1.3+v*8.4; k=np.clip((z-6.2)/5.4,0,1); return np.stack([X,-(D*(1-k)**.75+.16)-.10-.0*X-.05*np.sin(X*3.1+z*.8)*np.sin(z*1.9),z],-1)
    q=sheet(lb,25,25); add('label',lab(q,8).xf(M=M,t=(x,d,CT))); add('dark',rv([(0,0),(.42,0),(.40,.10),(.20,.13),(0,.10)],22,.06).xf(M=M@rot_x(math.pi/2),t=np.array([x,d,CT])+M@np.array([2.1,-1.35,9.4])),(.03,.20,.23))
    # the milk jug: a rolled lip pulled to a spout, a strap handle
    jx,jd=37.6,103.2; lip=lambda th,t,r,z:1+(np.exp(-((np.angle(np.exp(1j*(th-math.pi)))/.42)**2)*.30))*np.clip((z-5.4)/2.6,0,1)**1.8
    add('brushed',at(rv([(0,0),(2.85,0),(3.0,.10),(3.05,.5),(3.02,2.6),(2.75,5.4),(2.62,7.2),(2.72,8.2),(2.80,8.32),(2.68,8.32),(2.50,7.2),(2.62,5.4),(2.88,2.6),(2.8,.6),(0,.45)],64,.28,lip),jx,jd),ST); h=spl([[2.62,0,7.5],[3.5,0,7.75],[4.55,0,7.2],[4.75,0,5.7],[4.35,0,3.6],[3.6,0,2.15],[2.98,0,1.75]],40); tk=tube(h,.28,14,lambda t:1-.38*np.abs(np.cos(t))**2); add('brushed',at(tk,jx,jd),ST)
def espresso():
    ex,ed,s=53.,106.,1.5; T=np.array([ex,ed,CT]); B=lambda a,b,c,d,e,f,m='brushed',col=ST,bv=.3,st=1.6:add(m,slab(ex+a*s,ex+b*s,ed+c*s,ed+d*s,CT+e*s,CT+f*s,bv*s,st),col); R=lambda pr,x,d,u,m,c,n=40,M=None,st=.2:add(m,rv(pr,n,st).xf(s=(s,s,s)).xf(M=M,t=(ex+x*s,ed+d*s,CT+u*s)),c); FW=rot_x(math.pi/2)
    for a in(-5.4,5.4): R([(0,0),(.55,0),(.6,.1),(.5,.45),(0,.45)],a,1.2,0,'dark',BLK,20)
    # base: a shallow arch cut from its front edge; the deep tray with its slotted plate
    P,N,F=solid(lambda p:smax(rbox(p-np.array([0,5.2,1.15]),(6.35,5.8,.85),.22),-rbox(p-np.array([0,-.8,.18]),(3.9,.8,.36),.3),.12),(-6.5,-.8,.2),(6.5,11.2,2.2),.13,5000); put('brushed',(P,N,F),ST,T,None,s)
    B(-5.75,5.75,.0,4.5,1.92,2.06,'dark',BLK,.03); [B(-5.62+i*.70,-5.62+i*.70+.40,.05,4.35,2.02,2.20,'steel',(.86,.86,.86),.06,2.) for i in range(17)]; B(-5.9,5.9,-.22,.08,1.95,2.24,'steel',(.86,.86,.86),.08); B(-5.9,5.9,4.35,4.6,1.95,2.24,'steel',(.86,.86,.86),.08)
    # the back, its mirror plate, the head with its lower edge swept like the real one
    B(-6.1,6.1,4.7,11,2.,14.,bv=.45); B(-5.5,5.5,4.5,4.72,2.2,9.6,'steel',(.86,.86,.87),.05,1.)
    def hd(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; low=9.95-.62*sstep(2.6,4.6,np.abs(x+.2))*0-.70*np.exp(-((np.abs(x)-6.1)/1.5)**2)+.25*np.exp(-(x/2.6)**2); sl=(y+.35-.10*(z-9.4)); q=smax(smax(np.abs(x)-6.3,z-14.45,.7),low-z,.22); q=smax(q,y-11.,.4); return smax(q,-(y+.25-.055*(z-9.4)),.45)
    P,N,F=solid(hd,(-6.6,-.9,8.8),(6.6,11.2,14.7),.15,8000); put('brushed',(P,N,F),ST,T,None,s)
    yb=.02; B(-2.75,2.35,-.34,.30,10.75,13.75,'steel',(.62,.62,.63),.14); B(-2.55,2.15,-.42,.0,10.95,13.55,'gloss',(.012,.014,.018),.10,.8)
    for i,(a,b,c,d) in enumerate(((-2.1,-.9,12.9,12.96),(-2.1,-.9,11.5,11.56),(.5,1.75,12.9,12.96),(.5,1.75,11.5,11.56))): B(a,b,-.435,-.40,c,d,'led',(.55,.60,.66),.01)
    a=np.linspace(-2.2,1.2,26); tb('led',np.c_[ex+(-.2+.62*np.cos(a))*s,np.full(26,ed-.44*s),CT+(12.25+.62*np.sin(a))*s],.05,(1.,.62,.26),6)
    R([(0,.62),(.52,.62),(.62,.55),(.66,.30),(.66,0),(.84,0),(.86,-.12)],-4.5,.12,12.3,'steel',(.86,.86,.86),40,FW,.09); R([(0,.70),(.40,.70),(.46,.62)],-4.5,.12,12.3,'brushed',ST,30,FW,.08); tb('led',[[ex-4.5*s,ed-.93*s,CT+12.45*s],[ex-4.5*s,ed-.93*s,CT+12.72*s]],.05,(.9,.95,1.),6)
    for i in range(3): R([(0,.34),(.24,.34),(.28,.28),(.28,0)],3.4+i*.95,.10,12.3,'steel',(.85,.85,.85),22,FW,.07)
    # grinder throat and its cradle
    R([(0,.2),(1.15,.2),(1.2,0),(1.2,1.1),(0,1.1)],-2.9,2.0,8.75,'steel',(.80,.80,.80)); R([(0,0),(.72,0),(.98,.5),(1.02,1.0),(0,1.0)],-2.9,2.0,7.85,'dark',BLK); [tb('dark',bend([[ex+(-2.9+q*.55)*s,ed+4.4*s,CT+7.95*s],[ex+(-2.9+q*1.25)*s,ed+1.6*s,CT+7.95*s],[ex+(-2.9+q*1.25)*s,ed+.7*s,CT+8.1*s]],.5),.22,BLK) for q in(-1,1)]
    # group head, portafilter toward us, two spouts
    R([(0,1.3),(1.5,1.3),(1.52,.9),(1.42,.62),(1.42,.25),(1.28,.18),(1.28,0),(0,0)],1.9,2.0,8.55,'steel',(.88,.88,.88),52); R([(0,-.95),(.8,-.95),(1.08,-.80),(1.16,-.4),(1.18,0),(1.34,.02),(1.36,.20),(0,.2)],1.9,2.0,8.4,'steel',(.84,.84,.84),48)
    hp=spl([[1.9,.9,8.2],[1.95,.1,8.1],[2.05,-1.1,7.92],[2.12,-2.3,7.72]],22)*s+T; tb('dark',hp,(.30+.16*np.sin(np.linspace(.3,2.7,22)))*s,BLK,18); add('steel',rv([(0,-.12),(.34,-.12),(.40,0),(.38,.2),(0,.2)],26,.08).xf(s=(s,s,s)).xf(M=rot_x(math.pi/2-.14),t=T+np.array([2.12,-2.25,7.73])*s),(.86,.86,.86)); [tb('steel',bend([[ex+1.9*s,ed+2*s,CT+7.55*s],[ex+(1.9+q*.42)*s,ed+1.9*s,CT+7.3*s],[ex+(1.9+q*.46)*s,ed+1.9*s,CT+6.75*s]],.3),.24,(.86,.86,.86)) for q in(-1,1)]
    # steam wand on its ball, rubber grip; hot water spout
    R([(0,-.45),(.32,-.38),(.46,0),(.32,.38),(0,.45)],5.0,1.6,9.35,'steel',(.86,.86,.86),24,None,.08); w=bend([[5.0,1.6,9.2],[5.05,1.3,7.4],[5.35,.7,4.4],[5.2,.6,3.6]],.6)*s+T; tb('steel',w,.19*s,(.88,.88,.88),14); tb('dark',np.array([[5.10,1.18,6.9],[5.24,.92,5.5]])*s+T,.33*s,BLK,16); R([(0,0),(.16,0),(.24,.2),(.22,.42),(0,.42)],5.2,.6,3.3,'steel',(.8,.8,.8),18,None,.08)
    # hopper: smoked, beans to the middle, black lid with its paddle; the rail and two cups
    hx,hd_=-2.7,4.6; R([(0,0),(1.75,0),(1.85,.1),(1.9,.55),(2.7,1.5),(3.05,2.6),(3.08,2.75)],hx,hd_,14.4,'glass',(.55,.52,.48),52); R([(0,.12),(1.72,.12),(1.8,.55),(2.35,1.25),(2.1,1.55),(1.0,1.75),(0,1.8)],hx,hd_,14.4,'bean',(.20,.10,.05),40); r=rng(3); be=rv0([(0,-.30),(.17,0),(0,.30)],6,.5)
    for i in range(90): a,q=r.uniform(0,6.28),1.95*math.sqrt(r.uniform()); add('bean',be.xf(s=(s,s,s)).xf(M=euler(r.uniform(0,6),r.uniform(0,3),r.uniform(0,3)),t=T+np.array([hx+q*math.cos(a),hd_+q*math.sin(a),14.4+1.78-.10*q+r.uniform(-.04,.08)])*s),np.array((.26,.13,.06))*r.uniform(.7,1.3))
    R([(0,.52),(1.2,.5),(2.7,.40),(3.12,.26),(3.18,.08),(3.1,0),(2.9,.02)],hx,hd_,17.05,'dark',BLK,52); P,N,F=solid(lambda p:smax(np.abs(p[...,0])-.17,np.hypot(np.maximum(np.abs(p[...,1])-.6,0),p[...,2])-.62,.12),(-.4,-1.4,-.7),(.4,1.4,.8),.07,900); put('dark',(P,N,F),BLK,T+np.array([hx,hd_,17.6])*s,rot_z(.5),s)
    tb('steel',np.array(bend([[.6,2.0,14.3],[.6,2.0,15.1],[5.9,2.0,15.1],[5.9,2.0,14.3]],.35))*s+T,.13*s,(.88,.88,.88),10); tb('steel',np.array(bend([[5.9,2.,15.1],[5.9,9.4,15.1],[.6,9.4,15.1]],.35))*s+T,.13*s,(.88,.88,.88),10)
    for a,c in((2.3,3.9),(4.6,4.4)): cup=rv([(0,.1),(.62,.1),(.66,0),(.74,0),(.80,.2),(1.08,.8),(1.14,1.65),(1.16,1.72),(1.04,1.72),(.95,.85),(.6,.35),(0,.3)],44,.10).xf(s=(s,s,s)); add('ceramic',cup.xf(t=T+np.array([a,c,14.42])*s),WHT); add('ceramic',tube(spl([[a+1.0,c-.1,15.8],[a+1.55,c-.3,15.75],[a+1.62,c-.35,15.2],[a+1.0,c-.1,14.95]],16)*s+T,.13*s,9),WHT)
def jars():
    # three glass jars with cork lids: beans, pasta, oats
    r=rng(12)
    for i,(x,h,R0) in enumerate(((105.,13.2,2.9),(112.2,10.6,2.9),(119.4,8.2,2.9))):
        d=117.; add('glass',at(rv([(0,0),(R0-.25,0),(R0,.25),(R0,h-1.2),(R0-.12,h-.5),(R0-.45,h)],56,.5),x,d),(.92,.97,.95)); c=rv([(0,h-.35),(R0-.55,h-.35),(R0-.42,h+.1),(R0-.36,h+1.),(R0-.55,h+1.15),(0,h+1.15)],44,.25); add('bread',at(c,x,d),tone((.72,.52,.33),c.V,3,2.,.12)); fl=h*(.74,.80,.68)[i]
        if i==0:
            for k in range(46): a,q=r.uniform(0,6.28),(R0-.45)*math.sqrt(r.uniform()); a2=r.uniform(0,6.28); q2=min(R0-.42,q+.5); add('pasta',tube([[x+q*math.cos(a),d+q*math.sin(a),CT+.3],[x+q2*math.cos(a+.25),d+q2*math.sin(a+.25),CT+h*.82+r.uniform(-.7,.5)]],.13,6),np.array((.93,.74,.36))*r.uniform(.93,1.05))
        else:
            core=rv([(0,.25),(R0-.42,.25),(R0-.34,.4),(R0-.34,fl-.2),(R0-.8,fl),(0,fl+.15)],40,.5); col=((.60,.17,.12),(.86,.74,.52))[i-1]; add('bean',at(core,x,d),np.array(col)*.62); be=rv0([(0,-.36),(.21,-.12),(.21,.12),(0,.36)],6,.5) if i==1 else rv0([(0,-.08),(.26,0),(0,.10)],7,.5)
            for k in range(300 if i==1 else 270): a=r.uniform(-2.9,-.25); z=r.uniform(.45,fl-.1); q=R0-.40; add('bean',be.xf(M=rot_z(a)@euler(0,1.57 if i==1 else r.uniform(1.1,1.9),r.uniform(0,6)),t=(x+q*math.cos(a),d+q*math.sin(a),CT+z)),np.array(col)*r.uniform(.75,1.2))
            for k in range(60): a,q=r.uniform(0,6.28),(R0-.6)*math.sqrt(r.uniform()); add('bean',be.xf(M=euler(r.uniform(0,6),r.uniform(0,3),0),t=(x+q*math.cos(a),d+q*math.sin(a),CT+fl+.12)),np.array(col)*r.uniform(.8,1.2))
def loaf():
    x,d=131.4,116.; P,N,F=solid(lambda p:rbox(p-np.array([0,0,.55]),(6.6,3.6,.5),.32),(-6.9,-3.9,-.1),(6.9,3.9,1.2),.17,1800); put('woodx',(P,N,F),(.60,.37,.19),(x,d,CT),rot_z(.03))
    def f(p): q=ell(p,(0,0,1.5),(4.7,2.35,2.7)); s=smax(q,-(p[...,2]-.05),.35); k=np.zeros(p.shape[:-1]); 
    def f(p):
        s=smax(ell(p,(0,0,1.3),(4.7,2.35,2.75)),-(p[...,2]-.02),.4); g=np.inf
        for c in(-2.4,-.8,.8,2.4): e=(p[...,0]-c)*.80-p[...,1]*.52; s=s+.42*np.exp(-(e/.24)**2)*np.clip((p[...,2]-2.4)/1.2,0,1)-.20*np.exp(-((e-.42)/.22)**2)*np.clip((p[...,2]-2.4)/1.2,0,1)
        return s
    P,N,F=solid(f,(-5,-2.7,-.1),(5,2.7,4.4),.12,7000); z=P[:,2]; e=np.min([np.abs((P[:,0]-c)*.80-P[:,1]*.52) for c in(-2.4,-.8,.8,2.4)],0); C=lerp((.86,.60,.30),(.60,.30,.10),sstep(.6,3.2,z+.4*smooth_noise(P,3,.9))); C=lerp(C,(.95,.82,.58),np.exp(-(e/.26)**2)*sstep(2.5,3.3,z)*.85); C=lerp(C,(.96,.92,.84),np.clip(smooth_noise(P,5,2.2)-.55,0,1)*(N[:,2]>.3)*.7); put('bread',(P,N,F),C,(x-.8,d+.3,CT+1.06),rot_z(-.08))
    # a bread knife laid along the board
    bl=sheet(lambda u,v:np.stack([(u-.5)*7.4,(v-.5)*.95*(1-.35*np.clip(u-.85,0,1)/.15)+(.06*np.abs(((u*16)%1)-.5))*(v<.5),.05*np.sin(v*np.pi)],-1),97,7); add('steel',bl.xf(M=rot_z(.05),t=(x-.8,d-3.0,CT+1.16)),(.88,.88,.88)); P,N,F=solid(lambda p:smax(ell(p,(0,0,0),(2.1,.42,.34)),np.abs(p[...,2])-.30,.1),(-2.3,-.6,-.5),(2.3,.6,.5),.08,900); put('woodx',(P,N,F),(.28,.14,.07),(x+4.75,d-2.72,CT+1.32),rot_z(.05))
def carafe():
    px,pd=88.,107.; add('steel',at(rv([(0,0),(4.0,0),(4.2,.12),(4.25,.4),(4.25,3.5),(4.12,3.75),(3.95,3.8)],64,.35),px,pd),(.86,.86,.86)); add('dark',at(rv([(4.26,3.45),(4.34,3.5),(4.34,3.95),(4.26,4.0)],60,.2),px,pd),BLK); add('glass',at(rv([(4.05,3.8),(4.10,6.),(4.10,14.8),(4.16,15.2)],64,.8),px,pd),(.9,.95,.95)); add('tea',at(rv([(0,3.9),(3.95,3.9),(3.97,9.9),(3.8,10.0),(0,9.95)],56,.6),px,pd),(.52,.20,.05))
    add('brushed',at(rv([(2.25,6.),(2.32,5.8),(2.32,14.6),(2.6,15.0)],44,.5),px,pd),(.74,.74,.74)); add('steel',at(rv([(3.7,14.3),(4.28,14.4),(4.32,14.7),(4.32,16.3),(4.22,16.55),(3.9,16.7),(3.6,16.72),(2.6,16.95),(0,17.05)],64,.3),px,pd),(.88,.88,.88)); add('dark',at(rv([(4.33,16.2),(4.42,16.3),(4.42,16.6),(4.2,16.75)],60,.15),px,pd),BLK); add('steel',at(rv([(0,17.0),(.35,17.0),(.32,17.5),(.75,17.8),(.85,18.15),(.6,18.45),(0,18.55)],34,.12),px,pd),(.88,.88,.88))
    h=bend([[4.1,0,14.2],[6.6,0,14.2],[7.55,0,13.4],[7.55,0,4.6],[6.7,0,3.3],[4.2,0,3.3]],1.0)+[px,pd-.3,CT]; add('dark',tube(h,.60,18,lambda t:1-.22*np.abs(np.cos(t))**3),BLK)
    # the tall bottle brush behind it
    r=rng(2); q=spl([[96.6,120,CT],[96.4,120,CT+7],[96.7,120,CT+12.5]],16); tb('ceramic',q,np.linspace(.42,.24,16),(.70,.70,.72)); 
    for i in range(170): a=r.uniform(0,6.28); z=r.uniform(12.6,16.4); L=.95+.35*math.sin((z-12.6)*.8); tb('pasta',[[96.7,120,CT+z],[96.7+L*math.cos(a),120+L*math.sin(a),CT+z+.18]],.05,(.93,.90,.82),4)
def sinkside():
    p=rv([(0,0),(2.05,0),(2.2,.15),(2.24,.5),(2.24,7.),(2.1,7.9),(1.5,8.9),(.98,9.5),(.92,10.5)],60,.3); add('gloss',at(p,144.6,127.),(.13,.055,.02)); add('label',lab(sheet(lambda u,v:np.stack([2.28*np.sin((u-.5)*2.6),-2.28*np.cos((u-.5)*2.6),.9+6*v],-1),25,3),9).xf(t=(144.6,127.,CT))); add('ceramic',at(rv([(0,10.3),(1.05,10.3),(1.12,10.42),(1.12,11.5),(1.0,11.65),(.42,11.75),(.40,12.9),(.62,13.0),(.62,13.35),(.5,13.5),(0,13.5)],36,.16,lambda th,t,r_,z:1+.03*np.sign(np.cos(th*22))*((z>10.4)&(z<11.5))),144.6,127.),WHT); tb('ceramic',spl([[144.6,127.,CT+13.2],[143.5,126.3,CT+13.35],[142.5,125.8,CT+13.1],[142.2,125.7,CT+12.6]],16),np.linspace(.36,.24,16),WHT,14)
    for i,x in enumerate((150.5,156.7)):
        add('brushed',at(rv([(0,.0),(2.35,.0),(2.45,.10)],50,.3),x,127.),ST); add('glass',at(rv([(2.46,.1),(2.5,.3),(2.5,1.15),(2.46,1.25)],50,.3),x,127.),(.9,.95,.95)); add('steel',at(rv([(2.46,1.2),(2.5,1.4),(2.44,3.),(2.25,6.),(1.85,9.),(1.62,10.8),(1.60,11.5)],56,.4),x,127.),(.84,.84,.84)); add('dark',at(rv([(1.6,11.4),(1.72,11.5),(1.74,12.6),(1.66,13.6),(1.3,14.05),(0,14.15)],48,.2,lambda th,t,r_,z:1+.02*np.cos(th*18)*((z>11.7)&(z<13.4))),x,127.),(.07,.075,.085)); add('dark',lab(sheet(lambda u,v:np.stack([2.37*np.sin((u-.5)*.9),-2.37*np.cos((u-.5)*.9),4.0+.22*v],-1),9,2),0).xf(t=(x,127.,CT)),(.16,.16,.17))
    # faucet: broad foot, tall neck that arcs over, the pull-down head, a lever
    fx=168.; add('brushed',at(rv([(0,0),(2.7,0),(2.85,.12),(2.8,.38),(2.15,.75),(2.0,1.1),(1.98,9.4),(1.9,9.8),(1.5,10.1),(1.35,10.5)],56,.3),fx,128.),ST); t=np.linspace(0,1,70); a=np.clip((t-.40)/.50,0,1)*2.95; R=5.4; px=fx+R*(1-np.cos(a)); pu=CT+10+np.minimum(t/.40,1)*17.+R*np.sin(a); pd=128.-7.*np.linspace(0,1,70)**2; e=np.clip((t-.90)/.10,0,1); pu-=e*2.2; px+=e*.25; tb('brushed',np.c_[px,pd,pu],1.18,ST,28); E=np.array([px[-1],pd[-1],pu[-1]]); tb('brushed',[E,E+[.02,-.1,-.25],E+[.05,-.2,-.35],E+[.18,-.5,-3.2],E+[.26,-.7,-5.2],E+[.28,-.75,-5.6]],[1.2,1.2,1.36,1.5,1.72,1.66],ST,30); tb('dark',[E+[.02,-.1,-.24],E+[.03,-.12,-.33]],1.24,BLK,28); tb('dark',[E+[.28,-.75,-5.58],E+[.285,-.77,-5.8]],1.5,BLK,28)
    add('brushed',rv([(0,-.2),(1.25,-.2),(1.32,0),(1.32,3.6),(1.2,3.85),(0,3.9)],40,.25).xf(M=rot_y(math.pi/2),t=(fx+1.5,128,CT+5.6)),ST); tb('brushed',[[fx+4.5,127.7,CT+6.4],[fx+4.0,127.5,CT+8.2],[fx+3.4,127.3,CT+11.4],[fx+3.3,127.25,CT+11.9]],[.42,.46,.60,.42],ST,20)
    # the brush in its black pot, the spray bottle in its sleeve
    add('dark',at(rv([(0,0),(2.9,0),(3.1,.15),(3.15,.6),(3.15,3.7),(3.0,3.95),(2.7,3.95),(2.6,3.2),(0,3.)],56,.3),180.5,127.),(.06,.065,.07)); w=rv([(0,3.4),(1.9,3.4),(2.0,3.7),(1.95,4.3),(1.2,4.9),(.95,5.6),(1.25,6.4),(1.85,6.9),(1.95,7.6),(1.6,8.3),(.8,8.6),(0,8.65)],46,.22); add('woodx',at(w,180.5,127.),(.74,.50,.28))
    x,d=188.6,127.5; add('ceramic',at(rv([(0,0),(2.95,0),(3.12,.15),(3.15,.6),(3.15,4.2),(3.0,4.4),(2.85,4.4)],56,.3),x,d),WHT); add('glass',at(rv([(2.8,4.3),(2.8,8.),(2.6,9.3),(1.5,10.8),(1.05,11.4),(1.0,12.1)],56,.3),x,d),(.92,.97,.95)); add('tea',at(rv([(0,4.4),(2.7,4.4),(2.7,6.7),(0,6.75)],44,.4),x,d),(.86,.92,.80)); add('ceramic',at(rv([(0,11.9),(1.15,11.9),(1.2,12.05),(1.2,12.9),(1.05,13.05),(0,13.05)],36,.16,lambda th,t,r_,z:1+.03*np.sign(np.cos(th*20))*((z>12.)&(z<12.95))),x,d),WHT); P,N,F=solid(lambda p:smin(smax(rbox(p-np.array([-.4,0,1.]),(1.75,.62,.62),.3),(p[...,0]*.35+p[...,2]-1.72),.2),smin(rbox(p-np.array([0,0,.1]),(.62,.55,.6),.25),cone(p,(-2.1,0,1.05),(-2.6,0,1.05),.36,.30),.12),.25),(-3,-.9,-.6),(1.8,.9,2.),.085,2200); put('ceramic',(P,N,F),WHT,(x,d,CT+13.3)); tb('ceramic',spl([[x-1.05,d,CT+13.9],[x-1.5,d,CT+13.1],[x-1.45,d,CT+12.2],[x-1.75,d,CT+11.5]],14),np.linspace(.30,.20,14),WHT,12); tb('ceramic',[[x,d,CT+12],[x+.1,d,CT+5.]],.14,(.88,.9,.88),8)
def rack():
    K_=(.055,.058,.066); add('dark',slab(194.6,220.4,102.2,123.,CT,CT+1.0,.45,2.6),(.30,.32,.35)); 
    for d0,h in((104.,10.9),(108.6,7.0),(119.,8.6)): tb('dark',bend([[196,d0,CT+.9],[196,d0+(2.5 if h>10 else 0),CT+h],[219,d0+(2.5 if h>10 else 0),CT+h],[219,d0,CT+.9]],1.1),.40,K_,12)
    for i in range(12): tb('dark',bend([[197.2+i*1.86,108.6,CT+7.0],[197.2+i*1.86,109.4,CT+1.9],[197.2+i*1.86,118.,CT+1.9],[197.2+i*1.86,119.,CT+8.6]],1.),.24,K_,9)
    pl=lambda R:revolve(curve([(0,.05),(R*.52,.05),(R*.55,0),(R*.60,0),(R*.64,.16),(R*.90,.95),(R*.99,1.22),(R,1.32),(R*.975,1.38),(R*.90,1.16),(R*.64,.45),(0,.36)],.7,mn=2),56)
    for i,(x,R,c,rim) in enumerate(((200.1,8.3,(.93,.92,.88),(.34,.44,.52)),(203.8,8.1,(.93,.92,.88),(.34,.44,.52)),(207.5,7.0,(.46,.58,.54),(.55,.38,.24)),(211.2,7.0,(.46,.58,.54),(.55,.38,.24)),(214.9,6.2,(.84,.55,.40),(.55,.36,.24)))): p=pl(R); r=np.hypot(p.V[:,0],p.V[:,1])/R; C=lerp(c,rim,sstep(.94,.975,r)); C=lerp(C,rim,.7*np.exp(-((r-.78)/.014)**2)); add('ceramic',p.xf(M=rot_z(.12)@rot_y(1.30),t=(x,113.6,CT+R*.965+1.7)),C)
    m=rv([(0,.12),(1.5,.12),(1.6,0),(1.8,0),(2.05,.35),(2.15,1.5),(2.15,4.1),(2.12,4.35),(1.95,4.35),(1.92,1.4),(1.6,.5),(0,.45)],54,.25)
    for x,d,c in((198.6,103.6,(.20,.33,.42)),(216.6,103.4,(.90,.88,.82))): pass
def canister():
    x,d=226.5,111.; p=rv([(0,0),(4.3,0),(4.55,.15),(4.6,.6),(4.6,9.2),(4.68,9.35)],72,.45); C=lerp(np.ones((len(p.V),3))*[.93,.92,.88],(.13,.24,.36),np.exp(-((p.V[:,2]-.45)/.28)**2)); add('ceramic',at(p,x,d),C); add('ceramic',at(rv([(4.72,9.25),(4.85,9.35),(4.85,9.75),(4.7,9.95),(4.2,10.2),(2.4,10.75),(0,10.95)],72,.3),x,d),lerp(np.array([[.93,.92,.88]]),(.13,.24,.36),0.)); tb('ceramic',np.c_[x+4.86*np.cos(np.linspace(0,2*np.pi,73)),d+4.86*np.sin(np.linspace(0,2*np.pi,73)),np.full(73,CT+9.55)],.13,(.13,.24,.36),8); add('woodx',at(rv([(0,10.8),(.5,10.8),(.45,11.2),(.95,11.6),(1.1,12.1),(.8,12.6),(0,12.75)],36,.14),x,d),(.64,.40,.21))
    a=np.linspace(-.05,np.pi+.05,44); h=np.c_[x+5.25*np.cos(a),d-.6-4.75*np.sin(a),CT+7.6-4.6*np.sin(a)]; tb('steel',h,.20,(.86,.86,.86),10); tb('woodx',h[17:27],.52,(.64,.40,.21),16); [tb('steel',[[x+q*4.55,d-.6,CT+7.6],[x+q*5.2,d-.7,CT+7.6]],.42,(.86,.86,.86),14) for q in(-1,1)]
def oven():
    ox=246.; A=lambda a,b,c,d,e,f,m,col,bv=.4,st=2.4:add(m,slab(ox+a,ox+b,c,d,CT+e,CT+f,bv,st),col); A(-16,16,106,128,1.2,18.2,'brushed',ST,1.0)
    A(-14.8,8.9,105.55,106.3,2.2,17.0,'steel',(.40,.40,.41),.3); A(-13.6,7.7,105.35,105.75,3.2,14.2,'oven',(1.0,.42,.12),.1,1.4); 
    tb('steel',bend([[ox-12.8,106,CT+15.7],[ox-12.8,103.6,CT+15.7],[ox+6.9,103.6,CT+15.7],[ox+6.9,106,CT+15.7]],.7),.52,(.88,.88,.88),16)
    A(9.9,14.9,105.6,106.2,13.2,16.6,'gloss',(.012,.014,.018),.25); seg=dict(zip('0123456789',('abcdef','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abcdfg'))); sx=ox+10.5
    for ch in '3:50':
        if ch==':': [A(sx-ox+.05,sx-ox+.22,105.52,105.62,q,q+.17,'led',(.45,.85,1.),.02) for q in(14.5,15.2)]; sx+=.42; continue
        for g in seg[ch]: (a,b,c,d)=dict(a=(.08,.72,15.75,15.9),g=(.08,.72,14.85,15.),d=(.08,.72,13.95,14.1),f=(0,.15,14.95,15.8),b=(.65,.8,14.95,15.8),e=(0,.15,14.05,14.9),c=(.65,.8,14.05,14.9))[g]; A(sx-ox+a,sx-ox+b,105.52,105.62,c,d,'led',(.45,.85,1.),.03)
        sx+=1.12
    for z in(4.1,7.4,10.7): p=rv([(1.62,-.10),(1.62,.05),(1.32,.10),(1.26,.25),(1.18,1.15),(1.05,1.3),(0,1.34)],48,.12,lambda th,t,r_,q:1+.025*np.cos(th*24)*((q>.3)&(q<1.1))); add('steel',p.xf(M=rot_x(math.pi/2),t=(ox+12.4,105.9,CT+z)),(.84,.84,.84)); a=.6+z*.7; tb('led',[[ox+12.4+.45*math.cos(a),104.53,CT+z+.45*math.sin(a)],[ox+12.4+1.0*math.cos(a),104.53,CT+z+1.0*math.sin(a)]],.07,(1.,.55,.25),6)
    for a in(-13,13):
        for d in(108.5,125): add('dark',at(rv([(0,0),(1.1,0),(1.2,.15),(1.05,1.3),(0,1.3)],24,.2),ox+a,d),BLK)
def towels():
    q=np.linspace(0,2*np.pi,57); x0=262.; r=lambda y:3.6
    p=rv([(0,-7.4),(.75,-7.4),(3.55,-7.4),(3.68,-7.3),(3.68,7.3),(3.55,7.4),(.75,7.4),(0,7.4)],64,.6).xf(M=rot_y(math.pi/2),t=(269.6,122,UB-6.4)); add('towel',p,(.96,.95,.93)); add('towel',sheet(lambda u,v:np.stack([262.3+14.6*u,122-3.72-.25*np.sin(v*2.6+u*2)-.10*np.sin(u*26)*v,UB-6.4-6.8*v],-1),40,16),(.96,.95,.93)); tb('steel',bend([[260.4,122,UB],[260.4,122,UB-6.4],[278.8,122,UB-6.4],[278.8,122,UB]],.8),.36,(.86,.86,.86),12)
    def tw(u,v): z=5.0-26*v; return np.stack([194+(u-.5)*(8.4-1.4*np.sin(v*3)),CF-1.5-.5*np.sin(u*15+v*3)-.8*v,z],-1)
    t_=sheet(tw,40,40); s=np.sin(t_.V[:,2]*1.6)>.72; add('towel',t_,np.where(s[:,None],np.array([.34,.42,.48]),np.array([.88,.87,.84])))
def things():
    for f in(boards,crock,basil,fruit,bowls,coffee,espresso,carafe,jars,loaf,sinkside,rack,canister,oven,towels): f()
