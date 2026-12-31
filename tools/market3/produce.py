"""Fruit and vegetables, one at a time: Parts in tiles, standing on z=0's crest rules of the old kit (centred).
Each maker returns {mat: Part}; mat = sheet letter + '_' + surface (wax, matte, leaf, wet ...)."""
import numpy as np, math, json
from meshlib import *
from meshlib import densify
CELL=json.load(open('/home/claude/work/mk/atlas/F.json')); AW,AH=2048.,4096.
def uvc(cell,u,v,pad=2.0):
    x,y,w,h=CELL[cell]; return np.stack([(x+pad+np.clip(u,0,1)*(w-2*pad))/AW,(y+h-pad-np.clip(v,0,1)*(h-2*pad))/AH],-1)
def put(p,cell,u=None,v=None): q=p.copy(); u=p.UV[:,0] if u is None else u; v=p.UV[:,1] if v is None else v; q.UV=uvc(cell,u,v); return q
def flat(p,color): q=p.copy(); q.UV=uvc(color,np.full(len(p.V),.5),np.full(len(p.V),.5)); return q
def D(*a):
    o={}
    for m,p in a: o.setdefault(m,[]).append(p)
    return {m:join(l) for m,l in o.items()}
LOD={2:(40,26),1:(26,16),0:(14,9)}
def body(seed,lod,prof,cell,lump=.02,lobes=0,lob=.0,spin=True,cavity=None,sq=1.0):
    """a turned body from (r,z) control points through a smooth curve; soft lumps; its own turn of the skin"""
    r=rng(seed); n,m=LOD[lod]; P=np.array(prof,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t/=t[-1]
    from scipy.interpolate import PchipInterpolator as PI
    q=np.linspace(0,1,m); R=np.maximum(PI(t,P[:,0])(q),0); Z=PI(t,P[:,1])(q); ph=r.uniform(0,6.28,4); am=r.normal(0,lump,4)
    def rad(th,tt,rr,z): return 1+am[0]*np.cos(th+ph[0])+am[1]*np.cos(2*th+ph[1])+am[2]*np.cos(3*th+ph[2])*tt+(lob*np.cos(lobes*th+ph[3]) if lobes else 0)
    p=revolve(np.c_[R,Z],n,rad); u=p.UV[:,0].copy(); v=(p.V[:,2]-Z.min())/(Z.max()-Z.min())
    lat=p.UV[:,1]; o=int(r.integers(0,8))/8 if spin else 0
    # the seam moves with the turn: shift only by turning the mesh, so the skin still closes
    p.UV=np.c_[u,lat]; q_=put(p,cell); a=o*2*math.pi+r.uniform(0,.7); q_=q_.xf(M=rot_z(a)); q_.lat=lat; return q_
def stem(z0,h,r0,r1,bend,seed,col='stem',n=6):
    r=rng(seed+991); a=r.uniform(0,6.28); b=bend*r.uniform(.6,1.3); pts=[[b*(t**2)*math.cos(a),b*(t**2)*math.sin(a),z0+h*t] for t in np.linspace(0,1,5)]; return flat(tube(pts,np.linspace(r0,r1,5),n),col)
def apple(seed=0,lod=1,kind='red'):
    r=rng(seed); k=r.uniform(.94,1.05); pr=[(0,-.60),(.14,-.66),(.34,-.78),(.55,-.75),(.80,-.50),(.97,-.10),(1.0,.18),(.93,.48),(.74,.71),(.48,.79),(.26,.70),(.12,.52),(.03,.40),(0,.38)]
    if kind=='red': pr=[(a*(1 if b>-.1 else .965),b*1.05) for a,b in pr]
    p=body(seed,lod,[(a,b*k) for a,b in pr],{'red':'apple_red','green':'apple_green','pink':'apple_pink'}[kind],.018,5,.012)
    if lod==0: return D(('F_wax',p),('F_matte',stem(.42*k,.62,.05,.05,.25,seed,n=4)))
    c=flat(revolve([(.17,.545),(.08,.43),(0,.40)],8),'stem').xf(s=(1,1,k)); return D(('F_wax',p),('F_matte',join([stem(.38*k,.72,.055,.075,.30,seed)])))
def orange(seed=0,lod=1,kind='orange'):
    r=rng(seed); k=r.uniform(.93,.99); pr=[(0,-.93),(.10,-.945),(.40,-.88),(.72,-.68),(.93,-.36),(1,0),(.93,.36),(.72,.67),(.42,.86),(.16,.915),(.07,.885),(0,.875)]
    if kind=='lemon': pr=[(0,-1.22),(.07,-1.19),(.13,-1.08),(.30,-.94),(.58,-.70),(.76,-.36),(.82,0),(.76,.36),(.58,.72),(.32,.98),(.20,1.08),(.10,1.12),(0,1.12)]; k=1
    if kind=='lime': pr=[(a*.80,b*.86) for a,b in pr]
    p=body(seed,lod,[(a,b*k) for a,b in pr],kind,.012); o=[('F_peel',p)]
    top=max(b for a,b in pr)*k; o.append(('F_matte',flat(revolve([(.10,top-.045),(.085,top+.012),(0,top+.02)],6),'stemg'))); return D(*o)
def halfcut(kind='orange',seed=0,R=1.0):
    """a half, its cut face up"""
    n=36; pr=[(0,-.92),(.4,-.86),(.72,-.66),(.93,-.35),(1,0)]; p=body(seed,1,[(a*R,b*R) for a,b in pr],{'orange':'orange','melon':'melon','lemon':'lemon','lime':'lime'}[kind],0)
    a=np.linspace(0,2*np.pi,n+1)[:-1]; V=np.r_[[[0,0,.0]],np.c_[np.cos(a)*R,np.sin(a)*R,a*0]]; F=[[0,i+1,(i+1)%n+1] for i in range(n)]; f=Part(V,F,UV=uvc('cut_'+kind,.5+.485*V[:,0]/R,.5+.485*V[:,1]/R)); return D(('F_peel' if kind!='melon' else 'F_wax',p),('F_wet',f))
def tomato(seed=0,lod=1):
    r=rng(seed); k=r.uniform(.72,.80); pr=[(0,-.96),(.3,-.98),(.62,-.86),(.90,-.50),(1,-.02),(.95,.42),(.76,.76),(.50,.90),(.27,.88),(.12,.78),(0,.74)]
    p=body(seed,lod,[(a,b*k) for a,b in pr],'tomato',.015,int(r.integers(4,7)),.016); o=[('F_wax',p)]; z=.80*k
    for i in range(5):       # the green star
        a=i*2*math.pi/5+r.uniform(-.15,.15); L=r.uniform(.42,.62); lift=r.uniform(-.02,.16)
        def f(u,v,a=a,L=L,lift=lift): w=.13*(1-v)**.7*np.sin(np.pi*np.clip(v*.86+.14,0,1))**.5; x=v*L; y=(u-.5)*2*w; zz=z+.02+.10*np.sin(v*2.6)*(1-v*.4)+lift*v**2-.16*v**2*(1-lift*3); return np.stack([x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a),zz],-1)
        q=sheet(f,2 if lod<2 else 3,4,double=True); o.append(('F_leaf',flat(q,'stemg')))
    o.append(('F_matte',stem(z-.02,.36,.055,.07,.12,seed,'stemg',5))); return D(*o)
