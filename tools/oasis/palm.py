"""the oasis plants, built from Eric's photos of the grove: California fan palms in their skirts of dead leaves, young palms, logs, fronds on the ground, hedgehog cactus, buckhorn cholla, rush. Local tiles, u = 0 the ground"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); from flora import *; from flora import _add
def putuv(o,m,V,F,C,UV,N=None):
    o.put(m,V,F,N,C); o[m][-1]['UV']=np.asarray(UV,float)
def rot_to(d,up):      # frame: columns = side, forward d, normal
    d=nrm(d); s=np.cross(d,up); s=nrm(s) if np.linalg.norm(s)>1e-3 else np.array([1.,0,0]); return s,d,np.cross(s,d)
SHAG=((1.0,.98,.86),(.84,.84,.78),(.74,.82,.88),(1.12,1.08,.94),(.60,.56,.52))
STRAW=((.70,.52,.31),(.60,.36,.19),(.52,.42,.32),(.80,.66,.44),(.44,.27,.17))
GREEN=((.17,.32,.13),(.33,.50,.19))
def fan(o,c,d,n,R,sd,segs=34,arc=2.05,droop=.25,split=.56,cols=GREEN,m='frond',cup=.12,both=False,st=(0,.30,.56,.80,1.),fold=.030,back=.35):
    """one fan leaf: pleats fused to a little past the middle, then free tips that taper and hang. c: where the stem meets it, d: which way it points, n: its upper face"""
    r=rnd(sd); s,d,n=rot_to(d,n); V=[];C=[];F=[]; K=len(st); g=U(r,.88,1.10)
    for i in range(segs):
        f=(i+.5)/segs*2-1; a=f*arc; da=arc/segs; L=R*(1-.30*abs(f)**2.2)*U(r,.93,1.04); hang=droop*U(r,.6,1.5); tw=U(r,-.035,.035); q=U(r,.85,1.12)*g; b=len(V)
        for t in st:
            free=max(0,(t-split)/(1-split)); w=da*(1-.92*free**1.15)*1.0; a2=a+tw*free
            for e,h in ((-1,0),(0,1),(1,0)):
                aa=a2+e*w; rr=L*t; p=s*math.sin(aa)*rr+d*math.cos(aa)*rr; z=cup*R*(abs(f)**1.6)*t*t+h*fold*R*(.35+t)*(1-.7*free)-hang*R*(t**2.2)*.55-hang*R*free**2*.55; p=p+n*z
                if n[2]>.2: p=p+np.array([0,0,-1.])*hang*R*free**2*.35
                V.append(np.asarray(c)+p); C.append(np.array(mix(cols[0],cols[1],.25+.55*t+.2*h))*q*(1-.10*(h==0)))
        for j in range(K-1):
            for k in(0,1): a0=b+j*3+k; F+=[[a0,a0+1,a0+4],[a0,a0+4,a0+3]]
    V=np.array(V); F=np.array(F); C=np.array(C); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]).sum(0)
    if fn@n<0: F=F[:,::-1]
    N=smooth_normals(V,F); o.put(m,V,F,N,C)
    if both: o.put(m,V-n*.045,F[:,::-1],-N,C*np.array([.92,.98,.80]))
    return o
def petiole(o,P,r0,r1,cols=((.42,.50,.17),(.55,.60,.24)),teeth=True,sd=0,m='stem'):
    P=np.asarray(P,float); n=len(P); s=tube(P,np.linspace(r0,r1,n),7,lambda a:1-.32*np.clip(np.sin(a),0,1)); t=np.repeat(np.linspace(0,1,n),7); C=np.ones((len(s.V),3))*cols[1]; C[:len(t)]=mix(cols[0],cols[1],t)[:len(C)] if len(C)>=len(t) else C[:len(t)]; o.put(m,s.V,s.F,None,C)
    if teeth:
        T=nrm(np.gradient(P,axis=0)); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); k=int(L/.28); z=(np.arange(k)+.5)/k*(n-1); i=np.minimum(z.astype(int),n-2); f=(z-i)[:,None]; q=P[i]*(1-f)+P[i+1]*f; t=T[i]; sd_=nrm(np.cross(t,[0,0,1.])+1e-6)
        for g in(-1,1): V,F,N,C=spikes(q+sd_*g*r0*.75,sd_*g+t*.5,.14,.030,(.62,.52,.22),(.36,.22,.12),3); o.put('horn',V,F,N,C)
def ribbons(o,c,out,L,w,k,sd,col,m='shag',spread=.5,nst=4,off=0.):
    """a dead fan, folded shut and hanging: strips from one point, straight down, frayed at the ends, each wearing its own streak of the thatch photograph"""
    r=rnd(sd); out=nrm(np.asarray(out,float)); s=nrm(np.array([-out[1],out[0],0])); V=[];F=[];C=[];UV=[]; c=np.asarray(c,float); col=np.array(col)
    for i in range(k):
        f=(i+.5)/k*2-1; l=L*U(r,.70,1.10)*(1-.16*abs(f)); a=f*spread*U(r,.7,1.2); b=len(V); q=col*U(r,.62,1.25); o0=U(r,-.08,.14); tw=U(r,-.5,.5); u0=U(r,0,8); v0=U(r,0,8)
        for j in range(nst):
            t=j/(nst-1); x=math.sin(a)*l*(t**.75)*.62; z=-l*t*math.cos(a*.6); y=max(.03,o0*t+off*min(1,t*2)+.12*math.sin(min(1,t*1.6)*math.pi)*(1-t*.5))+U(r,-.03,.03)*t; ww=w*(.45+.75*min(1,t*3))*(1-t**3*.88); p=c+s*x+out*y+np.array([0,0,z]); e=s*math.cos(tw*t)+out*math.sin(tw*t); V+=[p-e*ww/2,p+e*ww/2]; g=q*(1.10-.28*t if j else .55); C+=[g,g*.86]; UV+=[[u0-ww/7,v0-t*l/6.4],[u0+ww/7,v0-t*l/6.4]]
            if j: F+=[[b+2*j-2,b+2*j-1,b+2*j+1],[b+2*j-2,b+2*j+1,b+2*j]]
    V=np.array(V); F=np.array(F); N=nrm(np.repeat(out[None],len(V),0)+[0,0,.25]); putuv(o,m,V,F,np.array(C),np.array(UV),N)
def skirt(o,ax,z0,z1,R,sd,lod=1,flare=.25,open_=1.):
    """the thatch: years of dead leaves lying over one another like shingles. ax(z) -> middle, R the thickness"""
    r=rnd(sd); H=z1-z0; K=56 if lod==1 else 22; M=max(6,int(H*(4.2 if lod==1 else 1.3))); th=np.linspace(0,TAU,K+1); z=np.linspace(0,1,M); ly=1.9; ph=r.uniform(0,TAU,8); V=[];UV=[];C=[]
    def rad(a,u):
        t=(u-z0)/H; prof=1+flare*(1-t)**3-.42*np.clip((t-.86)/.14,0,1)**1.3; jag=.5*math.sin(3*a+ph[0])+.35*math.sin(7*a+ph[1]+u*.4); q=((u+jag*.6)/ly)%1.; return R*prof*(1+.080*math.sin(2*a+ph[3]+u*.21)+.05*math.sin(5*a+ph[4]-u*.35))*(1.0-.075*q+.012*math.sin(19*a+u*2.1+ph[5])),q
    for t in z:
        u=z0+H*t; c=ax(u)
        for a in th: rr,q=rad(a,u); V.append([c[0]+rr*math.cos(a),c[1]+rr*math.sin(a),u]); UV.append([a/TAU*max(1,round(TAU*R/5.2))+ph[6],u/6.4]); g=(.82+.34*(1-q)**1.5)*(1+.10*math.sin(4*a+ph[7]+u*.3)); w=.5+.5*math.sin(a*2+u*.23+ph[5]); C.append(np.array(mix((1.02,1.02,.88),(.88,.96,1.0),w))*g*(.70+.30*min(1,(u-z0)/1.6+.35)))
    n=K+1; F=[]
    for j in range(M-1):
        for i in range(K): a,b=j*n+i,j*n+i+1; F+=[[a,b,b+n],[a,b+n,a+n]]
    V=np.array(V); F=np.array(F); N=smooth_normals(V,F); putuv(o,'thatch',V,F,np.array(C),np.array(UV),N)
    for u,dn in((z0,1),(z1,0)):      # shut below and above
        i0=0 if dn else (M-1)*n; c=ax(u); q=np.r_[V[i0:i0+K],[[c[0],c[1],u+(.25 if not dn else .15)]]]; f=np.array([[i,(i+1)%K,K] for i in range(K)]); f=f[:,::-1] if dn else f; o.put('dark',q,f,None,(.27,.18,.12))
    # leaves standing off it: the shaggy edge, each one hung from the real surface
    if z0>.5:      # a fringe round the bottom
        for i in range(int(R*14) if lod==1 else 10): a=i*GA; c=ax(z0); d=np.array([math.cos(a),math.sin(a),0]); ribbons(o,np.array([c[0],c[1],z0+U(r,.3,1.1)])+d*(rad(a,z0+.2)[0]*U(r,.80,1.0)),d,U(r,1.3,2.1),.2 if lod==1 else .4,6 if lod==1 else 3,sd*77+i,np.array(SHAG[int(r.integers(5))])*U(r,.75,1.),spread=.4,nst=4 if lod==1 else 3)
    cnt=int(H*R*(7.0 if lod==1 else 1.3)*open_)
    for i in range(cnt):
        u=z0+H*(i+r.uniform())/cnt; a=i*GA+U(r,-.4,.4); c=ax(u); d=np.array([math.cos(a),math.sin(a),0]); rr=rad(a,u)[0]; L=min(U(r,2.0,3.4),max(.7,u-z0+.55)); k=max(rad(a,max(z0,u-L*f))[0] for f in(.3,.6,.9))-rr; k0=.80+.34*np.sin(a*2+u*.23+ph[5])
        ribbons(o,np.array([c[0],c[1],u])+d*(rr+.02),nrm(d+[0,0,-.0]),L,U(r,.13,.21) if lod==1 else .30,int(U(r,6,10)) if lod==1 else 4,sd*31+i,np.array(SHAG[int(r.integers(5))])*U(r,.85,1.15),spread=U(r,.22,.5),nst=4 if lod==1 else 3,off=max(0,k)+.05)
def crown(o,c,R,sd,n=20,segs=30,lod=1,dead=12,plen=2.6,open_=1.):
    """the living head: long toothed stems and fans, the oldest yellowing; under them last year's, hung down on bare stems and folded shut"""
    r=rnd(sd); c=np.asarray(c,float); st=(0,.30,.56,.80,1.) if lod==1 else (0,.5,1.)
    for i in range(n):
        k=(i+.5)/n; a=i*GA+U(r,-.2,.2); e=1.42-1.75*k**1.15+U(r,-.1,.1); L=plen*U(r,.85,1.2)*(.75+.5*k); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); p1=c+d*L*.55; p2=c+d*L-np.array([0,0,.12*L*k]); P=spl([c+d*.3,p1,p2],7 if lod==1 else 4); petiole(o,P,.13,.07,teeth=lod==1,sd=sd+i); T=nrm(P[-1]-P[-2]); up=nrm(np.array([0,0,1.])-T*T[2]+1e-5); up=nrm(up+np.cross(T,up)*U(r,-.5,.5)); old=k>.82
        fan(o,p2,nrm(T+[0,0,-.18-.25*k]),up,R*U(r,.88,1.08),sd*17+i,segs if lod==1 else 13,U(r,1.75,2.1),.18+.35*k,U(r,.5,.62),(((.45,.44,.13),(.72,.62,.22)) if old else ((.15,.29,.12),(.30+.10*r.uniform(),.48,.19))),st=st)
    for i in range(dead):
        a=i*GA+.7; d=np.array([math.cos(a),math.sin(a),0]); L=plen*U(r,.8,1.25); rr=U(r,.9,1.35); p=spl([c+d*.45,c+d*(rr+.25)+[0,0,.10],c+d*(rr+.35)-[0,0,L*.6],c+d*(rr+.15)-[0,0,L]],9 if lod==1 else 5); petiole(o,p,.12,.07,((.34,.20,.12),(.50,.32,.18)),lod==1,sd+i); 
        for g in range(2 if lod==1 else 1): ribbons(o,p[-1]+[0,0,.1],d,U(r,2.6,3.6),.22 if lod==1 else .42,15 if lod==1 else 6,sd*7+i+g*50,np.array(((1.25,1.28,1.05),(1.05,1.05,.88))[g])*U(r,.9,1.1),spread=.62,nst=5 if lod==1 else 3)
