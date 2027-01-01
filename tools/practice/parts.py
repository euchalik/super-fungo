"""The gate stones, the vine, grass and flowers, boulders, the raft's lashings, the toy boat and the butterfly. -> work/pr/parts.pkl (name -> P N F, sky/sun or C, uv). Tiles x,d,u"""
import math,pickle,numpy as np,trimesh; import rocks as RK, wood as WD
from wood import sn,nr,ss,marching_cubes,mesh,put,solid,sweep; import cv2
A={}; r=np.random.default_rng(8); W_='/home/claude/work/pr/'
def grid(f,a,b,m,n,cu=False,cv=False):
    U,V=np.meshgrid(np.linspace(*a,m),np.linspace(*b,n),indexing='ij'); P=f(U,V); i=np.arange(m-1)[:,None]*n+np.arange(n-1)[None]; i=i.ravel(); F=np.r_[np.c_[i,i+n,i+n+1],np.c_[i,i+n+1,i+1]]; return P.reshape(-1,3),F,np.stack([(U-a[0])/(a[1]-a[0]),(V-b[0])/(b[1]-b[0])],-1).reshape(-1,2)
def vn(P,F): fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,k],fn) for k in range(3)]; return nr(N)
def tube(Q,R,m=7,n=14):
    q,rr,s,T,a,b=sweep(Q,R,n); th=np.linspace(0,2*np.pi,m+1); P=q[:,None]+rr[:,None,None]*(a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]); k=len(q); i=(np.arange(k-1)[:,None]*(m+1)+np.arange(m)[None]).ravel(); F=np.r_[np.c_[i,i+1,i+m+2],np.c_[i,i+m+2,i+m+1]]; P=P.reshape(-1,3); N=nr(P-np.repeat(q,m+1,0)); uv=np.c_[np.tile(th/2/np.pi,k),np.repeat(s/s[-1],m+1)]
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=F if (fn*N[F[:,0]]).sum()>0 else F[:,::-1]
    for e,(c,t) in enumerate([(q[0],-T[0]),(q[-1],T[-1])]): z=len(P); ring=np.arange(m)+(0 if e==0 else (k-1)*(m+1)); P=np.vstack([P,P[ring],c]); N=np.vstack([N,np.tile(t,(m+1,1))]); uv=np.vstack([uv,uv[ring],uv[ring[0]]]); f=np.c_[z+np.arange(m),z+(np.arange(m)+1)%m,np.full(m,z+m)]; f=f if e else f[:,::-1]; fn=np.cross(P[f[0,1]]-P[f[0,0]],P[f[0,2]]-P[f[0,0]]); F=np.vstack([F,f if fn@t>0 else f[:,::-1]])
    return P,N,F,uv
def join(L): P=[];N=[];F=[];U=[];n=0; [ (P.append(a),N.append(b),F.append(c+n),U.append(d),(n:=n+len(a))) for a,b,c,d in L]; return np.vstack(P),np.vstack(N),np.vstack(F),np.vstack(U)
def sdf(f,lo,hi,st,tris):
    lo=np.array(lo,float); n=np.ceil((np.array(hi)-lo)/st).astype(int)+1; G=np.indices(n).reshape(3,-1).T*st+lo; D=f(G).reshape(n).astype(np.float32); D[0]=D[-1]=1; D[:,0]=D[:,-1]=1; D[:,:,0]=D[:,:,-1]=1; V,F,_,_=marching_cubes(D,0,spacing=(st,)*3); V+=lo; T=max(trimesh.Trimesh(V,F[:,::-1],process=False).split(only_watertight=False),key=lambda q:len(q.faces)); return mesh(D,lo,st,np.asarray(T.vertices),np.asarray(T.faces),tris)