def onion(seed=0,lod=1,kind='y',R=.8):
    r=rng(seed); k=r.uniform(.92,1.02); pr=[(0,-.86),(.14,-.87),(.30,-.83),(.62,-.66),(.90,-.32),(1,.02),(.93,.36),(.70,.64),(.42,.82),(.22,.95),(.13,1.08),(.10,1.22),(.13,1.32),(0,1.30)]
    p=body(seed,lod,[(a*R,b*R*k) for a,b in pr],'onion_'+kind,.022); o=[('F_skin',p)]
    for i in range(3 if lod else 2):    # dry ends of skin at the neck
        a=r.uniform(0,6.28); L=r.uniform(.22,.42)
        def f(u,v,a=a,L=L): w=.10*(1-v*.8); x=.05+.16*v; return np.stack([(x*np.cos(a)-(u-.5)*2*w*np.sin(a))*R,(x*np.sin(a)+(u-.5)*2*w*np.cos(a))*R,(1.20*k+L*v)*R],-1)
        o.append(('F_leaf',put(sheet(f,2,3,double=True),'onion_'+kind)))
    for i in range(7 if lod else 0): a=r.uniform(0,6.28); o.append(('F_matte',flat(tube([[.06*R*math.cos(a),.06*R*math.sin(a),-.86*R*k],[.2*R*math.cos(a),.2*R*math.sin(a),-1.0*R*k]],[.018,.006],3,caps=False),'stem')))
    return D(*o)