def palm(H=24.,R=2.9,z0=0.,sd=0,lod=1,lean=(0,0),R1=None,crownR=2.9,nl=20,dead=12,top=True):
    """a whole palm: z0 = where the skirt begins (0: to the ground), H = the heart of the crown"""
    o=Dish(); r=rnd(sd); L=np.array(lean,float); ax=lambda u:np.array([L[0]*(u/H)**1.4*H*.1+.12*math.sin(u*.3+sd),L[1]*(u/H)**1.4*H*.1]); z=np.linspace(-.6,H,max(6,int(H*(1.6 if lod==1 else .5)))); P=np.array([[*ax(max(0,u)),u] for u in z]); rad=.86-.16*np.clip(z/H,0,1)+.55*np.exp(-np.clip(z,0,None)/.8)
    s=tube(P,rad,18 if lod==1 else 8); a=np.arctan2(s.V[:,1]-np.interp(s.V[:,2],z,P[:,1]),s.V[:,0]-np.interp(s.V[:,2],z,P[:,0])); putuv(o,'trunk',s.V,s.F,mix((.36,.22,.15),(.56,.40,.29),np.clip(.5+.6*nz(s.V*[1,1,.4],sd,1.2),0,1)),np.c_[a/TAU*2,s.V[:,2]/4.])
    zt=H-1.2 if top else H; skirt(o,ax,z0+.03,zt,R,sd+5,lod,.22 if z0<.5 else .02); c=np.array([*ax(H),H])
    if top: crown(o,c,crownR,sd+9,nl,30,lod,dead,crownR*.85)
    return o
