"""(v1273) the plant, remade: leaf blades, every stem, the climbing vines, the leaves draped over the vase -> models/bq4_plant.json
lib nodes (lf_*): length 1 along +x, y out of its face, z = -across; the rest stand where they are (tiles; x, up, -depth).
uv: leaves (length, across); stems (length/80, round)"""
import sys,json,math; sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); from meshlib import *; import glq
from scipy.ndimage import gaussian_filter1d as g1; from scipy.interpolate import interp1d
REC=json.load(open('/home/claude/work/stems_rec.json')); out=[]; R=np.random.default_rng(9)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def put(name,V,N,C,UV,F,lib=False): g=(lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)); out.append(dict(name=name,mat='plant',pos=g(V),nrm=g(N),col=C,uv=UV,idx=F))
class Acc:
    def __init__(s): s.V=[];s.N=[];s.C=[];s.U=[];s.F=[];s.n=0
    def add(s,V,N,C,U,F): s.V.append(V);s.N.append(N);s.C.append(C);s.U.append(U);s.F.append(F+s.n);s.n+=len(V)
    def get(s): return [np.concatenate(a) for a in(s.V,s.N,s.C,s.U,s.F)]
def surf(P):   # P (I,J,3) -> normals
    a=np.gradient(P,axis=0); b=np.gradient(P,axis=1); c=np.cross(a,b); l=np.linalg.norm(c,axis=-1); m=np.median(l); n=nrm(c); bad=l<m*.02; I=len(P)
    for i in range(I):     # where the blade pinches to a point it takes its neighbor's normal
        if bad[i].any(): k=i+1 if i<I//2 else i-1; k=min(max(k,1),I-2); q=n[k].mean(0); n[i][bad[i]]=q/max(np.linalg.norm(q),1e-9)
    return n
def quads(I,J): i,j=np.meshgrid(np.arange(I-1),np.arange(J-1),indexing='ij'); a=(i*J+j).ravel(); return np.concatenate([np.c_[a,a+J,a+J+1],np.c_[a,a+J+1,a+1]])
# ---- blades
def outline(kind,t):
    if kind=='heart': return .40*np.sin(np.pi*np.clip(t,0,1)**.62)**.80*(1.06-.42*t)*1.18+.0*t
    if kind=='lance': return .25*np.sin(np.pi*np.clip(t,0,1)**.80)**.92*(1-.10*t)*1.03
    return .10*np.clip(t/.10,0,1)**.5*(1-np.clip((t-.45)/.55,0,1)**1.9)
def blade(kind,I,J,seed,flat=False):
    r=np.random.default_rng(seed); t=np.linspace(0,1,I)**(1.0); s=np.linspace(-1,1,J); T,S=np.meshgrid(t,s,indexing='ij'); w=np.maximum(outline(kind,t),.004)[:,None]
    ed=np.abs(S)**6; tooth=0
    if kind=='heart': ph=(T*17)%1; tooth=ed*(.030*(ph-.5)*np.sin(np.pi*T)**.4)
    if kind=='lance': ph=(T*21)%1; tooth=ed*.012*(ph-.5)
    p=r.uniform(0,6.28,6); W=w*(1+.03*np.sin(T*7+p[0]+S))+tooth*(1 if I>30 else 0); x=T-(.055*np.abs(S)**1.3*np.exp(-(T/.10)**2) if kind=='heart' else 0)+tooth*.5*(I>30); y=S*W
    a=np.abs(S); ruf={'heart':.030,'lance':.020,'corn':.016}[kind]*(1.0 if not flat else .55)
    z=.16*w*(a**1.1)+ruf*a**2.2*(np.sin(T*{'heart':15,'lance':13,'corn':26}[kind]+p[1]+S*1.2)+.5*np.sin(T*31+p[2]-S*2))*np.sin(np.pi*T)**.5
    if I>16:   # quilting between the side veins, the midrib sunk
        nv={'heart':7.5,'lance':9,'corn':0}[kind]
        if nv: f=.27*a**.8*(1-.35*T); q=((T-f)*nv+np.where(S<0,0,.5)); z=z+.0075*np.abs(np.sin(np.pi*q))**.7*np.sin(np.pi*a)**.6*np.sin(np.pi*T)**.5
        z=z-.006*np.exp(-(a/.06)**2)
    z=z-(.05 if not flat else .02)*T**2.2*(1+.0*S)-(.30 if not flat else .06)*np.clip(T-.78,0,1)**2; P=np.stack([x,y,z],-1); N=surf(P); N=np.where(N[...,2:]<0,-N,N); C=np.ones((I*J,4))*.5; C[:,3]=(.72+.24*np.clip(a*1.6,0,1)).ravel()*.98; U=np.stack([T,S*.5+.5],-1).reshape(-1,2); return P.reshape(-1,3),N.reshape(-1,3),C,U,quads(I,J)
