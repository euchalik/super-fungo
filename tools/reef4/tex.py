"""surface pictures (tileable relief) and the cut-out sheet of thin growth. python3 tex.py -> work/rf/*.png, data_rf.js"""
import cv2,numpy as np,base64,json,math; O='/home/claude/work/rf/'; X={}
from scipy.spatial import cKDTree
rg=np.random.default_rng(5); G=lambda q,s:cv2.GaussianBlur(np.pad(q,64,mode='wrap').astype(np.float32),(0,0),s)[64:-64,64:-64]
def b(q,ql,a=False): return 'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',np.clip(q,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,ql])[1].tobytes()).decode()
def turing(n,s,it=60,k=1.7):      # the brain coral's maze grows by itself: ridges feed near, starve far
    q=rg.normal(0,1,(n,n))
    for i in range(it): q=np.tanh((G(q,s)-G(q,s*1.6))*14/k)
    return q
m=turing(512,4.2); r=.5+.5*G(m,1.6); mid=np.exp(-(G(m,1.4)/.28)**2); X['brain']=np.stack([np.clip(r+.0*mid,0,1)]*3,-1); X['brain'][...,1]=mid      # r: height, g: the edge between ridge and valley
def cells(n,N,rim,cup,sd):
    r=np.random.default_rng(sd); p=r.uniform(0,n,(N,2)); y,x=np.mgrid[0:n,0:n]; off=np.array([(i*n,j*n) for i in(-1,0,1) for j in(-1,0,1)]); 
    for _ in range(12): t=cKDTree(np.concatenate([p+o for o in off])); i=t.query(np.c_[x.ravel(),y.ravel()])[1]; id_=i%N; P=np.c_[x.ravel(),y.ravel()]-off[i//N]; c=np.maximum(np.bincount(id_,minlength=N),1); p=np.c_[np.bincount(id_,P[:,0],N)/c,np.bincount(id_,P[:,1],N)/c]%n
    d=cKDTree(np.concatenate([p+o for o in off])).query(np.c_[x.ravel(),y.ravel()],k=2)[0]; a=d[:,0].reshape(n,n)/math.sqrt(n*n/N/math.pi); e=(d[:,1]-d[:,0]).reshape(n,n)/math.sqrt(n*n/N/math.pi); h=np.exp(-((a-rim)/.20)**2)*np.clip(e*3,0,1); return np.clip(.35+.65*h-.35*np.exp(-(a/cup)**2),0,1),np.exp(-(a/cup)**2)
h,c=cells(512,420,.55,.30,2); X['star']=np.stack([h,c,h],-1)      # star coral: round cups with raised rims
h1,c1=cells(512,2600,.5,.3,3); nz=sum(G(rg.normal(0,1,(512,512)),s)*s*w for s,w in((1.2,1.),(3,1.2),(9,1.5),(24,1.8))); nz=(nz-nz.mean())/nz.std(); pit=np.clip((-nz-1.0)*1.4,0,1); X['rock']=np.stack([np.clip(.55+.17*nz-.25*pit+.10*(h1-.5),0,1),pit,np.clip(.5+.25*G(rg.normal(0,1,(512,512)),14)*40,0,1)],-1); X['skin']=np.stack([np.clip(.5*h1+.5*(.5+.16*nz),0,1),c1,h1],-1)
JS={n:b(q[...,::-1]*255,72) for n,q in X.items()}
# ---- the cut-out sheet, white (colored in the game): r light, g tip, a shape
S=1024; A=np.zeros((S,S,4),np.float32)
def line(im,a,c,w,l=1.): cv2.line(im,tuple(int(round(v*16)) for v in a),tuple(int(round(v*16)) for v in c),l,max(1,int(round(w))),cv2.LINE_AA,4)
def fan(n,sd,spread=1.25,N=5200):      # a sea fan grows toward open water until it has filled its half circle, then its twigs fuse to a net
    r=np.random.default_rng(sd); K=3; n_=n*K; root=np.array([n_/2,n_*.985]); R=n_*.95; P=[]; 
    while len(P)<N: q=r.uniform(0,n_,2); v=q-root; d=np.hypot(*v); a=math.atan2(v[0],-v[1]); lim=R*(.80+.10*math.sin(a*3+sd)+.07*math.sin(a*7+sd*2)); P+= [q] if d<lim and abs(a)<spread and 4<q[0]<n_-4 and q[1]>4 else []
    P=np.array(P); nodes=[root.copy()]; par=[-1]; step=n_*.0085; alive=np.ones(len(P),bool); ND=np.zeros((60000,2)); ND[0]=root; cnt=1
    for it in range(260):
        t=cKDTree(ND[:cnt]); d,i=t.query(P[alive]); k=d<n_*.22 if cnt>20 else d<1e9; dirs=np.zeros((cnt,2)); v=(P[alive]-ND[i]); v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6); np.add.at(dirs,i[k],v[k]); g=np.flatnonzero(np.abs(dirs).sum(1)>1e-6)
        if not len(g) or cnt>55000: break
        u=dirs[g]/np.linalg.norm(dirs[g],axis=1,keepdims=True)+r.normal(0,.10,(len(g),2)); u/=np.linalg.norm(u,axis=1,keepdims=True); ND[cnt:cnt+len(g)]=ND[g]+u*step; par+=g.tolist(); cnt+=len(g); idx=np.flatnonzero(alive); d2=cKDTree(ND[:cnt]).query(P[idx])[0]; alive[idx[d2<step*1.15]]=False
        if not alive.any(): break
    w=np.zeros(cnt); ch=np.ones(cnt); 
    for j in range(1,cnt): ch[par[j]]=0
    w=ch.copy()
    for j in range(cnt-1,0,-1): w[par[j]]+=w[j]*.9
    im=np.zeros((n_,n_),np.float32); hh=np.zeros_like(im)
    for j in range(1,cnt): wd=3.0+1.15*(w[j]**.46); line(im,ND[j],ND[par[j]],wd)
    t=cKDTree(ND[:cnt]); q=t.query_pairs(step*2.6,output_type='ndarray')      # cross ties
    for a,c in q[r.permutation(len(q))[:cnt*2]]:
        if par[a]!=c and par[c]!=a: line(im,ND[a],ND[c],2.8)
    im=cv2.GaussianBlur(im,(0,0),1.1); core=cv2.GaussianBlur(im,(0,0),3.); a=cv2.resize(np.clip(im*1.35,0,1),(n,n),interpolation=cv2.INTER_AREA); l=cv2.resize(core,(n,n),interpolation=cv2.INTER_AREA); y,x=np.mgrid[0:n,0:n]; d=np.hypot(x-n/2,y-n*.985)/n; return np.dstack([.55+.5*l,np.clip(d*1.1-.2,0,1),0*l,a])