# ---- gate: a slab stood on end, 1 wide, 3 tall, flaked edges, a worn face
def gate(sd):
    def f(G):
        x,d,u=G.T; n1=sn(G*[1.3,1.3,.8],sd); n2=sn(G*[3.5,3.5,2.2],sd+1); n3=sn(G*[9,9,6],sd+2); hx=.47-.05*np.maximum(0,u-1.2)+.05*n1; hd=.95-.10*np.maximum(0,u-.5)*.6+.10*n1; top=2.94-.20*np.abs(x+.1*n1)**1.5-.10*np.abs(d)**2+.05*n2
        q=np.hypot(np.maximum(np.abs(x)-hx+.13,0),np.maximum(np.abs(d)-hd+.13,0))-.13+np.minimum(np.maximum(np.abs(x)-hx,np.abs(d)-hd)+.13,0); ch=np.maximum(0,n2-.55)*.16*ss(.25,.42,np.abs(x)); face=ss(-.6,-.9,d)*ss(.36,.2,np.abs(x)); return (np.maximum(q,u-top)+ch+(.030*n2+.016*n3)*(1-.75*face))*.8
    return sdf(f,[-.62,-1.2,-.5],[.62,1.2,3.1],.034,5200)
for k in range(3): put(A,f'gate{k}',gate(50+7*k),ground=0.)
# ---- boulders
def boulder(sd,a,b,c):
    q=np.random.default_rng(sd); n=nr(q.normal(0,1,(22,3))*[1,1,.8]); h=q.uniform(.72,1.,22)
    def f(G): g=G/[a,b,c]; w=.05*sn(G*1.4,sd)+.022*sn(G*5,sd+1); d=(g@n.T-h); m=np.log(np.exp(d*14).sum(1))/14; bed=.05*np.sin((g[:,2]+.15*g[:,0])*9+sn(G*.8,sd+3)); return (m+w+bed*.6)*min(a,b,c)*.8
    return sdf(f,[-1.25*a,-1.25*b,-1.25*c],[1.25*a,1.25*b,1.25*c],max(a,b,c)/26,1300)
BO=[boulder(3,1.,.9,.72),boulder(4,.7,.8,.55),boulder(5,1.3,1.,.85)]
SD=-39.4; spots=[(-1.2,-3.6,.7,0),(3.2,-3.2,.42,1),(9.8,-3.9,.9,2),(13.6,-2.4,.55,1),(14.9,3.4,1.2,0),(19.,-3.6,.6,0),(24.5,-3.5,1.,2),(26.2,-4.3,.42,1),(34.,-3.7,.55,1),(41.2,-4.1,.85,0),(46.4,-2.,.8,2),(47.4,2.8,1.3,0),(45.9,3.9,.6,1),(51.5,-3.9,.8,2),(57.,-4.6,1.1,0),(60.,-4.4,.5,1),(12.,8.,1.6,2),(40.,9.5,1.5,0),(-8.,-2.,1.1,2),(63.9,-3.6,.9,0)]
L=[]
for j,(x,d,s,k) in enumerate(spots): P,N,F=BO[k]; a=j*2.4; M=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); L.append((P@M.T*s+[x,d,SD+s*.28],N@M.T,F,P[:,:2]*0))
P,N,F,_=join(L); put(A,'boulders',(P,N,F),ground=SD)
# ---- the vine on the cairn: two stems wound together, leaves on stalks, morning glories (x 54.5, u -34..-22.6)
t=np.linspace(0,1,40); u=-34.2+11.9*t; wob=lambda p:np.c_[54.5+.16*np.sin(t*23+p)+.10*np.sin(t*7),-.05+.16*np.cos(t*23+p)+.06*np.sin(t*9+p),u]
put(A,'vine',solid([(wob(0),.135-.03*t),(wob(np.pi),.115-.03*t),(wob(1.6)+np.c_[.05*np.sin(t*40),0*t,0*t],.055+0*t)],.032,26000,sd=61,strands=3,twist=.25,rough=.7),ground=-34.)
def leaf(s=.5,m=8,n=9,cup=.25,fold=.35,droop=.5,heart=True):
    def f(U,V):
        w=(np.sin(np.pi*np.clip(U,0,1)**.62)**.85)*(.62 if heart else .24)*(1-.25*U); y=V*w; back=-.16*np.abs(V)**1.4*(1-U)**3*(1. if heart else 0); x=U+back; z=fold*np.abs(y)*.55-droop*U**2*.5+cup*y*y+.03*np.sin(V*5+U*7); return np.stack([x,y,z],-1)*s
    return grid(f,(0,1),(-1,1),m,n)
