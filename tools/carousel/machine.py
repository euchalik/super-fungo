"""THE MACHINE (v1286): one sixteenth of the carousel, drawn sixteen times; the pavilion round it; the brass ring's arm; the tub and the mounting steps. Tiles; ring's middle at the origin, the viewer at -y, h up from the deck"""
import numpy as np,math,json
TAU=2*math.pi; N=16; DP=13.; R=N*DP/TAU; RL=R-2.1; RI=(23.8,17.0); HB=17.; HR=22.; EDGE=R+2.5; RB=R+3.0; HALF=math.pi/N
class K:
    def __init__(s): s.m={}
    def put(s,m,P,Nn,F,C,UV=None):
        P=np.asarray(P,float); F=np.asarray(F,int); C=np.broadcast_to(np.asarray(C,float),(len(P),3)); UV=np.zeros((len(P),2)) if UV is None else np.asarray(UV,float); q=s.m.setdefault(m,dict(P=[],N=[],F=[],C=[],UV=[],n=0)); q['P'].append(P); q['N'].append(np.asarray(Nn,float)); q['F'].append(F+q['n']); q['C'].append(C); q['UV'].append(UV); q['n']+=len(P)
    def done(s): return {m:{k:np.concatenate(v) for k,v in q.items() if k!='n'} for m,q in s.m.items()}
nr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
pol=lambda a,r,h:np.stack(np.broadcast_arrays(np.sin(a)*r,-np.cos(a)*r,h),-1).astype(float)
def box(o,m,c,half,ax=None,col=(1,1,1),b=.05,uvk=.25):
    """a beam with worn (beveled) edges. ax: 3x3, rows = its own axes"""
    ax=np.eye(3) if ax is None else np.asarray(ax,float); h=np.asarray(half,float); b=min(b,h.min()*.5)
    for a in range(3):
        u,v=(a+1)%3,(a+2)%3
        for s in(-1,1):
            q=[];n=[]
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): p=np.zeros(3); p[a]=s*h[a]; p[u]=i*(h[u]-b); p[v]=j*(h[v]-b); q.append(p); e=np.zeros(3); e[a]=s; e[u]=i*.0; n.append(e)
            f=[[0,1,2],[0,2,3]] if s>0 else [[0,2,1],[0,3,2]]; q=np.array(q); uv=q[:,[u,v]]*uvk; uv=uv if h[u]>h[v] else uv[:,::-1]; o.put(m,q@ax+c,np.array(n)@ax,f,np.array(col)*(1.0 if a==2 and s>0 else .93),uv)
            for w,x in((u,v),(v,u)):
                for t in(-1,1):
                    if (a>w): continue
                    p0=np.zeros(3);p0[a]=s*h[a];p0[w]=t*(h[w]-b); p1=np.zeros(3);p1[a]=s*(h[a]-b);p1[w]=t*h[w]; L=np.zeros(3);L[x]=h[x]-b; q=np.array([p0-L,p0+L,p1+L,p1-L]); e=np.zeros(3); e[a]=s; e[w]=t; e=nr(e); f=np.array([[0,1,2],[0,2,3]]); g=np.cross(q[1]-q[0],q[2]-q[0]); f=f if g@e>0 else f[:,::-1]; o.put(m,q@ax+c,np.tile(e@ax,(4,1)),f,np.array(col)*1.10,q[:,[x,w]]*uvk)
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):
                g=np.array([sx,sy,sz],float); q=np.array([[g[k]*(h[k] if k==a else h[k]-b) for k in range(3)] for a in range(3)]); f=np.array([[0,1,2]]); f=f if np.cross(q[1]-q[0],q[2]-q[0])@g>0 else f[:,::-1]; o.put(m,q@ax+c,np.tile(nr(g)@ax,(3,1)),f,np.array(col)*1.12)