for nm,k,(I,J),(i,j) in (('lf_heart','heart',(52,15),(17,7)),('lf_zin','lance',(46,13),(15,7)),('lf_corn','corn',(44,9),(18,5))):
    for v in range(2): V,N,C,U,F=blade(k,I,J,11+v*7); put('%s_h%d'%(nm,v),V,N,C,U,F)
    V,N,C,U,F=blade(k,i,j,33); put(nm+'_l0',V,N,C,U,F)
V,N,C,U,F=blade('lance',56,17,5,True); put('lf_walk',V,N,C,U,F)          # the ones he walks along: level down the middle
# ---- a stem along a path
def resample(p,step):
    p=np.asarray(p,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; keep=np.r_[True,np.diff(d)>1e-6]; p,d=p[keep],d[keep]; n=max(4,int(d[-1]/.25)); q=interp1d(d,p,axis=0,kind='cubic' if len(d)>3 else 'linear')(np.linspace(0,d[-1],n)); s=min(5.,n/12); e0,e1=q[0].copy(),q[-1].copy(); m=g1(q,s,axis=0,mode='nearest'); w=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/(2.5*s+1),0,1)[:,None]; q=q*(1-w)+m*w; q[0],q[-1]=e0,e1
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; k=max(5,int(d[-1]/step)+1); g=np.linspace(0,d[-1],k); return interp1d(d,q,axis=0)(g),g
def frames(p):
    t=nrm(np.gradient(p,axis=0)); a=np.array([0,1.,0]) if abs(t[0][1])<.9 else np.array([1.,0,0]); u=nrm(np.cross(t[0],a)); U=[]
    for k in range(len(p)): u=nrm(u-t[k]*(u@t[k])); U.append(u)
    U=np.array(U); return t,U,np.cross(t,U)
def stem(A,p,r0,r1,kind,seed,n,step,cap=(True,True),neck=1.25,node=5.,tone=None):
    r=np.random.default_rng(seed); q,L=resample(p,step); k=len(q); T=L/L[-1]; ph=r.uniform(0,6.28,4); w=.05*np.sin(L*.55+ph[0])+.03*np.sin(L*1.3+ph[1]); t,u,v=frames(q); q=q+u*(w*np.clip(np.minimum(L,L[-1]-L)/3,0,1))[:,None]
    rad=r0+(r1-r0)*T; rad=rad*(1+(neck-1)*np.exp(-(L/.55)**2)); nd=np.zeros(k); x=r.uniform(1.5,node)
    while x<L[-1]-2: nd+=np.exp(-((L-x)/.22)**2); x+=r.uniform(.75,1.35)*node
    rad=rad*(1+.20*nd+.03*np.sin(L*2.1+ph[2])); a=np.linspace(0,2*np.pi,n+1); rib=1+(.055 if kind=='sun' else .03)*np.cos(a*(5 if n>9 else 3)+ph[3])[None]*np.ones((k,1)); rr=rad[:,None]*rib
    P=q[:,None]+(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*v[:,None])*rr[...,None]; N=nrm(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*v[:,None]+np.zeros_like(P))
    base=np.array(tone if tone is not None else [(.30,.45,.17),(.35,.50,.19),(.25,.42,.18),(.40,.50,.22)][r.integers(4)])*r.uniform(.88,1.10); up=q[:,2]; C=np.ones((k,1))*base; c=lambda a,b,f:a*(1-f[:,None])+np.array(b)*f[:,None]
    if kind=='sun': C=c(C,(.42,.40,.20),.35*(.5+.5*np.sin(L*.31+ph[1])))
    C=c(C,(.52,.40,.24),.22*sstep(.3,.9,np.sin(L*.21+ph[2]))); C=c(C,(.60,.68,.36),.55*sstep(-94,-106,up)); C=c(C,(.56,.62,.30),.45*np.exp(-(L/.8)**2)); C=c(C,(.22,.30,.11),.55*nd)
    ao=.62+.36*sstep(-96,-70,up); Cc=np.repeat(np.c_[C,ao][:,None],n+1,1); U=np.stack([np.repeat(((L+r.uniform(0,3))/80)[:,None],n+1,1),np.repeat((a/(2*np.pi))[None],k,0)],-1); A.add(P.reshape(-1,3),N.reshape(-1,3),Cc.reshape(-1,4),U.reshape(-1,2),quads(k,n+1)[:,::-1])
    for e,on in ((0,cap[0]),(k-1,cap[1])):   # a cut end: pale pith inside a green ring, cut on the slant
        if not on: continue
        s=-1 if e==0 else 1; ring=P[e][:-1]; c0=ring.mean(0)+t[e]*s*.02; V=np.concatenate([ring,c0+(ring-c0)*.80+t[e]*s*.03,[c0-t[e]*s*.05*rad[e]]]); m=n; F=[]
        for i in range(m): j=(i+1)%m; F+=[(i,j,m+j),(i,m+j,m+i),(m+i,m+j,2*m)]
        F=np.array(F); F=F if s<0 else F[:,::-1]; Cc=np.concatenate([np.tile([.45,.55,.25,.8],(m,1)),np.tile([.78,.84,.58,.9],(m,1)),[[.66,.74,.46,.8]]]); A.add(V,np.tile(t[e]*s,(len(V),1)),Cc,np.full((len(V),2),.31),F)
    return q,L,t,u,v,rad