def place(P,o,fw,up): fw=nr(np.array(fw,float)); sd=nr(np.cross(np.array(up,float),fw)); w=np.cross(fw,sd); M=np.stack([fw,sd,w],1); return P@M.T+np.array(o)
LF=[];FL=[];ST=[]
for j in range(46):
    k=(j+.5)/46; c=np.array([54.5+.10*math.sin(k*7),-.05,-33.9+11.2*k]); a=j*2.399+r.uniform(-.4,.4); o=np.array([math.cos(a),math.sin(a)*.8-.25,r.uniform(.05,.45)]); o=nr(o); q=c+o*r.uniform(.30,.52); s=r.uniform(.42,.68)*(1-.25*k); ST.append(tube([c+o*.08,c+o*.25+[0,0,.06],q],[.022,.018,.012],5,10)); P,F,uv=leaf(s,cup=r.uniform(.1,.5),fold=r.uniform(.2,.6),droop=r.uniform(.3,1.)); fw=[o[0],o[1]*.7-.2,-.55+r.uniform(-.3,.3)]; P=place(P,q,fw,[o[0]*.3,-.9,.8]); LF.append((P,vn(P,F),F,uv))
def trumpet(s): return grid(lambda U,V:np.stack([(.05+.06*U+.42*np.clip((U-.45)/.55,0,1)**2.4)*(1+.05*np.cos(5*V)*U)*np.cos(V),(.05+.06*U+.42*np.clip((U-.45)/.55,0,1)**2.4)*(1+.05*np.cos(5*V)*U)*np.sin(V),.62*U-.10*np.clip((U-.8)/.2,0,1)**2],-1)*s,(0,1),(0,2*np.pi),14,31)
for (x,u_,s,a) in [(54.05,-32.2,.55,-2.4),(54.95,-30.4,.6,-.6),(54.0,-28.3,.62,-2.7),(55.0,-26.4,.52,-.5),(54.1,-24.6,.56,-2.3),(54.8,-23.3,.5,-.9)]:
    P,F,uv=trumpet(s); P=P[:,[2,0,1]]; P=place(P,[x,-.35,u_],[math.cos(a)*.55,-.9,.25],[0,0,1]); N=vn(P,F); FL.append((P,N,F,uv)); ST.append(tube([[54.5,-.1,u_-.25],[(x+54.5)/2,-.25,u_-.15],[x,-.35,u_]],[.02,.018,.03],5,12))
# ---- bunch grass, globemallow and evening primrose: in the joints of the stone and on the sand
GR=[];PT=[];STM=[];LV=[]; PERCH=[]
def blade(o,a,L_,w,lean,n=6): s=np.linspace(0,1,n); dr=np.array([math.cos(a),math.sin(a),0]); c=np.array(o)+np.outer(s**1.7*lean*L_,dr)+np.outer(s*L_*(1-.28*lean*s),[0,0,1]); sd=np.array([-math.sin(a+.5),math.cos(a+.5),0])*w; ww=(1-s**2.2)[:,None]+.06; P=np.stack([c-sd*ww,c+sd*ww],1).reshape(-1,3); i=np.arange(n-1)*2; F=np.r_[np.c_[i,i+1,i+3],np.c_[i,i+3,i+2]]; N=np.tile(nr(np.array([0,-.5,.8])+dr*.3),(len(P),1)); return P,N,F,np.stack([np.tile([0.,1.],n),np.repeat(s,2)],1)
def tuft(o,s,n): [GR.append(blade(np.array(o)+[r.normal(0,.09*s),r.normal(0,.09*s),-.04],r.uniform(0,6.28),s*r.uniform(.5,1.1),.018*s**.3,r.uniform(.15,.85))) for _ in range(n)]
def bloom(o,fw,s,kind):
    for k in range(5 if kind else 4):
        a=2*np.pi*k/(5 if kind else 4); P,F,uv=grid(lambda U,V:np.stack([U*(1-.12*V*V*U)+.04,V*(.16+.60*U-.22*U**3)*(1. if kind else 1.22),.55*U**1.6*(1 if kind else .7)-.25*U**4+.05*np.sin(V*4)*U],-1)*s,(0,1),(-1,1),5,4); c,q=math.cos(a),math.sin(a); P=P@np.array([[c,q,0],[-q,c,0],[0,0,1]]); P=P[:,[2,0,1]]; P=place(P,o,fw,[.1,-.4,1]); uv=np.c_[uv[:,0]*.5+(0 if kind else .5),uv[:,1]]; PT.append((P,vn(P,F),F,uv))