def lathe(o,m,prof,c=(0,0,0),seg=14,col=(1,1,1),uv=None,axis=None,a0=0,a1=TAU,tw=0,lob=0):
    """turned on a lathe: prof = [(radius, height)...]"""
    p=np.array(prof,float); p=p[::-1] if ((p[1:,0]+p[:-1,0])*np.diff(p[:,1])).sum()<0 else p; n=len(p); a=np.linspace(a0,a1,seg+1); d=np.gradient(p,axis=0); A,_=np.meshgrid(a,range(n)); r=p[:,:1]; tA=A+tw*p[:,1:2]; rr=r*(1+lob*np.cos(tA*2)) if lob else r; P=np.stack([np.cos(A)*rr,np.sin(A)*rr,np.broadcast_to(p[:,1:2],A.shape)],-1); nn=np.stack([np.cos(A)*d[:,1:2],np.sin(A)*d[:,1:2],np.broadcast_to(-d[:,:1],A.shape)],-1)
    F=[]; 
    for i in range(n-1):
        for j in range(seg): q=i*(seg+1)+j; F+=[[q,q+1,q+seg+2],[q,q+seg+2,q+seg+1]]
    P=P.reshape(-1,3); nn=nr(nn.reshape(-1,3)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; U=np.stack([A/TAU,np.broadcast_to((s/s[-1])[:,None],A.shape)],-1).reshape(-1,2)
    if uv: U=np.array(uv(U[:,0],U[:,1])).T
    if axis is not None: P=P@axis; nn=nn@axis
    C=np.asarray(col,float); C=np.repeat(C,seg+1,0) if C.ndim==2 else C; o.put(m,P+np.asarray(c,float),nn,F,C,U)
    X=np.eye(3) if axis is None else np.asarray(axis,float)      # both ends shut
    for e,k in((0,1),(n-1,n-2)):
        r_=p[e,0]
        if r_<1e-4: continue
        z=-1. if e==0 else 1.; aa=np.linspace(a0,a1,seg+1); rim=(r_*(1+lob*np.cos((aa+tw*p[e,1])*2)) if lob else r_+0*aa); q=np.r_[np.c_[np.cos(aa)*rim,np.sin(aa)*rim,0*aa+p[e,1]],[[0,0,p[e,1]]]]; f=np.array([[i,i+1,seg+1] for i in range(seg)]); f=f if (z>0)==((a1-a0)>0) else f[:,::-1]; uu=U[e*(seg+1):e*(seg+1)+seg+1]; o.put(m,q@X+np.asarray(c,float),np.tile(np.array([0,0,z])@X,(len(q),1)),f,(C if C.ndim==1 else C[e*(seg+1)]),np.r_[uu,uu[:1]])
def basis(a):  # rows: along the ring, toward the viewer's side (out), up
    return np.array([[math.cos(a),math.sin(a),0],[math.sin(a),-math.cos(a),0],[0,0,1.]])
def quad(o,m,p,n,col=(1,1,1),uv=((0,1),(1,1),(1,0),(0,0)),sub=1): o.put(m,p,np.tile(n,(4,1)),[[0,1,2],[0,2,3]],col,uv)
def face(o,m,a,r,x0,x1,h0,h1,uv=(0,0,1,1),col=(1,1,1),out=1,lean=0.):      # an upright picture on the ring, its foot h0; seen from outside
    B=basis(a); c=pol(a,r,0.); q=np.array([c+B[0]*x0+[0,0,h0],c+B[0]*x1+[0,0,h0],c+B[0]*x1+[0,0,h1]-B[1]*lean,c+B[0]*x0+[0,0,h1]-B[1]*lean]); u=np.array([[uv[0],uv[3]],[uv[2],uv[3]],[uv[2],uv[1]],[uv[0],uv[1]]]); f=[[0,1,2],[0,2,3]] if out>0 else [[0,2,1],[0,3,2]]; o.put(m,q,np.tile(B[1]*out,(4,1)),f,col,u)
CREAM=(.90,.87,.78); SAGE=(.62,.69,.58); GOLD=(.86,.62,.24); RED=(.52,.075,.06); DRED=(.24,.035,.03); IRON=(.07,.07,.08); BRASS=(.90,.66,.28); WAL=(.40,.20,.10)
def bulb(o,c,i,k=1.):
    lathe(o,'iron',[(.10*k,.16*k),(.10*k,.0)],c,7,(.80,.74,.62)); lathe(o,'bulb',[(.07*k,0),(.15*k,-.10*k),(.205*k,-.24*k),(.17*k,-.37*k),(.02*k,-.44*k)],c,9,((i%8)/8.,1,1)); q=np.array(c)+[0,0,-.22*k]; o.put('halo',np.tile(q,(4,1)),np.tile([0,-1.,0],(4,1)),[[0,1,2],[0,2,3]],((i%8)/8.,k,1),[[0,0],[1,0],[1,1],[0,1]])
def sector():
    o=K(); a=np.linspace(-HALF,HALF,9); rs=np.array([4.,8,13,18,23,28,32,35,EDGE]); 
    A,Rr=np.meshgrid(a,rs); P=pol(A,Rr,0.).reshape(-1,3); F=[[i*9+j,(i+1)*9+j,(i+1)*9+j+1] for i in range(8) for j in range(8)]+[[i*9+j,(i+1)*9+j+1,i*9+j+1] for i in range(8) for j in range(8)]
    F=np.array(F); g=np.cross(P[F[0,1]]-P[F[0,0]],P[F[0,2]]-P[F[0,0]])[2]; F=F if g>0 else F[:,::-1]; B=basis(0); o.put('wood',P,np.tile([0,0,1.],(len(P),1)),F,(1,1,1),np.stack([P[:,0]/9.,P[:,1]/6.5],-1))      # the planks of a wedge lie one way; the next wedge's turn: the seams are theirs
    for s_ in(-1,1): e=pol(s_*HALF,np.array([5.,EDGE]),.012); B=basis(s_*HALF); w=B[0]*.035; q=np.array([e[0]-w,e[0]+w,e[1]+w,e[1]-w]); o.put('iron',q,np.tile([0,0,1.],(4,1)),[[0,1,2],[0,2,3]] if np.cross(q[1]-q[0],q[2]-q[0])[2]>0 else [[0,2,1],[0,3,2]],(.10,.05,.03))
    def band(m,r0,r1,h0,h1,col,uv=None,n=16):      # round the rim
        t=np.linspace(-HALF,HALF,n+1); P=np.concatenate([pol(t,r0,h0),pol(t,r1,h1)]); nn=pol(t,1.,0.); up=(r0-r1); nn=nr(nn*(h1-h0)+np.array([0,0,1.])*up) if abs(h1-h0)+abs(up)>0 else nn; F=[[i,i+1,n+2+i] for i in range(n)]+[[i,n+2+i,n+1+i] for i in range(n)]; u=np.linspace(0,1,n+1); U=np.r_[np.c_[u,0*u+1],np.c_[u,0*u]] if uv is None else np.r_[np.c_[uv[0]+(uv[2]-uv[0])*u,0*u+uv[3]],np.c_[uv[0]+(uv[2]-uv[0])*u,0*u+uv[1]]]; o.put(m,P,np.r_[nn,nn],F,col,U)
    band('brass',EDGE,EDGE,-.16,.0,BRASS); band('brass',EDGE+.05,EDGE,-.16,-.15,BRASS); band('paint',EDGE-.01,EDGE-.01,-.58,-.14,(.13,.06,.04)); band('paint',EDGE-.5,EDGE-.5,-4.6,-.5,RED); band('paint',EDGE-.30,EDGE-.42,-4.6,-4.2,GOLD); band('paint',EDGE-.42,EDGE-.48,-4.2,-4.05,(.97,.80,.45)); band('board',EDGE-.10,EDGE-.10,-2.35,-.50,(1,.985,.95),(0,.735,1,.995))
    for i in range(4):      # looking-glasses in gold frames along the skirt
        t=(i+.5)/4*2*HALF-HALF; B=basis(t); c=pol(t,EDGE-.44,-3.15); ax=np.array([B[0],B[2],B[1]]); el=ax*np.array([[1.25],[.62],[1.]]); lathe(o,'gold',[(.98,-.05),(1.02,.08),(.90,.17),(.80,.12),(.77,.03)],c,26,GOLD,axis=el); lathe(o,'mirror',[(.79,.05),(.55,.10),(.0,.11)],c,20,(1,1,1),axis=el)
        for s_ in(-1,1): c2=pol(t+s_*.5/4*2*HALF*.98,EDGE-.44,-3.15); lathe(o,'jewel',[(.17,.03),(.14,.10),(.0,.15)],c2,8,((.65,.05,.06),(.95,.72,.15))[i%2],axis=ax); lathe(o,'gold',[(.26,.0),(.25,.07),(.17,.09)],c2,10,GOLD,axis=ax)
    n=0
    for k,r in enumerate((RL,)+RI):      # the ring beams
        t0=(1.5/r if k==0 else 0); L=2*HALF; 
        for s_ in(-1,1):
            a0,a1=(t0,HALF); m=s_*(a0+a1)/2; B=basis(m); ln=2*r*math.sin((a1-a0)/2); c=pol(m,r*math.cos((a1-a0)/2),HB-.36+(0 if k==0 else -.2*k)); box(o,'paint',c,(ln/2+.03,.50 if k==0 else .28,.36),B,SAGE,.07)
            if k==0:
                box(o,'paint',pol(s_*(t0+.02),r,HB-.36),(.13,.60,.46),basis(s_*t0),CREAM,.06)
                lathe(o,'iron',[(.09,0),(.09,HR-HB)],pol(s_*(HALF-.02),r,HB),7,IRON)
            for j in range(3 if k==0 else 2): t=s_*(a0+(a1-a0)*(j+.5)/(3 if k==0 else 2)); bulb(o,pol(t,r+(.18 if k==0 else 0),HB-.90-(.2*k)),n); n+=1
    B=basis(HALF); c=pol(HALF,(6.5+RB)/2,HR+.55); box(o,'paint',c,(.34,(RB-6.5)/2,.55),B,SAGE,.08)
    for j in range(11): bulb(o,pol(HALF,RB-1.3-j*2.6,HR-.18),j,1.1)
    lathe(o,'iron',[(.16,0),(.16,RB-7.)],pol(0,7.,HR-1.35),9,IRON,axis=np.array([basis(0)[0],basis(0)[2],basis(0)[1]]))      # the shaft the cranks sit on
    for r in RI+(RL,): box(o,'iron',pol(0,r+.9,HR-.75),(.22,.16,.75),basis(0),IRON,.05)
    for s_ in(-1,1): box(o,'paint',pol(s_*HALF*.5,RL+.2,HR+.25)+0,(2*HALF*RL/4+.05,.22,.25),basis(s_*HALF*.5),SAGE,.06)
    # rounding board, shield, and the plain back of it that shows across the machine
    w=2*RB*math.sin(HALF); rb=RB*math.cos(HALF); h=w*800/1440; H0=HR+.35; face(o,'board',0,rb,-w/2,w/2,H0,H0+h); face(o,'paint',0,rb-.14,-w/2,w/2,H0+.9,H0+h*.80,col=(.50,.36,.24),out=-1); sh=4.3; face(o,'shield',HALF,RB+.10,-sh/2,sh/2,H0+.55,H0+.55+sh*670/500*1.02)
    for j in range(7): bulb(o,pol(-HALF+2*HALF*(j+.5)/7,rb-.35,H0+.50),j,1.15)
    for r in RI: lathe(o,'iron',[(.5,0),(.3,.4),(.2,.8)],pol(0,r,0.),14,IRON)
    c=pol(HALF,EDGE+.02,-.30); ax=np.array([basis(HALF)[0],basis(HALF)[2],basis(HALF)[1]]); lathe(o,'gold',[(.52,.0),(.50,.10),(.30,.18),(.22,.16)],pol(HALF,EDGE+.04,-.95),16,GOLD,axis=ax); lathe(o,'jewel',[(.24,.13),(.18,.24),(.0,.29)],pol(HALF,EDGE+.04,-.95),12,(.65,.05,.06),axis=ax); lathe(o,'gold',[(.0,-.42),(.16,-.28),(.24,-.05),(.14,.12)],pol(HALF,EDGE+.02,-1.72),12,GOLD)
    return o.done()
def props():
    D={}
    o=K(); lathe(o,'brass',[(.155,-4),(.155,HR-1.)],(0,0,0),14,BRASS); lathe(o,'iron',[(.20,HR-1.2),(.30,HR-1.05),(.30,HR-.75),(.18,HR-.6)],(0,0,0),12,IRON); D['pole']=o.done()
    o=K(); lathe(o,'iron',[(.62,0),(.58,.12),(.36,.5),(.25,.95),(.22,1.0)],(0,.35,0),14,IRON); D['sock']=o.done()
    o=K(); lathe(o,'brass',[(.13,-4),(.13,HR-1.)],(0,0,0),10,BRASS); D['rope']=o.done()
    o=K(); ax=np.array([[1,0,0],[0,0,1],[0,-1,0.]]); lathe(o,'iron',[(.42,-.16),(.46,-.1),(.46,.1),(.42,.16)],(0,0,0),16,IRON,axis=ax); box(o,'iron',(0,0,.68),(.20,.15,.72),None,IRON,.06); lathe(o,'brass',[(.2,-.22),(.2,.22)],(0,0,1.35),12,BRASS,axis=ax); lathe(o,'iron',[(.30,-.20),(.30,.20),(0,.2)],(0,0,1.35),12,IRON,axis=ax); D['crank']=o.done()
    # the daisy tub: real paint, round
    o=K(); ru=2.75; uv=lambda a,b:(lambda u,v:((u*1.5)%1.0001 if False else u*2,a+(b-a)*(1-v)))
    lathe(o,'tub',[(ru*.88,.25),(ru*.88,1.55)],(0,0,0),40,(1,1,1),uv(.55,1.)); lathe(o,'tub',[(ru,1.5),(ru*1.02,2.2),(ru*1.03,3.1)],(0,0,0),40,(1,1,1),uv(0,.53)); lathe(o,'paint',[(ru*.80,0),(ru*.92,.02),(ru*.92,.27),(ru*.88,.30)],(0,0,0),36,(.07,.06,.07)); lathe(o,'paint',[(ru*.88,1.5),(ru,1.5)],(0,0,0),36,(.45,.30,.10))
    lathe(o,'paint',[(ru*1.02,3.05),(ru*1.08,3.1),(ru*1.09,3.28),(ru*1.02,3.38),(ru*.93,3.34),(ru*.91,3.1)],(0,0,0),40,(.30,.40,.24)); D['tub']=o.done()
    o=K(); q=np.linspace(0,1,9); lathe(o,'leather',[(ru*.93*math.sqrt(max(0,1-(t)**3.2)),.0+.42*t) for t in q][:-1]+[(.30,.40),(.0,.34)],(0,0,0),36,(.50,.10,.08),uv=lambda u,v:(u,v)); lathe(o,'gold',[(.26,.36),(.24,.44),(.0,.48)],(0,0,0),12,GOLD); D['cushion']=o.done()
    # mounting steps: oak, three of them, with turned newel posts behind
    o=K()
    for i in range(3):
        x0=i*2.; x1=7.; h=i+1.; box(o,'oak',((x0+x1)/2,0,h-.11),((x1-x0)/2+.06,1.0,.11),None,(1.0,.92,.80),.05); box(o,'paint',((x0+x1)/2+.03,0,h-.61),((x1-x0)/2-.06,.88,.40),None,(.17,.29,.27),.04)
        for j in range(int((x1-x0)/1.0)) if i==2 else range(2): lathe(o,'gold',[(.20,0),(.17,.06),(.07,.07),(.0,.10)],(x0+.55+j*.95,-.88,h-.62),10,GOLD,axis=np.array([[1,0,0],[0,0,1],[0,-1,0.]]))
    for x,h in((.25,1.),(6.75,3.)): lathe(o,'oak',[(.14,0),(.14,.3),(.20,.38),(.11,.55),(.17,1.0),(.10,1.5),(.15,1.75),(.22,1.85),(.22,1.97),(.10,2.03),(.20,2.2),(.16,2.38),(.0,2.44)],(x,.80,h-.02),12,(.95,.75,.55))
    D['steps']=o.done()
    # the brass ring on its arm
    o=K(); rr=R+1.9-3.3; z0=13.45; lathe(o,'iron',[(.10,0),(.10,26.)],(0,-4.4,z0+.9),8,IRON); box(o,'paint',(0,-1.5,z0+1.05),(.16,3.0,.13),None,RED,.05); box(o,'gold',(0,1.15,z0+1.02),(.24,.16,.30),None,GOLD,.06); lathe(o,'gold',[(.0,.4),(.16,.34),(.22,.1),(.36,-.05),(.34,-.1)],(0,-4.4,z0+2.1),14,GOLD); D['arm']=o.done()
    o=K(); t=np.linspace(0,TAU,37); u=np.linspace(0,TAU,13); T,Uu=np.meshgrid(t,u); P=np.stack([np.cos(T)*(.62+.11*np.cos(Uu)),.11*np.sin(Uu),np.sin(T)*(.62+.11*np.cos(Uu))],-1); nn=np.stack([np.cos(T)*np.cos(Uu),np.sin(Uu),np.sin(T)*np.cos(Uu)],-1); F=[[i*37+j,i*37+j+1,(i+1)*37+j+1] for i in range(12) for j in range(36)]+[[i*37+j,(i+1)*37+j+1,(i+1)*37+j] for i in range(12) for j in range(36)]; F=np.array(F); P=P.reshape(-1,3); nn=nn.reshape(-1,3); g=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=F if (g*nn[F[:,0]]).sum()>0 else F[:,::-1]; o.put('ring',P,nn,F,(1.,.74,.26)); D['ring']=o.done()
    return D
def drum():
    """the painted middle: eight sides, two rows of pictures, looking-glasses between; it stands still with the hall"""
    o=K(); rd=6.6; h8=math.pi/8; w=2*rd*math.tan(h8); ph=w*680/480
    for k in range(8):
        a=k*TAU/8; u=(.002,0,.498,1) if k%2 else (.502,0,.998,1); u2=(.502,0,.998,1) if k%2 else (.002,0,.498,1); face(o,'drumA',a,rd,-w/2,w/2,3.9,3.9+ph,u); face(o,'drumA',a,rd,-w/2,w/2,3.9+ph,3.9+2*ph,u2,(.86,.82,.76),lean=1.6); face(o,'drumlow',a,rd+.02,-w/2,w/2,3.9-w/3+.06,3.94); face(o,'paint',a,rd-1.7,-w*.38,w*.38,0,3.9,col=(.30,.04,.03)); B=basis(a+h8)
        r8=rd/math.cos(h8); lathe(o,'gold',[(.10,0),(.16,.2),(.10,.5),(.13,ph-.4),(.20,ph-.1),(.10,ph)],pol(a+h8,r8,3.9),8,GOLD)
        for j in range(4): bulb(o,pol(a+h8,r8+.22,3.9+ph*(j+.9)/4),j+k*4,.9)
    lathe(o,'gold',[(6.9,3.9+ph-.16),(7.15,3.9+ph),(6.9,3.9+ph+.16)],(0,0,0),8,GOLD,a0=math.pi/2+h8,a1=math.pi/2+h8+TAU); lathe(o,'paint',[(6.4,19.1),(6.6,19.5),(5.,22.),(1.2,31.),(1.,46)],(0,0,0),16,(.42,.52,.50)); return o.done()
def pavilion():
    """what turns past: the old wooden hall, its big windows, the blue board roof and its trusses"""
    o=K(); RW=60.; n=24; h0=-4.6; h1=23.; top=46.
    t=np.linspace(0,TAU,97); P=np.concatenate([pol(t,RW,h0),pol(t,RW,h1)]); nn=-pol(t,1.,0.); F=[[i,97+i+1,i+1] for i in range(96)]+[[i,97+i,97+i+1] for i in range(96)]; u=t/TAU*12; o.put('wall',P,np.r_[nn,nn],F,(1,1,1),np.r_[np.c_[u,0*u+1],np.c_[u,0*u]])
    rs=np.linspace(0,1,7); A,S=np.meshgrid(t,rs); r=RW*(1-S)+2*S; h=h1+(top-h1)*(S**.8); P=pol(A,r,h).reshape(-1,3); F=[[i*97+j,(i+1)*97+j+1,i*97+j+1] for i in range(6) for j in range(96)]+[[i*97+j,(i+1)*97+j,(i+1)*97+j+1] for i in range(6) for j in range(96)]; nn=nr(np.c_[-P[:,:2]/RW,0*P[:,:1]-1.]); o.put('roof',P,nn,F,(1,1,1),np.c_[(A/TAU*24).ravel(),(S*5).ravel()])
    for i in range(n):
        a=(i+.5)/n*TAU; B=basis(a)
        for s0,s1 in((0,.5),(.5,.97)):
            p0=pol(a,RW*(1-s0)+2*s0,h1+(top-h1)*s0**.8-.5); p1=pol(a,RW*(1-s1)+2*s1,h1+(top-h1)*s1**.8-.5); d=nr(p1-p0); ax=np.array([B[0],d,np.cross(B[0],d)]); box(o,'paint',(p0+p1)/2,(.35,np.linalg.norm(p1-p0)/2,.6),ax,(.35,.50,.52),.1)
        box(o,'paint',pol(a,RW-.5,(h0+h1)/2),(.55,.5,(h1-h0)/2),B,(.10,.20,.17),.1)
    for s in(.18,.36,.54,.72):
        r=RW*(1-s)+2*s; h=h1+(top-h1)*s**.8-.8
        for i in range(n): a=i/n*TAU; box(o,'paint',pol(a,r*math.cos(math.pi/n),h),(r*math.sin(math.pi/n),.25,.35),basis(a),(.35,.50,.52),.08)
    A,Q=np.meshgrid(t,np.array([20.,45,RW])); P=pol(A,Q,h0).reshape(-1,3); F=[[i*97+j,(i+1)*97+j,(i+1)*97+j+1] for i in range(2) for j in range(96)]+[[i*97+j,(i+1)*97+j+1,i*97+j+1] for i in range(2) for j in range(96)]; F=np.array(F); F=F if np.cross(P[F[0,1]]-P[F[0,0]],P[F[0,2]]-P[F[0,0]])[2]>0 else F[:,::-1]; o.put('floor',P,np.tile([0,0,1.],(len(P),1)),F,(1,1,1),P[:,:2]/10.)
    return o.done()