def potato(seed=0,lod=1,R=1.45):
    r=rng(seed); a,b,c=R*r.uniform(.96,1.04),R*r.uniform(.68,.78),R*r.uniform(.60,.68); n,m=LOD[lod]; t=np.linspace(0,np.pi,m); p=revolve(np.c_[np.sin(t),-np.cos(t)],n); V=p.V; d=smooth_noise(V,seed,1.1)*.085+smooth_noise(V,seed+5,2.6)*.022
    p.V=V*(1+d)[:,None]*[b,c,a]; q=put(p,'potato').xf(M=rot_y(math.pi/2)); return {'F_matte':q}
def lettuceish(seed=0,lod=1,R=2.0,kind='cabbage'):
    """a head from the scan, its ribs standing out by the scan's own light, wrapped in loose outer leaves"""
    import cv2; r=rng(seed); n,m={2:(72,44),1:(48,30),0:(20,13)}[lod]; t=np.linspace(0,np.pi,m); p=revolve(np.c_[np.sin(t),-np.cos(t)],n); u,v=p.UV[:,0],p.UV[:,1]
    global _CAB
    try: _CAB
    except NameError: g=cv2.imread('/home/claude/work/mk/atlas/F.png'); x,y,w,h=CELL['cabbage']; g=g[y:y+h,x:x+w].astype(np.float32).mean(2)/255; _CAB=cv2.GaussianBlur(g,(0,0),3)-cv2.GaussianBlur(g,(0,0),40)
    hgt=_CAB[np.clip(((1-v)*511).astype(int),0,511),np.clip((u%1*1023).astype(int),0,1023)]; e=np.sin(np.pi*v)**.4; d=hgt*.42*e+smooth_noise(p.V,seed,1.0)*.035
    d[u>.999]=d[u<.001][:1].mean() if False else d[u>.999]; p.V=p.V*(1+d)[:,None]*R*[1,1,.96]
    # close the seam: the last ring takes the first's place
    a=np.where(u<1e-6)[0]; b=np.where(u>1-1e-6)[0]; a=a[np.argsort(v[a])]; b=b[np.argsort(v[b])]
    if len(a)==len(b): p.V[b]=p.V[a]
    q=put(p,'cabbage').xf(M=rot_z(r.uniform(0,6.28))); o=[('F_skin',q)]; lc=np.array([1.45,1.22,1.35])*r.uniform(.94,1.05)
    for i in range({2:5,1:4,0:2}[lod]):
        a0=i*2*math.pi/5+r.uniform(-.3,.3); wd=r.uniform(.75,1.0); op=r.uniform(.05,.20); sd=r.uniform(0,9)
        def f(uu,vv,a0=a0,wd=wd,op=op,sd=sd):
            la=-1.35+vv*2.0; w=wd*np.sin(np.pi*np.clip(vv*.80+.16,0,1))**.6; th=a0+(uu-.5)*2*w; rr=R*(1.03+op*vv**2*1.2+.035*np.sin(uu*21+sd)*vv+.05*np.sin(uu*47+sd*2)*vv**4); return np.stack([rr*np.cos(la)*np.cos(th),rr*np.cos(la)*np.sin(th),rr*np.sin(la)*.96],-1)
        g=sheet(f,{2:15,1:11,0:6}[lod],{2:12,1:9,0:5}[lod],double=True); g2=put(g,'leaf',.5+(g.u-.5)*.92,g.v); g2.C[:]=lc; g2.C*=(1.25-.35*np.clip(g.v,0,1))[:,None]; o.append(('F_leaf',g2))
    return D(*o)
def watermelon(seed=0,lod=2,a=4.0,b=3.0):
    r=rng(seed); n,m={2:(56,36),1:(36,22),0:(20,12)}[lod]; t=np.linspace(0,np.pi,m); p=revolve(np.c_[np.sin(t)**.94,-np.cos(t)],n); V=p.V*(1+smooth_noise(p.V,seed,.7)*.018)[:,None]*[b,b,a]; p.V=V
    q=put(p,'melon').xf(M=rot_z(r.uniform(0,6.28))).xf(M=rot_y(math.pi/2)); q.V[:,2]+=b; st=flat(tube([[a*.985,0,b],[a*1.03,.05,b+.05],[a*1.06,.22,b+.2]],[.10,.08,.09],7),'stem'); return D(('F_wax',q),('F_matte',st))