def herb(o,s,kind):
    for k in range(r.integers(3,6)):
        a=r.uniform(0,6.28); h=s*r.uniform(.6,1.15)*(1 if kind else .55); e=np.array(o)+[math.cos(a)*.35*h,math.sin(a)*.3*h-.05,h]; m=np.array(o)+[math.cos(a)*.1*h,math.sin(a)*.1*h,h*.55]; STM.append(tube([np.array(o)-[0,0,.05],m,e],[.020,.016,.011],5,9))
        for j in range(5 if kind else 7): t_=r.uniform(.1,.8); q=np.array(o)*(1-t_)**2+2*m*t_*(1-t_)+e*t_*t_; b=r.uniform(0,6.28); P,F,uv=leaf(s*r.uniform(.16,.27)*(1 if kind else 1.35),6,5,heart=bool(kind),droop=.6); P=place(P,q,[math.cos(b),math.sin(b),.35],[0,0,1]); LV.append((P,vn(P,F),F,uv))
        fw=nr(np.array([math.cos(a)*.5,-.75,.55])); bloom(e,fw,s*(.13 if kind else .24)*r.uniform(.85,1.15),kind); PERCH.append([*(e+fw*.05),*fw])
        if kind: [bloom(e-np.array([0,0,1])*h*q+[r.normal(0,.05),-.05,0],nr(np.array([r.normal(0,.7),-.8,.2])),s*.105,1) for q in(.14,.27)]
