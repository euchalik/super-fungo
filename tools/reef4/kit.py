"""THE CORALS, each after a photo of the real one (reef-coral-refs): staghorn, elkhorn table, brain, star, pillar, tube and barrel sponges, sea fan, soft tree coral, anemone, lettuce plates, leather coral, feather star, giant clam. Every one stands on z=0, one skin, no pipes stuck together.
Materials: brain / star / skin (relief pictures laid on by the game), cut (cut-out growth, UV), tent (tentacles; UV.y = how far along), lip (clam's mantle)"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import *; from palm import _add
from sdf import solid as SOL, smin, smax, cone, ell
def put(o,m,P,F,N,C,UV=None): o.put(m,P,F,N,C); o[m][-1]['UV']=np.zeros((len(P),2)) if UV is None else np.asarray(UV,float); return o
CELL=dict(fan=(0,0,640,640),fan2=(0,640,384,384),feather=(640,0,128,640),t1=(768,0,256,256),t2=(768,256,256,256),t3=(384,640,256,256),sp1=(768,512,256,256),sp2=(640,768,256,256))
def cell(k,u,v): x,y,w,h=CELL[k]; return np.c_[(x+2+np.clip(u,0,1)*(w-4))/1024,(y+2+np.clip(v,0,1)*(h-4))/1024]
def branchy(segs,k,st,tris,col,tip,tipw=.35,grow=None):
    """a whole thicket as one solid: segs (a,b,ra,rb), joined with a web in every fork"""
    A=np.array([s[0] for s in segs],float); B=np.array([s[1] for s in segs],float); ra=np.array([s[2] for s in segs]); rb=np.array([s[3] for s in segs]); AB=B-A; L2=(AB**2).sum(1)
    def f(p):
        q=p.reshape(-1,3); d=np.full(len(q),9.); s=np.zeros(len(q)); near=np.full(len(q),9.)
        for i in range(0,len(A)):
            lo=np.minimum(A[i],B[i])-ra[i]-.5; hi=np.maximum(A[i],B[i])+ra[i]+.5; j=np.flatnonzero(((q>lo)&(q<hi)).all(1))
            if not len(j): continue
            t=np.clip(((q[j]-A[i])@AB[i])/L2[i],0,1); e=np.linalg.norm(q[j]-A[i]-t[:,None]*AB[i],axis=1)-(ra[i]+(rb[i]-ra[i])*t); d[j]=smin(d[j],e,k)
        return d.reshape(p.shape[:-1])
    V=np.vstack([A,B]); m=ra.max()+.25; P,N,F=SOL(f,V.min(0)-m,V.max(0)+m,st,tris); ends=np.array([s[1] for s in segs if s[4]],float); dd=cdist(P,ends).min(1) if len(ends) else np.full(len(P),9.); w=np.clip(1-dd/tipw,0,1)**.8; h=np.clip(P[:,2]/max(P[:,2].max(),.1),0,1); C=np.array(col)*(.55+.45*h)[:,None]; C=C*(1-w[:,None])+np.array(tip)*w[:,None]; return P,N,F,C
from scipy.spatial.distance import cdist
def staghorn(R=1.5,sd=0,col=(.95,.45,.16),tip=(1.,.88,.72),tris=2300,lv=4):      # open antlers, white at the growing ends
    r=rnd(sd); S=[]
    def go(p,d,l,w,k):
        m=p+d*l*.55+r.normal(0,.03,3); e=p+d*l+r.normal(0,.04,3); S.append((p,m,w,w*.92,0)); S.append((m,e,w*.92,w*.80 if k else w*.55,k==0))
        if k==0: return
        for i in range(2 if r.uniform()<.6 else 3): a=r.uniform(0,TAU); n=nrm(d+np.array([math.cos(a),math.sin(a),.25])*r.uniform(.60,1.0)); n[2]=max(n[2],.28); go(e,nrm(n),l*r.uniform(.68,.90),w*.80,k-1)
        if r.uniform()<.5: a=r.uniform(0,TAU); go(m,nrm(d*.6+np.array([math.cos(a),math.sin(a),.5])),l*.5,w*.72,0)
    for i in range(5): a=i*TAU/5+r.uniform(-.3,.3); go(np.array([math.cos(a)*.12*R,math.sin(a)*.12*R,-.12*R]),nrm(np.array([math.cos(a)*.85,math.sin(a)*.85,1.])),.40*R,.070*R,lv-1)
    P,N,F,C=branchy(S,.035*R,.034*R,tris,col,tip,.17*R); return put(Dish(),'skin',P,F,N,C)
def table(hw=2.6,dp=2.1,H=2.6,sd=0,col=(.30,.72,.62),tip=(.85,1.,.86),tris=1400,nub=300):      # a shelf of fused branches on one foot, its top crowded with short upright tips; the top he stands on is z=0
    r=rnd(sd); wob=lambda a:1+.07*np.sin(a*3+sd)+.05*np.sin(a*5+sd*2)+.03*np.sin(a*9+sd)
    def f(p):
        x,y,z=p[...,0]/hw,p[...,1]/dp,p[...,2]; a=np.arctan2(y,x); q=np.hypot(x,y)/wob(a); zt=-.03-.10*np.clip(q,0,1)**3+.03*np.sin(x*9+y*4); th=.16+.42*np.clip(1-q,0,1)**1.3; d=np.maximum(z-zt,zt-th-z); d=smax(d,(q-1)*min(hw,dp)*.8,.16); g=.05*np.sin(a*34+q*3)*np.clip(q*1.6-.5,0,1); d=d+g*np.clip((zt-z)*6,0,1); s_=cone(p,(.05*hw,1.75,-.25),(.14*hw,2.9+.10*H,-H),.50,.62+.06*H)+.10*np.sin(z*3.1+a*2)*np.sin(a*3+z); return np.maximum(smin(d*.9,s_,.5),z-zt)
    P,N,F=SOL(f,(-hw*1.2,-dp*1.25,-H-.9),(hw*1.2,max(dp*1.25,4.4+.2*H),.1),.10 if hw<3 else .13,tris); q=np.hypot(P[:,0]/hw,P[:,1]/dp); e=np.clip(q*1.7-.85,0,1)*(P[:,2]>-.5); C=np.array(col)*np.where(N[:,2:]>.3,1.,.62)*(1-e[:,None])+np.array(tip)*e[:,None]; o=put(Dish(),'skin',P,F,N,C)
    V=[];T=[];NN=[];CC=[]
    for i in range(nub):
        a=r.uniform(0,TAU); q=math.sqrt(r.uniform())*.97; x,y=math.cos(a)*q*hw*wob(a),math.sin(a)*q*dp*wob(a); ln=abs(y)<.85; h=(r.uniform(.05,.09) if ln else r.uniform(.16,.34)); w=.085; zt=-.05-.10*q**3; t=np.array([math.cos(a)*q*.5,math.sin(a)*q*.5,1.])*h; b=len(V); k=5
        for j in range(k): b_=j*TAU/k; u=np.array([math.cos(b_),math.sin(b_),0]); V+=[np.array([x,y,zt-.03])+u*w,np.array([x,y,zt])+t*.8+u*w*.62]; NN+=[u,nrm(u+[0,0,.7])]; CC+=[np.array(col)*.85,np.array(col)*.3+np.array(tip)*.7]
        V.append(np.array([x,y,zt])+t); NN.append([0,0,1.]); CC.append(tip)
        for j in range(k): c,d=b+2*j,b+2*((j+1)%k); T+=[[c,d,d+1],[c,d+1,c+1],[c+1,d+1,b+2*k]]
    return put(o,'skin',V,T,np.array(NN),np.array(CC))
def dome(R=1.5,H=1.1,sd=0,col=(.90,.72,.22),low=(.45,.30,.14),m='brain',n=13,lob=.12):
    nu=int(n*2.4); a=np.arange(nu)/nu*TAU; V=[];C=[]
    for i in range(n):
        t=i/(n-1)*2.05; 
        for b in a: L_=min(1,math.sin(min(t,1.571))*1.6); k=1+L_*(lob*math.sin(b*2+sd)+lob*.6*math.sin(b*3+sd*2.1)+lob*.7*math.sin(t*4+b*2+sd)); q=math.sin(t)**.80 if t<1.571 else 1-.5*(t-1.571)**2; V.append((q*math.cos(b)*R*k,q*math.sin(b)*R*k,H*(.20+.80*math.cos(t))*(1+L_*lob*.4*math.sin(b*3+sd))))
    F=[]
    for i in range(n-1):
        for j in range(nu): A,B=i*nu+j,i*nu+(j+1)%nu; F+=[[A,A+nu,B+nu],[A,B+nu,B]]
    V=np.array(V); F=np.array(F); N=smooth_normals(V,F); N=np.where((N*V).sum(1,keepdims=True)<0,-N,N); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (fn*V[F].mean(1)).sum()>0 else F[:,::-1]; h=np.clip(V[:,2]/H,0,1)[:,None]**.7; return put(Dish(),m,V,F,N,np.array(low)*(1-h)+np.array(col)*h)
def fingers(R=1.2,H=2.,sd=0,n=9,col=(.86,.70,.35),tip=(1.,.92,.62),m='star',tris=1100,fat=.27):      # pillar coral: stout rounded columns from one base
    r=rnd(sd); S=[]
    for i in range(n): a=i*2.4; q=R*.75*math.sqrt(i/n); p=np.array([math.cos(a)*q,math.sin(a)*q,-.15]); h=H*(1-.45*(q/R))*r.uniform(.75,1.1); d=nrm(np.array([math.cos(a)*q*.28,math.sin(a)*q*.28,1.])+r.normal(0,.06,3)); w=fat*R*r.uniform(.85,1.15); S+=[(p,p+d*h*.6,w*1.15,w,0),(p+d*h*.6,p+d*h+r.normal(0,.05,3),w,w*.86,1)]
    P,N,F,C=branchy(S,.20*R,.085*R,tris,col,tip,.7*R*.5); return put(Dish(),m,P,F,N,C)
def tubes(H=2.6,sd=0,n=6,col=(.56,.28,.86),lip=(.92,.66,1.),tris=2000,fat=.30):      # tube sponges: open vases grown from one foot, each leaning out, hollow
    r=rnd(sd); T=[]
    for i in range(n): a=i*2.4+r.uniform(-.3,.3); q=.28*math.sqrt(i)*fat/.3; h=H*r.uniform(.55,1.) if i else H; p=np.array([math.cos(a)*q,math.sin(a)*q,-.2]); d=nrm(np.array([math.cos(a)*.16*math.sqrt(i),math.sin(a)*.16*math.sqrt(i),1.])); m_=p+d*h*.55; e=p+d*h+np.array([math.cos(a),math.sin(a),0])*.05*h; T.append((p,m_,e,fat*r.uniform(.85,1.15)))
    def f(p):
        d=np.full(p.shape[:-1],9.); c=np.full(p.shape[:-1],9.)
        for a,m_,e,w in T: k=smin(cone(p,a,m_,w*.72,w*.98),cone(p,m_,e,w*.98,w*1.10),.1); ax=nrm(e-m_); k=smax(k,((p-e)@ax),.07); d=smin(d,k,.16); c=np.minimum(c,cone(p,m_*.9+a*.1,e+ax*.5,w*.60,w*.82))
        return smax(d,-c,.06)+.018*np.sin(p[...,2]*9+p[...,0]*5)*np.sin(p[...,1]*11+p[...,0]*7)
    P,N,F=SOL(f,(-1.5*fat/.3-.3*H*.3,-1.5*fat/.3-.3*H*.3,-.5),(1.5*fat/.3+.3*H*.3,1.5*fat/.3+.3*H*.3,H+.4),.055,tris); w=np.zeros(len(P)); ins=np.zeros(len(P))
    for a,m_,e,rw in T: ax=nrm(e-m_); t=(P-e)@ax; q=np.linalg.norm(P-e-np.outer(t,ax),axis=1); w=np.maximum(w,np.clip(1+t/.35,0,1)*(t<.2)*(q<rw*1.3)); ins=np.maximum(ins,((q<rw*.84)&(t<-.08)&(t>-h)&(np.einsum('ij,ij->i',N,P-e-np.outer(t,ax))<0)).astype(float))
    h_=np.clip(P[:,2]/H,0,1)[:,None]; C=np.array(col)*(.55+.5*h_); C=C*(1-w[:,None])+np.array(lip)*w[:,None]; C=C*(1-.72*ins[:,None]); return put(Dish(),'skin',P,F,N,C)
def barrel_(R=1.1,H=1.9,sd=0,col=(.78,.28,.22),lip=(1.,.62,.44)):      # barrel sponge: a great ribbed jar
    pr=[(0,0),(.55,0),(.80,.25),(1.0,.62),(1.02,.9),(.92,1.14),(.80,1.24),(.68,1.20),(.60,1.02),(.55,.7),(.35,.42),(0,.36)]; pr=[(a*R,b*H/1.24) for a,b in densify(pr,.16)]; p=revolve(pr,40,lambda a,*_:1+.07*np.abs(np.sin(a*8+sd))-.03); V=p.V; h=np.clip(V[:,2]/H,0,1); q=np.hypot(V[:,0],V[:,1])/R; w=np.exp(-((h-.99)/.10)**2)[:,None]; C=np.array(col)*(.5+.55*h)[:,None]; C=C*(1-w)+np.array(lip)*w; N=smooth_normals(V,p.F); ins=((N[:,0]*V[:,0]+N[:,1]*V[:,1])<0)&(h>.25); C=np.where(ins[:,None]&(h<.93)[:,None],C*.35,C); return put(Dish(),'skin',V,p.F,N,C)
def card(k,w,h,cup=.25,n=7,sd=0,col=(1,1,1),twist=0.):      # a fan: a cut-out sheet, cupped, standing on its foot
    U_,V_=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n),indexing='ij'); x=(U_-.5)*w; z=(1-V_)*h; y=cup*w*((U_-.5)*2)**2*.5+.10*h*np.sin((1-V_)*2.4+sd)*.6+twist*x*(1-V_); P=np.stack([x,y,z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); N=smooth_normals(P,F); N=np.where(N[:,1:2]>0,-N,N); return put(Dish(),'cut',P,F,N,col,cell(k,U_.ravel(),V_.ravel()))
def fan(s=3.,sd=0,col=(.72,.26,.86)):
    o=card('fan' if sd%2==0 else 'fan2',s*1.05,s,.22,8,sd,col,.05); t=tube([[0,0,-.15],[0,0,.0],[0,-.01,.09*s]],[.055*s,.042*s,.018*s],8); return put(o,'skin',t.V,t.F,smooth_normals(t.V,t.F),np.array(col)*.7)
def soft(H=2.6,sd=0,col=(1.,.30,.48),stem=(1.,.80,.84),k=130):      # the carnation tree: a pale swollen trunk, every branch ending in puffs of polyps
    r=rnd(sd); S=[]; E=[]
    def go(p,d,l,w,n):
        e=p+d*l; S.append((p,e,w,w*.72,0))
        if n==0: E.append((e,d)); E.append((p+d*l*.6,d)); E.append((p+d*l*.25,d)); return
        for i in range(3): a=i*TAU/3+r.uniform(-.5,.5); go(e-d*l*.12*i,nrm(d+np.array([math.cos(a),math.sin(a)*.8,.15])*r.uniform(.6,.95)),l*r.uniform(.72,.95),w*.66,n-1)
    go(np.array([0,0,-.15]),np.array([.03,0,1.]),H*.26,.10*H*.8,2); P,N,F,C=branchy(S,.06*H,.045*H,380,stem,stem,.1); o=put(Dish(),'skin',P,F,N,C); V=[];T=[];UV=[];NN=[];CC=[]
    for i in range(k):
        e,d=E[i%len(E)]; c=e+r.normal(0,.05*H,3)+d*.05*H; s=H*r.uniform(.095,.15); n=nrm(np.array([r.normal(0,.55),-1.,r.normal(.25,.5)])); u=nrm(np.array([0,0,1.])+d*.9+r.normal(0,.25,3)); u=nrm(u-n*(u@n)); x=np.cross(u,n); q=('t1','t2','t3')[i%3]; b=len(V); V+=[c-x*s-u*s,c+x*s-u*s,c+x*s+u*s,c-x*s+u*s]; UV+=cell(q,np.array([0,1,1,0]),np.array([1,1,0,0])).tolist(); dp=nrm(c-np.array([0,0,H*.5])); NN+=[nrm(dp+n*.35)]*4; g=r.uniform(.8,1.12); CC+=[np.array(col)*g]*4; T+=[[b,b+1,b+2],[b,b+2,b+3]]
    return put(o,'cut',V,T,np.array(NN),np.array(CC),UV)
def anemone(R=1.2,sd=0,n=110,col=(.50,.86,.46),tip=(1.,.42,.74),foot=(.86,.34,.52)):      # bubble-tip anemone: a fat column, tentacles that swell before the end
    r=rnd(sd); p=revolve([(0,0),(R*.62,0),(R*.58,.25*R),(R*.66,.5*R),(R*.95,.66*R),(R*.92,.74*R),(R*.45,.68*R),(0,.64*R)],26,lambda a,*_:1+.05*np.sin(a*5+sd)); o=put(Dish(),'skin',p.V,p.F,smooth_normals(p.V,p.F),foot); V=[];F=[];C=[];UV=[]; K=6; M=8
    for i in range(n):
        q=math.sqrt((i+.5)/n); a=i*2.39996; b=np.array([math.cos(a),math.sin(a),0]); L=R*r.uniform(.80,1.15); w=R*.064; P=[]; d=nrm(b*(.15+.95*q**2.5)+np.array([0,0,1.])+r.normal(0,.10,3)); c=b*q*R*.86+[0,0,.66*R]; ph=r.uniform(0,6.28); dr=r.normal(0,.30,3); dr[2]=-.06-.25*q*q; 
        for j in range(M): t=j/(M-1); P.append(c+d*L*t+dr*L*t*t*.75)
        rad=np.array([1.15,1.0,.95,.95,1.05,1.45,1.35,.35])*w; t_=tube(np.array(P),rad,K); s=len(V); V+=t_.V.tolist(); F+=(t_.F+s).tolist(); m=len(t_.V); tt=np.r_[np.repeat(np.linspace(0,1,M),K),np.zeros(m)][:m]; tt[M*K:]=np.where(np.linalg.norm(t_.V[M*K:]-P[-1],axis=1)<.1,1,0); k=np.clip((tt-.60)/.22,0,1)[:,None]; C+=(np.array(col)*(.45+.6*tt[:,None])*(1-k)+np.array(tip)*k).tolist(); UV+=np.c_[np.full(m,(i*.618)%1),tt].tolist()
    V=np.array(V); F=np.array(F); return put(o,'tent',V,F,smooth_normals(V,F),np.array(C),UV)
def plates(R=1.7,sd=0,col=(.92,.50,.30),rim=(1.,.90,.70),n=3):      # lettuce coral: ruffled scrolls one over another
    r=rnd(sd); o=Dish()
    for i in range(n):
        a0=i*1.9+sd; R_=R*(1-.16*i); z0=.15+.42*i*R/1.7; w=2.6; nu,nv=15,5; U_,V_=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); a=a0+(U_-.5)*w*1.5; e=np.sin(U_*math.pi)**.35; rr=R_*(.10+.90*V_*e); z=z0*(1-.0*V_)+.42*R_*V_**1.6+.16*R_*V_**2*np.sin(U_*21+sd+i)*.8-.10*R_; X=np.stack([np.cos(a)*rr,np.sin(a)*rr,z],-1).reshape(-1,3); q,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij'); b=(q*nv+j).ravel(); F=np.vstack([np.c_[b,b+nv,b+nv+1],np.c_[b,b+nv+1,b+1]]); N=smooth_normals(X,F); N=np.where(N[:,2:]<0,-N,N); fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])[:,2].sum(); F=F if fn>0 else F[:,::-1]; k=np.clip(V_.ravel()*3.2-2.2,0,1)[:,None]; C=np.array(col)*(.50+.5*V_.ravel()[:,None])*(1-k)+np.array(rim)*k; th=.06*R/1.7; bd=np.r_[np.arange(0,nu*nv,nv)+nv-1]; X2=X-N*th
        put(o,'skin',np.vstack([X,X2]),np.vstack([F,F[:,::-1]+len(X)]+[np.array([[g[0]+s0,g[1]+s0,g[1]+s1],[g[0]+s0,g[1]+s1,g[0]+s1]]) for g in [(bd[t],bd[t+1]) for t in range(nu-1)]+[(t,t+1) for t in range(nv-1)]+[((nu-1)*nv+t+1,(nu-1)*nv+t) for t in range(nv-1)] for s0,s1 in((len(X),0),)]),np.vstack([N,-N]),np.vstack([C,C*.55]))
    d=dome(R*.5,R*.55,sd,np.array(col)*.5,np.array(col)*.3,'skin',7,.1)['skin'][0]; return put(o,'skin',d['P'],d['F'],d['N'],d['C'])
def leather(R=1.1,H=1.,sd=0,col=(.90,.80,.44),rim=(1.,.95,.70)):      # toadstool leather coral: a thick stalk, a folded cap of short polyps
    nu,nv=40,11; U_,V_=np.meshgrid(np.arange(nu)/nu*TAU,np.linspace(0,1,nv),indexing='ij'); pr=np.array([(0,1.02),(.30,1.0),(.60,1.0),(.86,1.04),(1.0,1.0),(1.02,.90),(.84,.80),(.52,.72),(.36,.5),(.38,.2),(.46,-.1)]); rr=np.interp(V_,np.linspace(0,1,nv),pr[:,0])*R; z=np.interp(V_,np.linspace(0,1,nv),pr[:,1])*H; k=np.clip(rr/R*1.6-.7,0,1); z=z+.26*R*k*np.sin(U_*6+sd+.6*np.sin(U_*2)); rr=rr*(1+.10*k*np.sin(U_*3+sd*2)); P=np.stack([np.cos(U_)*rr,np.sin(U_)*rr,z],-1).reshape(-1,3); F=[]
    for i in range(nu):
        for j in range(nv-1): a,b=i*nv+j,((i+1)%nu)*nv+j; F+=[[a,a+1,b+1],[a,b+1,b]]
    F=np.array(F); N=smooth_normals(P,F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    if fn[:,2][(P[F].mean(1)[:,2]>.95*H)].sum()<0: F=F[:,::-1]; N=-N
    k=np.exp(-((V_.ravel()-.42)/.10)**2)[:,None]; d=np.where(V_.ravel()>.5,.62,1.)[:,None]; return put(Dish(),'star',P,F,N,np.array(col)*d*(1-k)+np.array(rim)*k)
def feather(R=1.1,sd=0,col=(1.,.72,.10),n=13):      # feather star: arms like plumes, curling in at the ends
    r=rnd(sd); V=[];F=[];UV=[];N=[]
    for i in range(n):
        a=i*TAU/n+r.uniform(-.15,.15); u=np.array([math.cos(a),math.sin(a),0]); s=np.array([-u[1],u[0],0]); L=R*r.uniform(.85,1.1); el=r.uniform(.15,.8); M=6; b=len(V); w=.24*R; p=np.array([0,0,.12*R]); 
        for j in range(M): t=j/(M-1); th=el+t*1.5; V+=[p-s*w,p+s*w]; nn=nrm(-u*math.sin(th)+np.array([0,0,1.])*math.cos(th)); N+=[nn,nn]; UV+=cell('feather',np.array([0,1]),np.array([1-t,1-t])).tolist(); p=p+(u*math.cos(th)+np.array([0,0,1.])*math.sin(th))*L/(M-1)
        for j in range(M-1): F+=[[b+2*j,b+2*j+1,b+2*j+3],[b+2*j,b+2*j+3,b+2*j+2]]
    return put(Dish(),'cut',V,F,np.array(N),col,UV)
def weed(s=1.2,sd=0,col=(.36,.72,.22)):
    o=Dish()
    for i in range(3): c=card(('sp1','sp2')[i%2],s,s*U(rnd(sd+i),.85,1.15),.1,4,sd+i,col); q=c['cut'][0]; M=rot_z(i*1.05+sd); put(o,'cut',q['P']@M.T,q['F'],q['N']@M.T*[1,1,1]+[0,0,.0],q['C'],q['UV'])
    return o
def blades(h=1.,sd=0,n=16,col=(.25,.62,.20),tip=(.66,.90,.34)):      # eelgrass: real flat blades
    r=rnd(sd); V=[];F=[];C=[];UV=[];N=[]
    for i in range(n):
        a=r.uniform(0,TAU); q=r.uniform(0,.34)*h; p=np.array([math.cos(a)*q,math.sin(a)*q,-.05]); L=h*r.uniform(.6,1.15); l=r.normal(0,.22,2); w=.045*h**.5; t0=r.uniform(-.7,.7); s=np.array([math.cos(t0),math.sin(t0),0]); b=len(V); M=5; ph=r.uniform()
        for j in range(M): t=j/(M-1); c=p+[l[0]*L*t*t,l[1]*L*t*t,L*t]; k=w*(1-.75*t**2); V+=[c-s*k,c+s*k]; N+=[[0,-.55,.84]]*2; C+=[np.array(mix(col,tip,np.array(t)))*(.5+.5*t)]*2; UV+=[[ph,t],[ph,t]]
        for j in range(M-1): F+=[[b+2*j,b+2*j+1,b+2*j+3],[b+2*j,b+2*j+3,b+2*j+2]]
    return put(Dish(),'tent',V,F,np.array(N),np.array(C),UV)
def star(R=.7,sd=0,col=(.98,.40,.14)):      # a sea star lying on the sand
    nu,nv=50,6; a=np.arange(nu)/nu*TAU; V=[]
    for b in a: k=.36+.64*(.5+.5*math.cos(b*5))**1.7; [V.append((math.cos(b+.0)*R*k*t,math.sin(b)*R*k*t,R*.20*(1-t**2.2)*(.55+.45*k)+.01)) for t in np.linspace(0,1,nv)]
    V=np.array(V); F=np.array([q for i in range(nu) for j in range(nv-1) for a_,b_ in [(i*nv+j,((i+1)%nu)*nv+j)] for q in([a_,a_+1,b_+1],[a_,b_+1,b_])]); N=smooth_normals(V,F); N=np.where(N[:,2:]<0,-N,N); rr=np.hypot(V[:,0],V[:,1])/R; return put(Dish(),'skin',V,F,N,np.array(col)*(.8+.3*np.cos(rr*26))[:,None])
def clam(W_=2.3):      # the giant clam: two fluted shells on a hinge, each round the hinge line (x axis), closed; the mantle between
    o={}
    for s,nm in((-1,'front'),(1,'back')):
        nu,nv=72,12; U_,V_=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv),indexing='ij'); fl=.5+.5*np.cos(U_*math.pi*4.5); R=W_*(1-.30*np.abs(U_)**2.4); z=V_**.85*R*(.95+.13*fl*V_); y=s*(.05+R*.58*np.sin(np.clip(V_,0,1)*math.pi*.93)**.8*(1-.16*(1-fl)))+s*.0; x=U_*W_*(.40+.62*np.sin(V_*1.9)**.9); P=np.stack([x,y,z],-1).reshape(-1,3); q,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij'); b=(q*nv+j).ravel(); F=np.vstack([np.c_[b,b+nv,b+nv+1],np.c_[b,b+nv+1,b+1]]); N=smooth_normals(P,F); N=np.where(N[:,1:2]*s<0,-N,N); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])[:,1].sum()*s; F=F if fn>0 else F[:,::-1]
        g=V_.ravel()[:,None]; C=(np.array([.80,.72,.58])*(.55+.5*g))*(.82+.18*np.cos(g*34)); n=len(P); X2=P-N*.11; e=[(i*nv+nv-1,(i+1)*nv+nv-1) for i in range(nu-1)]; E=np.array([t for a,c in e for t in([a,c,c+n],[a,c+n,a+n])]); E=E if s<0 else E[:,::-1]; o[nm]=put(Dish(),'skin',np.vstack([P,X2]),np.vstack([F,F[:,::-1]+n,E,E[:,::-1]]),np.vstack([N,-N]),np.vstack([C,np.tile([.96,.95,.90],(n,1))]))
        nu,nv=72,7; U_,V_=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv),indexing='ij'); fl=.5+.5*np.cos(U_*math.pi*4.5); R=W_*(1-.30*np.abs(U_)**2.4); z=R*(.95+.13*fl)*(.70+.30*V_)+.16*np.sin(V_*math.pi)+.03; y=s*(.06+R*.30*(1-V_)*.5+.20*V_*(1-.3*fl)+.10*np.sin(V_*3.1)); x=U_*W_*.985*(1-.02*V_); y=s*np.abs(y); P=np.stack([x,y,z],-1).reshape(-1,3); b=(np.arange(nu-1)[:,None]*nv+np.arange(nv-1)[None]).ravel(); F=np.vstack([np.c_[b,b+nv,b+nv+1],np.c_[b,b+nv+1,b+1]]); N=smooth_normals(P,F); N=np.where(N[:,2:]<0,-N,N); put(o[nm],'lip',np.vstack([P,P]),np.vstack([F,F[:,::-1]+len(P)]),np.vstack([N,N]),(1,1,1),np.tile(np.c_[U_.ravel()*.5+.5,V_.ravel()],(2,1)))
    return o
def jelly(R=2.,sd=0):      # a crown jelly: a scalloped glass bell, frilled arms, long threads
    o=Dish(); nu,nv=64,14; a=np.arange(nu+1)/nu*TAU; t=np.linspace(0,1,nv); A_,T_=np.meshgrid(a,t,indexing='ij'); sc=1+.035*np.cos(A_*16)*ss_(T_,.55,1.); r_=R*np.sin(T_*1.75)**.92*sc; z=R*.66*np.cos(T_*1.66)-.10*R*ss_(T_,.9,1.)+.05*R*np.cos(A_*16)*ss_(T_,.8,1.); P=np.stack([np.cos(A_)*r_,np.sin(A_)*r_,z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(nu),np.arange(nv-1),indexing='ij'); b=(i*nv+j).ravel(); F=np.vstack([np.c_[b,b+nv,b+nv+1],np.c_[b,b+nv+1,b+1]]); N=nrm(P*[1,1,1.6]+[0,0,.1]); put(o,'bell',P,F,N,(1,1,1),np.c_[A_.ravel()/TAU,T_.ravel()])
    r=rnd(sd)
    for k in range(8):      # frilled mouth arms
        a0=k*TAU/8; nu,nv=5,22; U_,V_=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv),indexing='ij'); w=R*.17*np.sin(np.clip(V_*.92+.08,0,1)*math.pi)**.6*(1-.3*V_); L=R*1.7; ru=.10*R*np.sin(V_*30+k)*np.abs(U_); rad=R*.20+.16*R*V_; c,s=math.cos(a0),math.sin(a0); P=np.stack([c*rad-s*(U_*w)+c*ru,s*rad+c*(U_*w)+s*ru,R*.22-V_*L],-1).reshape(-1,3); b=(np.arange(nu-1)[:,None]*nv+np.arange(nv-1)[None]).ravel(); F=np.vstack([np.c_[b,b+nv,b+nv+1],np.c_[b,b+nv+1,b+1]]); put(o,'arm_',P,F,smooth_normals(P,F),(1,1,1),np.c_[np.full(nu*nv,k/8),V_.ravel()])
    for k in range(32):      # threads from the rim
        a0=(k+.5)*TAU/32; L=R*r.uniform(1.3,2.5); M=14; P=[]; c,s=math.cos(a0),math.sin(a0); 
        for j in range(M): q=j/(M-1); P.append([c*R*.97*(1-.12*q),s*R*.97*(1-.12*q),-.16*R-q*L])
        t_=tube(np.array(P),R*.022*np.linspace(1.,.35,M),4); tt=np.clip((-.16*R-t_.V[:,2])/L,0,1); put(o,'arm_',t_.V,t_.F,smooth_normals(t_.V,t_.F),(1,1,1),np.c_[np.full(len(tt),(k*.618)%1),tt])
    return o
def ss_(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def urchin(R=.72,sd=0,n=120):      # black long-spined urchin: a round test bristling with tapered needles
    r=rnd(sd); p=revolve([(R*.42*math.sin(t),R*.40-R*.40*math.cos(t)*.9) for t in np.linspace(0,math.pi,9)],14); o=put(Dish(),'skin',p.V,p.F,smooth_normals(p.V,p.F),(.16,.06,.24)); V=[];F=[];C=[]
    for i in range(n):
        z=1-1.55*(i+.5)/n; a=i*2.39996; q=math.sqrt(max(0,1-z*z)); d=nrm(np.array([q*math.cos(a),q*math.sin(a),z])+r.normal(0,.07,3)); L=R*r.uniform(.75,1.25); c=np.array([0,0,R*.38])+d*R*.34; e=c+d*L
        if e[2]<.02: e[2]=.02
        t=tube(np.array([c,(c+e)/2,e]),[.045,.032,.008],5); b=len(V); V+=t.V.tolist(); F+=(t.F+b).tolist(); w=np.linalg.norm(t.V-c,axis=1)/L; C+=(np.array([.14,.05,.24])*(1-w[:,None])+np.array([.62,.36,.86])*w[:,None]).tolist()
    V=np.array(V); F=np.array(F); return put(o,'skin',V,F,smooth_normals(V,F),np.array(C))