def banana(seed=0,lod=1,L=4.6,bend=1.0):
    """hangs from the origin down, its curve toward +x; five soft edges"""
    r=rng(seed); k={2:18,1:12,0:7}[lod]; n={2:14,1:10,0:6}[lod]; t=np.linspace(0,1,k); ang=(t-.10)*bend*1.15; s=L/(k-1); x=np.r_[0,np.cumsum(np.sin(ang[:-1])*s)]; z=-np.r_[0,np.cumsum(np.cos(ang[:-1])*s)]
    rad=.50*np.interp(t,[0,.06,.13,.24,.45,.75,.90,.965,1],[.22,.24,.46,.86,1,.98,.66,.30,.20])*r.uniform(.94,1.04); tw=r.uniform(-.2,.2)
    p=tube(np.c_[x,t*0+tw*t*t,z],rad,n,section=lambda th:1+.045*np.abs(np.cos(th*2.5))**3-.02,caps=True); q=put(p,'banana',p.UV[:,0],1-p.UV[:,1]); return {'F_wax2':q}
def bunch(seed=0,nf=(5,4),L=4.6,lod=1):
    """a hand of bananas hung by its crown (at the origin): two rows of fingers, close, each its own bend"""
    r=rng(seed); o=[('F_matte',flat(tube([[0,0,.55],[0,0,.1],[0,.06,-.25]],[.20,.30,.36],8),'stemg').tint([.75,.62,.5]))]
    for row,n in enumerate(nf):
        for i in range(n):
            f=(i-(n-1)/2)/max(1,(n-1)/2); yaw=-math.pi/2+f*.95+r.uniform(-.06,.06); b=banana(seed*31+row*9+i,lod,L*(1-.05*abs(f))*r.uniform(.95,1.03)*(1-.05*row),r.uniform(.82,1.05))
            M=rot_z(yaw)@rot_y(-(.34-.22*row)+r.uniform(-.04,.04)); sh=[f*.30,.10+.34*row,-.12-.10*row]
            for m,p in b.items(): o.append((m,p.xf(M=M,t=sh)))
    return D(*o)
def pineapple(seed=0,lod=1,R=1.35,H=3.6):
    r=rng(seed); nu,nv={2:(72,44),1:(54,32),0:(20,14)}[lod]; t=np.linspace(0,1,nv); prof=np.interp(t,[0,.06,.2,.5,.8,.95,1],[.55,.80,.96,1,.90,.66,.40]); p=revolve(np.c_[prof*R,t*H],nu); u,v=p.UV[:,0],p.V[:,2]/H
    n=9; fx=((u*n+v*n*.8)%1)-.5; fy=((u*n-v*n*.8)%1)-.5; e=np.maximum(np.abs(fx),np.abs(fy)); bm=(1-sstep(.22,.5,e))*.13; d=p.V[:,:2]/np.maximum(np.hypot(p.V[:,0],p.V[:,1]),1e-6)[:,None]; p.V[:,:2]+=d*(bm*np.sin(np.pi*np.clip(v,.05,.95)))[:,None]; p.UV=np.c_[u,v]; o=[('F_matte',put(p,'pineapple'))]
    for i in range({2:46,1:34,0:16}[lod]):       # the crown
        k=i/45; a=i*2.39996; L=(2.5-1.0*abs(k-.55))*r.uniform(.85,1.1); op=1.15*(1-k)**1.1+.10; w=.24*(1-.3*k)
        def f(uu,vv,a=a,L=L,op=op,w=w): x=.16+L*np.sin(op*(.35+vv*.75))*vv; zz=H-.05+L*np.cos(op*(.35+vv*.75))*vv; hw=w*(1-vv)**.8*np.minimum(1,vv*6+.55); y=(uu-.5)*2*hw; dip=-.10*(1-np.abs(uu-.5)*2)*(1-vv); return np.stack([(x+dip)*np.cos(a)-y*np.sin(a),(x+dip)*np.sin(a)+y*np.cos(a),zz],-1)
        g=sheet(f,3,5 if lod else 3,double=True); c=put(g,'leaf',.5+(g.u-.5)*.5,.15+.7*g.v); c.C[:]=lerp([.62,.80,.62],[1.05,1.0,.75],r.uniform(0,1)*np.ones(len(c.V))); o.append(('F_leaf',c))
    return D(*o)