T1,T2,T3_=-36.,-34.,-22.
TF=[(1.6,2.2,T1,.7,26),(5.2,2.8,T1,.9,30),(10.6,2.6,T1,.8,26),(12.3,-1.2,T1,.35,14),(17.5,2.6,T1,.8,24),(20.3,1.9,T1,.55,20),(23.4,2.7,T2,.9,30),(28.1,3.1,T2,.8,26),(31.,-1.45,T2,.3,12),(36.5,2.9,T2,.95,30),(42.3,2.6,T2,.8,26),(50.2,2.8,T2,.9,28),(52.6,2.3,T2,.6,18),(63.8,2.6,T3_,.6,20),(67.2,2.1,T3_,.45,16),(81.2,4.2,T3_,.8,24),(86.,3.5,T3_,.6,20),(103.2,3.9,T3_,.8,24),(107.6,4.3,T3_,.9,26),(111.3,3.,T3_,.55,18),(122.,2.3,T3_,.6,20),(133.2,2.,T3_,.5,16),(153.,3.,T3_,.7,22),(158.,3.6,T3_,.8,24),(169.,3.4,T3_,.8,24),(177.,2.8,T3_,.7,20)]
SG=[(-3.,-3.2,1.1),(1.2,-4.2,.8),(6.2,-4.9,1.2),(11.8,-3.3,.9),(14.2,-4.5,1.),(21.2,-4.6,1.2),(29.,-4.4,.9),(31.8,-5.2,1.2),(37.,-4.3,1.),(44.,-3.4,1.1),(47.,-4.6,1.2),(54.3,-4.8,1.),(14.4,5.5,1.2),(47.2,5.8,1.2)]
[tuft((x,d,u),s,n) for x,d,u,s,n in TF]; [tuft((x,d,SD),s,30) for x,d,s in SG]
HB=[(2.4,2.5,T1,.75,1),(11.5,2.9,T1,.9,1),(16.9,3.,T1,.7,0),(24.8,3.,T2,.9,1),(27.4,3.3,T2,.8,0),(35.3,3.,T2,1.,1),(39.2,3.2,T2,.85,0),(43.6,2.9,T2,.8,1),(49.8,3.,T2,.9,1),(65.5,2.7,T3_,.8,0),(80.2,4.4,T3_,.9,1),(85.1,4.,T3_,.9,0),(104.6,4.3,T3_,.9,1),(110.2,3.8,T3_,.85,0),(123.,2.5,T3_,.75,0),(132.1,2.4,T3_,.75,1),(154.5,3.5,T3_,.9,0),(157.,3.7,T3_,.9,1),(167.6,3.8,T3_,.95,1),(170.4,3.7,T3_,.85,0),(176.,3.3,T3_,.8,1),(.2,-3.5,SD,.9,0),(7.4,-4.3,SD,.95,1),(22.6,-4.2,SD,.9,1),(33.,-4.5,SD,.95,0),(43.,-4.4,SD,.95,1),(53.,-4.2,SD,.9,0)]
[herb((x,d,u),s,k) for x,d,u,s,k in HB]
for n,L in dict(leaves=LF,glory=FL,stalk=ST+STM,grass=GR,petal=PT,herb=LV).items(): P,N,F,uv=join(L); A[n]=dict(P=P,N=N,F=F,uv=uv); print(n,len(F))
A['perch']=np.array(PERCH); print('perch',len(PERCH))
# ---- the raft's lashings
L=[]
for X in(-.92,.92):
    for w in range(4): th=np.linspace(0,1,60); yy=[-.78,-.26,.26,.78]; s=th*3.3-1.65; seq=(w%2)*2-1; z=seq*(.0+.315*np.cos((s/.52)*np.pi/1.)) ; 
    for w in range(3): y=np.linspace(-1.12,1.12,70); top=.30+.05*np.cos((y+.0)/.52*2*np.pi+np.pi); x=X+(w-1)*.062+.01*np.sin(y*9+w); up=np.c_[x,y,top]; dn=np.c_[x,y[::-1],-.27-0*y]; a=np.linspace(0,np.pi,9)[1:-1]; e1=np.c_[np.full(7,x[-1]),1.12+.03*np.sin(a),.24*np.cos(a)]; e0=np.c_[np.full(7,x[0]),-1.12-.03*np.sin(a),-.24*np.cos(a)]; Q=np.vstack([up[::3],e1[::2],dn[::4],e0[::2],up[:1]+[0,-.0,.0005]]); L.append(tube(Q,np.full(len(Q),.036),6,16))
P,N,F,uv=join(L); A['rope']=dict(P=P,N=N,F=F,uv=uv)
# ---- the toy boat: a carved hull with a deck let in, mast, boom, two cloth sails; water at u 0
S_=lambda x:np.clip(1-np.abs((x+.12)/1.42)**2.6,0,1)**.62
def hull(U,V):
    x=-1.24+2.56*U; b=.50*S_(x); k=-.34*np.clip(1-np.abs((x)/1.36)**3.,0,1)**.8; sh=.30+.10*((x)/1.3)**2+.03*x; a=V*np.pi/2; y=b*np.sin(np.abs(a))**.72*np.sign(a); z=sh-(sh-k)*np.abs(np.cos(a))**.8; return np.stack([x+.10*(z-.0)*ss(.7,1.3,x),y,z],-1)