def put(x,y,q): h,w=q.shape[:2]; A[y:y+h,x:x+w]=q
put(0,0,fan(640,1)); put(0,640,fan(384,4,1.1,2600))
def feather(w,h):
    K=4; im=np.zeros((h*K,w*K),np.float32); line(im,(w*K/2,h*K*.99),(w*K/2,h*K*.03),9)
    for i in range(46): t=i/46; y=h*K*(.97-.93*t); L=w*K*.47*math.sin(math.pi*min(1,t*.90+.10))**.55
    for i in range(46):
        t=i/46; y=h*K*(.97-.93*t); L=w*K*.47*math.sin(math.pi*min(1,t*.88+.11))**.5
        for s in(-1,1): line(im,(w*K/2,y),(w*K/2+s*L*.6,y-L*.34),8); line(im,(w*K/2+s*L*.6,y-L*.34),(w*K/2+s*L,y-L*.74),6)
    a=cv2.resize(cv2.GaussianBlur(im,(0,0),1.5),(w,h),interpolation=cv2.INTER_AREA); y,x=np.mgrid[0:h,0:w]; u=np.abs(x/w-.5)*2; return np.dstack([.55+.45*u,u,0*a,np.clip(a*1.3,0,1)])
put(640,0,feather(128,640))
def tuft(n,sd,k=70):      # a puff of soft coral: eight-armed polyps crowded on fat little stalks
    r=np.random.default_rng(sd); K=3; m=n*K; col=np.zeros((m,m,3),np.float32); a=np.zeros((m,m),np.float32); c=np.array([m/2,m*.56]); L=[]
    for i in range(k): q=.31*math.sqrt(r.uniform()); th=r.uniform(0,6.283); p=c+np.array([math.cos(th)*q,math.sin(th)*q*.9])*m; L.append((q,p,r.uniform(.055,.085)*m))
    cv2.ellipse(a,(int(c[0]),int(c[1]+m*.05)),(int(m*.22),int(m*.24)),0,0,360,1.,-1,cv2.LINE_AA); col[a>0]=(.42,.1,0); cv2.line(a,(int(m/2),int(m*.98)),(int(m/2),int(m*.5)),1.,int(m*.07),cv2.LINE_AA); col[(a>0)&(col[...,0]==0)]=(.6,.0,0)
    for q,p,R in sorted(L,key=lambda e:-e[0]):
        g=.62+.38*r.uniform()+.15*(1-p[1]/m); r0=r.uniform(0,1)
        for j in range(8):
            th=r0+j*math.pi/4; e=p+np.array([math.cos(th),math.sin(th)])*R; cv2.line(a,tuple(map(int,p)),tuple(map(int,e)),1.,max(2,int(R*.26)),cv2.LINE_AA); cv2.line(col,tuple(map(int,p)),tuple(map(int,e)),(g,.9,0),max(2,int(R*.30)),cv2.LINE_AA); cv2.line(col,tuple(map(int,p)),tuple(map(int,(p+e)/2)),(g*.70,.35,0),max(2,int(R*.28)),cv2.LINE_AA)
        cv2.circle(col,tuple(map(int,p)),int(R*.28),(g*.45,.1,0),-1,cv2.LINE_AA)
    f=lambda q:cv2.resize(q,(n,n),interpolation=cv2.INTER_AREA); return np.dstack([f(col),f(a)])