def pepper(seed=0,lod=1,col='pepr'):
    r=rng(seed); pr=[(0,-1.0),(.22,-1.06),(.50,-1.02),(.74,-.70),(.88,-.1),(.95,.45),(.84,.80),(.55,.93),(.28,.84),(.10,.70),(0,.68)]; p=body(seed,lod,pr,'tomato',.03,int(r.integers(3,5)),.15); p=flat(p,col); return D(('F_wax',p),('F_matte',stem(.66,.62,.10,.13,.25,seed,'stemg')))
def lump(seed,lod,pr,cell=None,col=None,mat='F_skin',lb=.02,st=None):
    p=body(seed,lod,pr,cell or 'potato',lb); p=flat(p,col) if col else p; o=[(mat,p)]
    if st: o.append(('F_matte',stem(*st,seed)))
    return D(*o)
def pear(seed=0,lod=1): p=lump(seed,lod,[(0,-.92),(.2,-.96),(.6,-.84),(.88,-.45),(.92,-.05),(.74,.42),(.50,.85),(.38,1.15),(.22,1.32),(.06,1.28),(0,1.25)],'apple_green',st=(1.22,.6,.045,.06,.2)); p['F_skin'].C[:]=[1.18,1.0,.86]; return p
def cantaloupe(seed=0,lod=1,R=2.6): return lump(seed,lod,[(0,-.98),(.35,-.93),(.72,-.68),(.95,-.3),(1,0),(.95,.32),(.72,.70),(.35,.94),(.08,.97),(0,.93)],'cantaloupe',mat='F_matte',lb=.008) if R==1 else {k:p.xf(s=(R,R,R)) for k,p in cantaloupe(seed,lod,1).items()}
def eggplant(seed=0,lod=1): return lump(seed,lod,[(0,-1.7),(.4,-1.64),(.80,-1.2),(.90,-.6),(.72,.2),(.52,.9),(.44,1.3),(.2,1.45),(0,1.45)],None,'eggp','F_wax',st=(1.4,.5,.12,.15,.2))
def carrot(seed=0,lod=1):
    p=lump(seed,lod,[(0,-2.3),(.08,-2.1),(.2,-1.3),(.34,0),(.46,1.2),(.44,1.5),(.2,1.62),(0,1.58)],None,'carrot','F_matte',.03); r=rng(seed); o=[('F_matte',p['F_matte'])]
    for i in range(7 if lod else 4):
        a=r.uniform(0,6.28); s=r.uniform(.5,1.1); o.append(('F_leaf',flat(tube([[0,0,1.5],[.2*s*math.cos(a),.2*s*math.sin(a),2.6],[.7*s*math.cos(a),.7*s*math.sin(a),3.6]],[.06,.05,.09],4),'leafl' if i%2 else 'leafd')))
    return D(*o)
def leafy(seed=0,lod=1,R=1.7,col=(1,1,1)):
    """a loose open lettuce or bunch of greens"""
    r=rng(seed); o=[]
    for i in range({2:22,1:15,0:9}[lod]):
        k=i/21; a0=i*2.39996; op=1.25*(1-k*.75); L=R*(1.15-.35*k)*r.uniform(.9,1.1); sd=r.uniform(0,9); wd=.85*L
        def f(uu,vv,a0=a0,op=op,L=L,sd=sd,wd=wd):
            w=wd*np.sin(np.pi*np.clip(vv*.72+.10,0,1))**.8*.62; y=(uu-.5)*2*w; ru=.10*L*np.sin(uu*23+sd)*vv**2*np.abs(uu-.5)*2+.07*L*np.sin(uu*9+sd)*vv**3; s=op*(.25+vv*.9); x=L*np.sin(s)*vv+ru*np.cos(s); z=L*1.15*np.cos(s)*vv+ru*np.sin(s)-.25*R; return np.stack([x*np.cos(a0)-y*np.sin(a0),x*np.sin(a0)+y*np.cos(a0),z],-1)
        g=sheet(f,{2:9,1:7,0:4}[lod],{2:7,1:5,0:4}[lod],double=True); q=put(g,'leaf'); q.C[:]=np.array(col)*np.array([1.45,1.30,1.35])*r.uniform(1.1,1.4); o.append(('F_leaf',q))
    return D(*o)