P,F,uv=grid(hull,(0,1),(-1,1),48,33); N=vn(P,F); c=np.array([0,0,.3]); F=F if (np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])*(P[F].mean(1)-c)).sum()>0 else F[:,::-1]; A['hull']=dict(P=P,N=vn(P,F),F=F,uv=uv)
def deck(U,V): x=-1.20+2.46*U; b=.46*S_(x); return np.stack([x,V*b,.235+.10*(x/1.3)**2+.03*x+.02*(1-V*V)],-1)
P,F,uv=grid(deck,(0,1),(-1,1),40,9); N=vn(P,F); F=F if N[:,2].mean()>0 else F[:,::-1]; A['deck']=dict(P=P,N=vn(P,F),F=F,uv=np.c_[uv[:,0],uv[:,1]])
xs=np.linspace(-1.235,1.30,40); q=lambda sg:np.c_[xs+.03*ss(.7,1.3,xs),sg*(.49*S_(xs)+.004),.30+.10*(xs/1.3)**2+.03*xs+.012]; A['rail']=dict(zip('PNFuv',[0]*4)); P,N,F,uv=join([tube(q(1)[::2],np.full(20,.034),7,18),tube(q(-1)[::2],np.full(20,.034),7,18),tube([[.12,0,.2],[.12,0,1.2],[.10,0,2.36]],[.045,.038,.022],9,10),tube([[.12,0,.52],[-.5,0,.50],[-1.14,0,.53]],[.028,.030,.022],8,10),tube([[1.0,0,.42],[1.3,0,.47],[1.56,0,.53]],[.04,.032,.022],8,12),tube([[-1.16,0,.1],[-1.25,0,.35],[-1.22,0,.58]],[.03,.03,.025],6,12)]); A['rail']=dict(P=P,N=N,F=F,uv=uv)
main=lambda U,V:np.stack([.07-(1.16*(1-V)**1.0+.02)*U-0*V,.16*np.sin(np.pi*U**.8)*(1-V)**.7,.56+1.72*V+.02*U*(1-V)],-1); jib=lambda U,V:np.stack([(1.50-1.34*V)*(1-U)+(.24-.10*V)*U,.13*np.sin(np.pi*U)*(1-V)**.7,(.55+1.45*V)*(1-U)+(.52+1.48*V)*U],-1)
a=grid(main,(0,1),(0,1),14,16); b=grid(jib,(0,1),(0,1),12,14); P,N,F,uv=join([(a[0],vn(a[0],a[1]),a[1],a[2]),(b[0],vn(b[0],b[1]),b[1],b[2])]); A['sail']=dict(P=P,N=N,F=F,uv=uv)
P,N,F,uv=join([tube([[.10,0,2.33],[.8,0,1.45],[1.54,0,.55]],[.008]*3,4,8),tube([[.10,0,2.33],[.0,.24,1.3],[-.1,.46,.33]],[.007]*3,4,8),tube([[.10,0,2.33],[.0,-.24,1.3],[-.1,-.46,.33]],[.007]*3,4,8)]); A['stay']=dict(P=P,N=N,F=F,uv=uv)
# light on the small things, in their places
import trimesh as T
R=pickle.load(open(W_+'rocks.pkl','rb')); 
for n in ('leaves','glory','stalk','grass','petal','herb','rope','hull','deck','rail','sail','stay'):
    a=A[n]; M=a['P']; grp=[n] if n in('glory','petal','stalk','herb') else ['hull','deck','rail','sail'] if n in('hull','deck','rail','sail','stay') else [n]; V=[];F=[];z=0
    for g in grp: V.append(A[g]['P']); F.append(A[g]['F']+z); z+=len(V[-1])
    if n in('leaves',): V.append(R['r3']['P']); F.append(R['r3']['F']+z)
    S=T.Trimesh(np.vstack(V)*10,np.vstack(F),process=False); a['sky'],a['sun']=RK.sky(M,a['N'],S,24)