def young(H=4.,sd=0,n=9,R=2.2,lod=1):
    """a young one, all leaf: fans on arching toothed stems from a short brown boot (his photo in the stream)"""
    o=Dish(); r=rnd(sd); s=tube([[0,0,-.4],[0,0,.25],[0,0,.65]],[.42,.44,.28],10); o.put('straw',s.V,s.F,None,(.50,.28,.15))
    for i in range(n):
        k=(i+.5)/n; a=i*GA+U(r,-.25,.25)+sd; e=1.45-1.05*k; L=H*U(r,.55,.80)*(1-.10*k); d=np.array([math.cos(a),math.sin(a),0]); P=spl([[0,0,.3],d*L*.28*math.cos(e*.8)+[0,0,L*.52],d*L*math.cos(e)+[0,0,L*math.sin(e)*.98+.2]],9); petiole(o,P,.115,.055,((.50,.52,.16),(.40,.55,.17)),True,sd+i); T=nrm(P[-1]-P[-2]); up=nrm(np.array([0,0,1.])-T*T[2]+d*-.4*(k<.3)); up=nrm(up+np.cross(T,up)*U(r,-.8,.8)); new=i<2
        fan(o,P[-1],nrm(T+[0,0,-.12]),up,R*U(r,.85,1.1)*(1.1 if new else 1),sd*13+i,34,U(r,1.6,2.05),.10+.35*k,U(r,.5,.62),((.26,.48,.10),(.48,.72,.16)) if new else ((.12,.27,.10),(.27,.47,.17)))
    for i in range(4): a=i*GA+2.; d=np.array([math.cos(a),math.sin(a),0]); ribbons(o,d*.35+[0,0,.55],d,1.0,.20,5,sd+i*3,(1.,.98,.86),spread=.9)
    return o