put(768,0,tuft(256,1)); put(768,256,tuft(256,2)); put(384,640,tuft(256,3,54)); 
def sprig(n,sd):      # leafy seaweed
    r=np.random.default_rng(sd); K=3; m=n*K; col=np.zeros((m,m,3),np.float32); a=np.zeros((m,m),np.float32)
    for s in range(6):
        p=np.array([m/2+r.uniform(-.06,.06)*m,m*.98]); th=-math.pi/2+(s-2.5)*.15+r.uniform(-.06,.06); 
        for i in range(13):
            e=p+np.array([math.cos(th),math.sin(th)])*m*.066; cv2.line(a,tuple(map(int,p)),tuple(map(int,e)),1.,int(m*.012),cv2.LINE_AA); g=r.uniform(.6,1.); t2=th+(1 if i%2 else -1)*r.uniform(.5,1.); c=e+np.array([math.cos(t2),math.sin(t2)])*m*.05; ax=(int(m*.058*(1-i*.03)),int(m*.024)); cv2.ellipse(a,tuple(map(int,c)),ax,math.degrees(t2),0,360,1.,-1,cv2.LINE_AA); cv2.ellipse(col,tuple(map(int,c)),(ax[0]+2,ax[1]+2),math.degrees(t2),0,360,(g,.3+.05*i,0),-1,cv2.LINE_AA); cv2.line(col,tuple(map(int,e)),tuple(map(int,c)),(g*.7,.2,0),3,cv2.LINE_AA); p=e; th+=r.uniform(-.14,.14)
    f=lambda q:cv2.resize(q,(n,n),interpolation=cv2.INTER_AREA); return np.dstack([f(col),f(a)])
put(768,512,sprig(256,3)); put(640,640+0,np.zeros((1,1,4),np.float32)); put(640,768,sprig(256,8))
al=A[...,3:4]; f=cv2.GaussianBlur(al[...,0],(0,0),6)[...,None]; A[...,:3]=np.where(al>.4,A[...,:3],cv2.GaussianBlur(A[...,:3]*al,(0,0),6)/np.maximum(f,1e-3)); cv2.imwrite(O+'cut.png',(np.clip(A[...,[2,1,0,3]],0,1)*255).astype(np.uint8)); JS['cut']=b(A[...,[2,1,0,3]]*255,82)
for n in('moray','ribbon','shark','manta'): JS[n]=b(cv2.imread(O+'sk_%s.png'%n),84)
for n,q in X.items(): cv2.imwrite(O+'tx_%s.png'%n,(q[...,::-1]*255).astype(np.uint8))
open('/home/claude/super-fungo/data_rf.js','w').write('window.RF_TEX='+json.dumps(JS)+';'); print({k:len(v)//1024 for k,v in JS.items()})