def leafon(A,base,dir_,nor,Lf,seed,wk=1.,curl=0.,hi=True,kind='lance',lit=1.):
    V,N,C,U,F=blade(kind,(20 if hi==1 else 14) if hi else 8,(9 if hi==1 else 7) if hi else 5,seed); r=np.random.default_rng(seed); d=nrm(np.asarray(dir_,float)); s=nrm(np.cross(nor,d)); n=np.cross(d,s); V=V*[Lf,Lf*wk,Lf]; V[:,2]-=curl*Lf*(V[:,0]/Lf)**2; M=np.stack([d,s,n]); tn=r.uniform(.42,.58)*lit; C=C.copy(); C[:,:3]=np.array([tn*.98,tn,tn*.9]); C[:,3]=.95; A.add(V@M+base,N@M,C,U,F); 
# ---- every stem in the bouquet
rec=REC['rec']; S={}; tot=0
for i,q in enumerate(rec):
    key='s_'+'_'.join(str(int(math.floor(v*20+.5))) for v in q['p'][0]); A=Acc(); near=min(a[1] for a in q['p'] if a[2]>-104)<9.5; big=q['r0']>.2
    n,st=(11,.95) if near and big else (8,1.4) if near else (7,2.4) if big else (5,3.0); r0,r1=q['r0'],q['r1']
    qq,L,t,u,v,rad=stem(A,q['p'],r0,r1,q['kind'],i,n,st,cap=(False,True),neck=1.3,node=4.6)
    r=np.random.default_rng(i+500); m=0       # young leaves where the old ones were stripped
    if q['r0']>.15:
        for x in np.arange(2.5,L[-1]-3,3.4 if near else 6.):
            k=int(np.searchsorted(L,x+r.uniform(-1,1))); k=min(max(k,1),len(L)-2); 
            if qq[k][2]<-77 or r.random()<(.45 if near else .72) or qq[k][1]<4.6: continue
            a=r.uniform(0,6.28); o=np.cos(a)*u[k]+np.sin(a)*v[k]; o=nrm(o+np.array([0,.35,.2])); sg=-t[k] if t[k][2]<0 else t[k]; d=nrm(o*1.0+sg*r.uniform(.5,1.1)); b=qq[k]+o*rad[k]*.8
            for h in range(2): leafon(A,b,d if h==0 else nrm(-o*1.0+sg*.8),nrm(sg-o*.4),r.uniform(1.7,3.1)*(1 if h==0 else .65),i*7+h,.95,.12,2 if near else 0); m+=1
    V,N,C,U,F=A.get(); C[:,:3]=np.clip(C[:,:3],0,1); put(key,V,N,C,U,F); out[-1]['leafstart']=0; tot+=len(F); S[key]=1
print('stems',len(S),tot)
# leaves carried in the same mesh need their own picture: they are told apart by the color's blue sign -> written as a second node
def split():   # stems and leaves apart: a stem's uv never passes .6 with v free; rebuild by component size is slow, so the parts were tagged by grey color
    o2=[]
    for p in out:
        if not p['name'].startswith(('s_','v_','stub')): o2.append(p); continue
        c=p['col']; g=(np.abs(c[:,0]-c[:,1]*.98)<1e-6)&(np.abs(c[:,2]-c[:,1]*.9)<1e-6); f=p['idx']; lf=g[f[:,0]]
        for tag,sel in (('',~lf),('+leaf',lf)):
            if sel.any(): u,ix=np.unique(f[sel],return_inverse=True); o2.append(dict(name=p['name']+tag,mat='plant',pos=p['pos'][u],nrm=p['nrm'][u],col=c[u],uv=p['uv'][u],idx=ix.reshape(-1,3)))
    return o2