def shelf(c0,c1,u,dr,sd,root):
    """a big fan leaf he stands on, stretched out level over the path from a palm behind. root: the palm's heart"""
    o=Dish(); L=c1-c0+1; xm=(c0+c1+1)/2; hub=np.array([xm-dr*L*.06,1.55,u-.02]); fan(o,hub,np.array([dr*.10,-1.,0]),np.array([0,0,1.]),L*.56,sd,44,1.95,.055,.66,((.17,.36,.12),(.34,.55,.18)),'frondp',.0,True,(0,.25,.5,.72,.88,1.),.012)
    root=np.asarray(root,float); P=spl([root,(root*.45+hub*.55)+[0,0,.55],hub+[0,.35,.02],hub-[0,.5,.04]],14); petiole(o,P,.20,.12,((.42,.50,.17),(.50,.62,.22)),True,sd); return o
def log(L,R,sd):
    """a palm trunk on the ground: long rings, torn ends of root thread, a few leaf boots left on. along x from 0"""
    o=Dish(); r=rnd(sd); n=int(L*3); t=np.linspace(0,1,n); P=np.c_[t*L,.10*np.sin(t*5+sd),R+0*t]; s=tube(P,R*(1.0-.06*t+.03*np.sin(t*17+sd)),22,lambda a:1+.02*np.sin(a*3+1)); a=np.arctan2(s.V[:,2]-R,s.V[:,1]); C=mix((.40,.25,.16),(.66,.50,.38),np.clip(.5+.7*nz(s.V*[.5,1,1],sd,1.6),0,1)); C=np.where((s.V[:,2:3]<R*.5),C*.6,C); putuv(o,'trunk',s.V,s.F,C,np.c_[a/TAU*2,s.V[:,0]/4.])
    for e,x in((-1,.0),(1,L)):
        for i in range(70): b=U(r,0,TAU); q=R*math.sqrt(r.uniform())*.95; p=np.array([x-e*.05,q*math.cos(b),R+q*math.sin(b)]); V,F,N,Cc=spikes([p],[[e,r.normal(0,.25),r.normal(0,.25)]],U(r,.18,.5),.05,(.40,.24,.14),(.68,.48,.30),3); o.put('straw',V,F,N,Cc)
    for i in range(9): b=U(r,-.2,math.pi*.75); x=U(r,.6,L-.6); d=np.array([.5,math.cos(b),math.sin(b)]); 
    return o