pickle.dump(A,open(W_+'parts.pkl','wb'))
# ---- pictures: the butterfly's wing (one side: body along the left edge, ahead is up), the gate marks
S=4; n=256*S; im=np.zeros((n,n,4),np.float32)
def poly(pts): t=np.linspace(0,1,len(pts)+1); from scipy.interpolate import CubicSpline as CS; c=CS(t,np.array(pts+pts[:1]),bc_type='periodic'); return (c(np.linspace(0,1,300))*n).astype(np.int32)
fore=poly([(.01,.44),(.10,.28),(.38,.10),(.74,.035),(.93,.075),(.91,.20),(.80,.36),(.66,.49),(.40,.52),(.12,.50)]); hind=poly([(.01,.47),(.20,.46),(.50,.49),(.72,.56),(.79,.70),(.70,.86),(.50,.955),(.30,.90),(.12,.70)])
for p,base in((hind,(.93,.95,.90)),(fore,(.97,.97,.95))):
    m=np.zeros((n,n),np.uint8); cv2.fillPoly(m,[p],255); D=cv2.distanceTransform(m,cv2.DIST_L2,5)/n; k=m>0; c=np.zeros((n,n,3),np.float32); c[:]=base; yy,xx=np.mgrid[0:n,0:n]/n; c*=(1-.16*np.exp(-(xx)/.10))[...,None]; v=np.zeros((n,n),np.uint8); o=(.03,.46) if base[0]>.95 else (.05,.50); E=p[np.linspace(20,280,11).astype(int)]/n
    for e in E: cc=(o[0]*.45+e[0]*.55,o[1]*.6+e[1]*.4); q=np.array([[(1-t)**2*o[0]+2*t*(1-t)*cc[0]+t*t*e[0],(1-t)**2*o[1]+2*t*(1-t)*cc[1]+t*t*e[1]] for t in np.linspace(0,1,30)]); cv2.polylines(v,[(q*n).astype(np.int32)],False,255,int(1.1*S),cv2.LINE_AA)
    vv=cv2.GaussianBlur(v.astype(np.float32)/255,(0,0),1.5*S)*.55+v/255.*.35; c*=(1-.55*vv)[...,None]; edge=np.exp(-D/.012); c*=(1-.42*edge)[...,None]
    if base[0]>.95: tip=ss(.62,.95,xx)*ss(.26,.05,yy); c*=(1-.62*tip)[...,None]; s=np.exp(-((xx-.60)**2+(yy-.30)**2)/.0011); c*=(1-.6*s)[...,None]
    im[k,:3]=c[k]; im[k,3]=1
a=cv2.resize(im[...,3],(256,256),interpolation=cv2.INTER_AREA); c=cv2.resize(im[...,:3]*im[...,3:],(256,256),interpolation=cv2.INTER_AREA)/np.maximum(a,1e-3)[...,None]; c=np.where(a[...,None]<.02,np.array([.9,.9,.88]),c); cv2.imwrite(W_+'wing.png',np.clip(np.dstack([c[...,::-1],a])*255,0,255).astype(np.uint8))
g=np.zeros((768,3*256),np.uint8); n=768; cir=lambda k,x,y,r_,t=-1:cv2.circle(g,(int(k*256+x*256),int(y*768)),int(r_*256),255,t,cv2.LINE_AA)
def line(k,P,w=15): cv2.polylines(g,[np.array([[k*256+x*256,y*768] for x,y in P],np.int32)],False,255,w,cv2.LINE_AA)
sp=lambda cx,cy,R,t,a0=0:[(cx+R*s*math.cos(a0+t*2*np.pi*s),cy+R*s*math.sin(a0+t*2*np.pi*s)/3) for s in np.linspace(.05,1,120)]
line(0,sp(.5,.36,.33,3.1)); line(0,[(.14,.58),(.86,.58)]); [line(0,[(.18+.2*k,.64),(.28+.2*k,.66)],12) for k in range(4)]; line(0,sp(.5,.80,.2,2.))
line(1,sp(.30,.60,.20,2.3)); line(1,[(.10,.70),(.55,.70),(.55,.86)]); cir(1,.66,.17,.10); line(1,[(.63,.20),(.50,.33)],19); line(1,[(.60,.235),(.86,.20)],12); line(1,[(.60,.235),(.36,.20)],12); line(1,[(.50,.33),(.72,.36),(.66,.42)],14); line(1,[(.50,.33),(.28,.37),(.20,.44)],14); [cir(1,.18+.16*k,.08+.02*(k%2),.03) for k in range(4)]
line(2,sp(.56,.20,.27,1.5,1.)); line(2,[(.50,.27),(.42,.38),(.46,.48),(.42,.56)],12); cir(2,.42,.60,.11); line(2,[(.42,.63),(.42,.76)],18); line(2,[(.42,.66),(.62,.60)],12); line(2,[(.42,.66),(.22,.71)],12); line(2,[(.22,.88),(.42,.76),(.62,.88)],14)
nz=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,g.shape).astype(np.float32),(0,0),2.2); nz/=nz.std(); q=g/255.*np.clip(.86+.30*nz,0,1); q=cv2.GaussianBlur(q.astype(np.float32),(0,0),1.6); cv2.imwrite(W_+'glyph.png',(np.clip(q,0,1)*255).astype(np.uint8))