# ---- the climbs: sweet-pea like vines, two stems wound round each other, leaves in pairs, tendrils that coil
BOX=[]
for ci,K in enumerate(REC['climbs']):
    x=K['c']+.5; hang=K['k']=='hang'; d=-.3 if hang else .55; top=-K['r0']+(.8 if hang else 1.6); bot=-(K['r1']+1)-.1; A=Acc(); H=top-bot; r=np.random.default_rng(70+ci); N=int(H*8)
    for j in range(3):
        z=np.linspace(top+(.5 if j else .9),bot-[.1,.7,-1.6][j],N); a=j*2.1+z*1.25+.4*np.sin(z*.7+j); rr=[.15,.17,.24][j]*(1+.25*np.sin(z*1.1+j*2)); p=np.c_[x+np.cos(a)*rr+.10*np.sin(z*.8),d-np.sin(a)*rr,z]
        if j<2: p[-int(N*.10):,0]+=np.linspace(0,1,int(N*.10))**2*(.5 if j else -.35)
        e=np.clip(1-np.minimum(np.arange(len(p)),len(p)-1-np.arange(len(p)))/7.,0,1)**1.5; p[:,1]+=.55*e; p[:,2]+=np.where(np.arange(len(p))<len(p)/2,-.25,.0)*e; stem(A,p,[.135,.115,.075][j],[.075,.055,.04][j],'vine',900+ci*5+j,10,.22,cap=(True,True),neck=.35,node=1.5,tone=[(.58,.80,.24),(.64,.86,.30),(.54,.74,.28)][j])
    z=top-.35; k=0; ang=r.uniform(0,6)
    while z>bot+.15:
        sg=1 if k%2 else -1; b=np.array([x+.10*np.sin(z*.8),d,z])
        for h,(s2,l) in enumerate(((sg,r.uniform(1.15,1.45)),(-sg,r.uniform(.75,1.0)))):
            up_=r.uniform(.15,.75); dr=nrm(np.array([s2,-r.uniform(.05,.45),up_-.25*h])); pet=b+dr*r.uniform(.30,.42); zc=np.linspace(0,1,7)[:,None]; stem(A,b+(pet-b)*zc+np.array([0,0,-.05])*np.sin(zc*np.pi),.050,.040,'vine',k*3+h,7,.12,cap=(False,False),neck=1.2,node=9,tone=(.62,.84,.30)); no=nrm(np.array([-.35*s2*r.uniform(0,1),-1.,.55+r.uniform(-.2,.3)])); m0=A.n; leafon(A,pet,dr,no,l,ci*50+k*2+h,1.35,.22,1,'lance',1.42); V=np.concatenate(A.V[-1:]); BOX.append([V[:,0].min(),V[:,2].min(),-V[:,1].max(),V[:,0].max(),V[:,2].max(),-V[:,1].min()])
        if k%2==0:   # a tendril: a reach, then a spring
            s=np.linspace(0,1,64); reach=np.clip(s/.45,0,1); co=np.clip((s-.40)/.60,0,1); w=co*2*np.pi*3.2; rc=.17*(1-.45*co)*np.clip(co*5,0,1); q=b+np.c_[sg*(-.95*reach-.10*co)+rc*np.cos(w)*.6,-.25*reach-rc*np.sin(w),.55*np.sin(reach*1.6)-.62*co+rc*np.cos(w)*.75]; stem(A,q,.036,.018,'vine',k+300,6,.07,cap=(False,False),neck=1.,node=30,tone=(.72,.92,.40))
        z-=r.uniform(.80,1.02); k+=1
    V,N,C,U,F=A.get(); put('v_%d'%ci,V,N,C,U,F); print('vine',ci,len(F))