def litter(o,x,d,z,sd,L=3.2):
    """a dead leaf lying where it fell: a long red-brown stem and its straw fan, spread and curled"""
    r=rnd(sd); a=U(r,0,TAU); D=np.array([math.cos(a),math.sin(a),0]); p=np.array([x,d,z+.10]); P=spl([p,p+D*L*.5+[0,0,.16],p+D*L+[0,0,.06]],6); petiole(o,P,.12,.06,((.40,.17,.12),(.58,.36,.22)),False,sd); fan(o,P[-1],D,np.array([U(r,-.2,.2),U(r,-.2,.2),1.]),U(r,1.5,2.3),sd+1,18,1.2,-.03,.35,((.60,.44,.26),(.84,.68,.44)),'straw',.05,st=(0,.35,.7,1.))
def hedgehog(n=13,s=1.,sd=0):
    """Engelmann's hedgehog, a crowded clump of ribbed stems bristling with straw-gold spines (his photo)"""
    o=Dish(); r=rnd(sd)
    for i in range(n):
        q=math.sqrt((i+.3)/n)*1.75*s; a=i*GA; h=U(r,1.7,2.7)*s*(1.12-.35*q/(1.75*s)); b=barrel(h,.46*s,sd*50+i,1 if i<n*.35 else 2,0,False)
        for m,l in b.items():
            for z in l:
                if m=='spine': z['C']=mix((.72,.42,.18),(.96,.80,.52),np.clip(.35+z['C'][:,0]-.45+r.uniform(-.1,.1,len(z['C'])),0,1))
                elif m=='cact': z['C']=z['C']*[.92,.95,.86]
        t=q/(1.75*s)*.42; d=np.array([math.cos(a),math.sin(a),0]); o.add(b,rot_z(a)@rot_y(t),(d*q)-[0,0,.15])
    return o
def buckhorn(H=7.,sd=0):
    """buckhorn cholla: slender green joints, forked and reaching up, gold spines lit from behind (his photo)"""
    o=Dish(); r=rnd(sd); s=H/7
    def go(p,d,lv,L):
        b=p+nrm(d)*L; joint(o,p,b,(.30-.035*lv)*s,int(r.integers(1e6)),.55,.35 if lv==0 else 0)
        if lv>=3: return
        for k in range((2,2,2)[lv]+(r.uniform()<.35)): go(b-nrm(d)*.12*s,nrm(nrm(d)*.9+r.normal(0,.42,3)*[1,.8,.5]+[0,0,.55]),lv+1,L*U(r,.72,.95))
    for k in range(6): a=k*GA; go(np.array([math.cos(a)*.35*s,math.sin(a)*.3*s,-.2]),np.array([math.cos(a)*.55,math.sin(a)*.45,1.]),0,U(r,1.7,2.5)*s)
    for l in o.get('cact',[]): l['C']=mix(l['C'],(.42,.50,.27),.55)
    return o
def rush(H=2.4,sd=0,n=34,cols=((.20,.34,.10),(.45,.60,.20))): return grass(H,sd,n,cols,.40)
def cotton(o,P,sd,cols=((.86,.68,.18),(.74,.42,.14),(.62,.60,.20))):      # yellow leaves, dropped everywhere
    r=rnd(sd)
    for p in P:
        a=U(r,0,TAU); L=U(r,.28,.46); d=np.array([math.cos(a),math.sin(a),0]); s=np.array([-d[1],d[0],0]); c=np.array(cols[int(r.integers(3))])*U(r,.85,1.15); th=np.linspace(0,TAU,9)[:-1]; q=np.array([p+d*L*.5*(math.cos(t)*1.05+.18*(abs(t-math.pi)>2.6))+s*L*.42*math.sin(t)*(1+.12*math.cos(t))+[0,0,.05+.07*abs(math.sin(t))*U(r,.4,1.2)] for t in th]+[np.asarray(p)+[0,0,.035]]); o.put('straw',q,[[i,(i+1)%8,8] for i in range(8)],np.tile([0,0,1.],(9,1)),c)
def pupfish(sd=0):
    """a desert pupfish, short and deep, silver-blue with dark bars. nose to +x"""
    o=Dish(); x=np.linspace(0,1,15); h=.34*np.sin(np.clip(x*1.04,0,1)**.62*math.pi)**.75*np.where(x>.78,1-(x-.78)*1.6,1)+.015; w=h*.52; K=14; th=np.arange(K)/K*TAU; V=[];C=[]
    for i in range(15):
        for a in th: V.append([.62-x[i]*1.15,w[i]*math.cos(a),h[i]*math.sin(a)]); up=math.sin(a); bar=.5+.5*math.sin(x[i]*30); C.append(np.array(mix((.72,.76,.74),(.34,.50,.62),np.clip(.5+up*.8,0,1)))*(1-.35*bar*(x[i]>.25)*(up>-.5)))
    V+=[[.63,0,0],[-.54,0,0]]; C+=[[.5,.55,.6]]*2; F=[]
    for i in range(14):
        for k in range(K): a,b=i*K+k,i*K+(k+1)%K; F+=[[a,a+K,b+K],[a,b+K,b]]
    n=len(V)-2
    for k in range(K): F+=[[n,k,(k+1)%K],[n+1,14*K+(k+1)%K,14*K+k]]
    V=np.array(V); F=np.array(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); bad=(fn*(V[F].mean(1)*[0,1,1])).sum(1)<0; F[bad]=F[bad][:,::-1]; o.put('fish',V,F,None,np.array(C))
    def fin(Q,c):
        Q=np.array(Q,float); o.put('fish',np.r_[Q,Q],[[0,i,i+1] for i in range(1,len(Q)-1)]+[[len(Q),len(Q)+i+1,len(Q)+i] for i in range(1,len(Q)-1)],np.r_[np.tile([0,-1.,0],(len(Q),1)),np.tile([0,1.,0],(len(Q),1))],c)
    fin([[-.48,0,0],[-.52,0,.07],[-.80,0,.25],[-.86,0,.10],[-.86,0,-.10],[-.80,0,-.25],[-.52,0,-.07]],(.85,.72,.36)); fin([[.02,0,.28],[-.10,0,.50],[-.32,0,.46],[-.40,0,.17]],(.62,.66,.56)); fin([[-.10,0,-.27],[-.22,0,-.45],[-.36,0,-.36],[-.38,0,-.16]],(.82,.70,.36))
    for g in(-1,1): e=solid(lambda p:ell(p,(.44,g*.105,.06),(.052,.03,.052)),(.36,g*.1-.06,-.02),(.52,g*.1+.06,.14),.02,60); o.put('fish',e[0],e[2],e[1],(.03,.03,.04))
    return o