# ---- the three long leaves over the vase's lip: up out of the mouth, over, down the outside, and out level where he walks
def ribbon(name,ctrl,Ws,wd,seed):
    p=np.array([c for c in ctrl],float); q,L=resample(p,.30); k=len(q); d=np.linalg.norm(p[:,None]-q[None],axis=2).argmin(1); d=np.maximum.accumulate(d); d=d+np.arange(len(d))*1e-3; W=g1(np.stack([np.interp(np.arange(k),d,np.array(Ws)[:,i]) for i in range(3)],1),2.2,axis=0,mode='nearest'); T=nrm(np.gradient(q,axis=0)); W=nrm(W-T*(W*T).sum(1,keepdims=True)); N=nrm(np.cross(T,W)); w=np.interp(np.arange(k),d,wd); J=15; s=np.linspace(-1,1,J); r=np.random.default_rng(seed); ph=r.uniform(0,6.28,4); a=np.abs(s)[None]; Lx=L[:,None]
    lift=(.20*a**1.2*w[:,None]*(1-.35*a))+.075*a**2.5*(np.sin(Lx*1.35+ph[0]+s*1.3)+.5*np.sin(Lx*2.9+ph[1]-s*2))-.05*np.exp(-(a/.13)**2); wm=w[:,None]*(1+.03*np.sin(Lx*1.9+ph[2]+s)); P=q[:,None]+W[:,None]*(s[None]*wm)[...,None]+N[:,None]*(lift-.03)[...,None]; Nn=surf(P); Nn=np.where((Nn*N[:,None]).sum(-1,keepdims=True)<0,-Nn,Nn); C=np.ones((k*J,4))*.5; C[:,3]=.94; Tt=L/L[-1]; U=np.stack([np.repeat((.04+.94*Tt)[:,None],J,1),np.repeat((s*.5+.5)[None],k,0)],-1); put(name,P.reshape(-1,3),Nn.reshape(-1,3),C,U.reshape(-1,2),quads(k,J)); return P,s
for j,(row,c0,c1) in enumerate(((103,41,48),(94,40,47),(85,43,50))):
    u=-row; xr=50.72-.10*j; dv=.35+.55*j; rd=1.15; y0=0.; c=[(62+3*j,6+j,-80),(57.5+2*j,3.2+j,-76.6),(54.5+j*.6,1.9+j*.7,-76.3),(52.4,1.3+j*.6,-77.0),(51.35,1.0+j*.55,-77.55),(xr+.05,.75+j*.6,-79.0)]; w=[(0,-.9,-.4)]*4+[(.25,-.85,-.35),(.62,-.75,-.15)]; wd=[.4,.75,.95,1.05,1.1,1.12]
    if row>90: zz=np.arange(-82,u+3.4,-4.); c+=[(xr,dv+.10*math.sin(z),z) for z in zz]; w+=[(.66,-.75,0)]*len(zz); wd+=[1.15]*len(zz)
    c+=[(xr,dv*.6+.05,u+2.7),(xr-.10,.12,u+1.25),(xr-.42,.04,u+.42),(xr-1.05,0,u+.04)]; w+=[(.64,-.76,-.05),(.52,-.82,-.24),(.24,-.86,-.44),(0,-.86,-.50)]; wd+=[1.15]*4
    xs=np.arange(xr-2.5,c0+.6,-1.5); c+=[(x,0,u+.0) for x in xs]+[(c0+.1,0,u-.02),(c0-.8,.02,u-.42),(c0-1.6,.05,u-1.5),(c0-2.1,.1,u-3.2),(c0-2.3,.15,u-5.2)]; w+=[(0,-.86,-.50)]*(len(xs)+1)+[(.1,-.88,-.45),(.25,-.9,-.3),(.35,-.9,-.15),(.4,-.9,0)]; wd+=[1.15]*len(xs)+[1.12,1.0,.78,.46,.03]
    P,s=ribbon('d_%d'%j,c,w,wd,40+j); m=P[:,7]; f=(m[:,0]>c0)&(m[:,0]<49.4)&(np.abs(m[:,2]-u)<1.5); print('drape',j,'height under him',(m[f,2]-u).min().round(2),(m[f,2]-u).max().round(2))
A=Acc(); s=np.linspace(0,1,12); stem(A,np.c_[.2+.35*np.sin(s*2.2),1.0+.6*s,-.35-3.1*s],.17,.15,'plain',77,12,.22,cap=(False,True),node=1.7); leafon(A,np.array([.5,1.35,-1.6]),(.8,.1,-.55),(0,-.6,.8),1.3,5,1.1,.2); V,N,C,U,F=A.get(); put('stub',V,N,C,U,F)
o=split(); print('nodes',len(o),'tris',sum(len(p['idx']) for p in o)); glq.write('/home/claude/super-fungo/models/bq4_plant.json',o); json.dump([[round(v,3) for v in b] for b in BOX],open('/home/claude/work/fe/vinebox.json','w'))
import gzip; print(len(gzip.compress(open('/home/claude/super-fungo/models/bq4_plant.json','rb').read()))//1024,'KB')
