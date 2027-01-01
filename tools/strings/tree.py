"""THE GROVE (v1287, Eric: "Improve the quality of the string lights level"). Real trees, grown in the round, wrapped in cord and thousands of little bulbs; each bulb's light is traced onto the bark round it.
Tiles: x along, d away, u up (u = -row). python3.13 tree.py [n] -> work/sl/t<n>.pkl"""
import sys,json,math,pickle,os,numpy as np
sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import smooth_noise
from scipy.ndimage import map_coordinates as MC
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import bpy
O='/home/claude/work/sl/'; PA=json.load(open('/home/claude/super-fungo/tools/strings/params0.json')); TAU=2*math.pi
nr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def spl(P,n):
    from scipy.interpolate import make_interp_spline as MS
    P=np.array(P,float); k=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1),1e-3))]; return MS(k,P,min(3,len(P)-1))(np.linspace(0,k[-1],n))
class Tree:
    def __init__(s,T,idx,kind): s.T=T; s.i=idx; s.kind=kind; s.r=np.random.default_rng(100+idx); s.L=[]; s.drip=[]      # limbs: (curve n x 4 (x,d,u,radius), wrap pitch, class)
    U=lambda s,a,b:s.r.uniform(a,b)
    def limb(s,P,n=24,pitch=.5,cls='limb',grow=0): c=spl(P,n); c[:,3]=np.maximum(c[:,3],.085); s.L.append((c,pitch,cls)); return s.L[-1][0]
def grow(T,idx,kind,dz=0.):
    s=Tree(T,idx,kind); U=s.U; x=T['x']+.5; R=T['r']*(.92 if kind!='giant' else .86); big=kind=='giant'; rows=[b[0] for b in T['br']]; hi=-min(rows); top=hi+(8.5 if not big else 7.); base=-T['base']+(7 if not big else 0); lo=-max(rows); base=min(base,lo-15); dt=dz+R+.62      # the trunk stands behind his path
    ph=s.r.uniform(0,TAU,6); wob=lambda u:(.62*R*math.sin(u*.17+ph[0])+.22*R*math.sin(u*.43+ph[1]),.10*R*math.sin(u*.23+ph[2]))
    us=np.linspace(base,top,46 if not big else 70); tr=[]
    for u in us: a,b=wob(u); k=(u-base)/(top-base); tr.append([x+a,dt+b,u,R*(1.08-.38*k**1.3+.55*math.exp(-(u-base)/2.6))])
    tr=np.array(tr); s.trunk=tr; s.L.append((tr,.43 if not big else .58,'trunk')); at=lambda u:np.array([np.interp(u,tr[:,2],tr[:,j]) for j in range(4)])
    # twisting buttresses up the trunk, so that it is not a pipe
    for k in range(4 if not big else 7):
        a0=ph[k%6]+k*1.9; tw=U(-.16,.16); P=[]
        for u in np.linspace(base-.5,top-1,18): c=at(u); a=a0+tw*(u-base); P.append([c[0]+math.cos(a)*c[3]*.72,c[1]+math.sin(a)*c[3]*.60,u,c[3]*.42])
        s.limb(P,40,0,'rib')
    # roots: spread, and trail off into the dark
    for k in range(9 if not big else 13):
        a=k/(9 if not big else 13)*TAU+U(-.2,.2); L=U(3.2,5.6)*(1 if not big else 1.5); c=at(base+.8); q=np.array([math.cos(a),math.sin(a)*.8]); P=[[c[0]+q[0]*R*.4,c[1]+q[1]*R*.4,base+2.2,R*.42],[c[0]+q[0]*R*1.15,c[1]+q[1]*R*1.1,base+.2,R*.34],[c[0]+q[0]*(R+L*.42),c[1]+q[1]*(R+L*.35),base-1.0-U(0,.8),R*.20],[c[0]+q[0]*(R+L*.62)+U(-.5,.5),c[1]+q[1]*(R+L*.5),base-L*.55-1.5,R*.11],[c[0]+q[0]*(R+L*.6)+U(-.9,.9),c[1]+q[1]*(R+L*.55),base-L-2.4,.05]]; s.limb(P,22,.62,'root')
    # the limbs he walks: one long level piece on his path, held by arms that grow out of the trunk
    for bi,(row,x0,x1) in enumerate(T['br']):
        u=-float(row); a,b=x0+.05,x1+.95; c=at(u-.4); n=int((b-a)*2.2); X=np.linspace(a,b,n); rw=.50 if not big else .60; P=[]; cx=min(max(c[0],a+.6),b-.6)
        for X_ in X:
            far=abs(X_-cx)/max(b-cx,cx-a); rr=rw*(1-.58*min(1,far)**1.6); P.append([X_,dz+.06*math.sin(X_*.8+ph[3]+bi),u-rr+.015,rr])
        # upturned tips, past the end of what he can stand on
        for side,e in((-1,P[0]),(1,P[-1])):
            if (side<0 and a>cx-1.5) or (side>0 and b<cx+1.5): continue
            tip=[[e[0]+side*.5,e[1]+.1,e[2]+.02,e[3]*.95],[e[0]+side*1.1,dz+.5,u-.10,e[3]*.72],[e[0]+side*1.9,dz+1.0,u+.5,e[3]*.5],[e[0]+side*2.5,dz+1.3,u+1.5,.07]]; s.limb([e]+tip,16,.34,'tip')
            s.limb([[e[0]-side*.5,e[1],u-e[3],e[3]*.7],[e[0]+side*.6,dz+.7,u-.5,.15],[e[0]+side*1.6,dz+1.5,u-.9,.09],[e[0]+side*2.3,dz+1.9,u-.6,.05]],12,.34,'tip')
        s.L.append((np.array(P),.36,'walk'))
        for side in(-1,1):
            e=a if side<0 else b; L=abs(e-cx)
            if L<2.2: continue
            dr=U(2.5,5.0)*(1 if not big else 1.4); g=at(u-dr); r0=g[3]*U(.8,1.05); j=min(L*.66,U(2.3,4.4)*(1 if not big else 1.35)); Q=[[g[0]+side*r0*.25,g[1]-r0*.15,g[2]-.6,r0*.50],[g[0]+side*(r0*.95),g[1]-r0*.45,u-dr*.58,r0*.40],[cx+side*(j*.72),dz+.45,u-.95,rw*1.02],[cx+side*j,dz+.10,u-rw*.98,rw*.82],[cx+side*min(L*.95,j+1.4),dz+.02,u-rw*.86,rw*.60]]; s.limb(Q,26,.42,'arm')
        for k in range(2 if not big else 3):      # twigs standing up behind his path
            X_=U(a+1,b-1); q=np.interp(X_,X,[p[3] for p in P]); w=U(1.4,2.8); sd=s.r.choice([-1,1]); s.limb([[X_,dz+.1,u-q,q*.6],[X_+sd*.25,dz+.75,u+.25,.13],[X_+sd*.6,dz+1.3,u+w*.6,.09],[X_+sd*1.3,dz+1.5,u+w,.045]],14,.32,'twig')
    # big bare limbs going back into the dark
    for k in range(5 if not big else 12):
        u=U(lo-6,hi+3) if not big else -rows[0]-4+(k+.5)/12*(hi+6+rows[0]); g=at(u); a=U(.25,math.pi-.25); L=U(4.,7.5)*(1 if not big else 1.35); q=np.array([math.cos(a),math.sin(a)*.8]); r0=g[3]*.38; P=[[g[0],g[1],u,r0],[g[0]+q[0]*(g[3]+.6),g[1]+q[1]*(g[3]+.6),u+.9,r0*.8],[g[0]+q[0]*L*.6,g[1]+q[1]*L*.6,u+2.2+U(-.4,.6),r0*.5],[g[0]+q[0]*L,g[1]+q[1]*L,u+2.8+U(-.8,1.5),.06]]; c=s.limb(P,20,.46,'back')
        for w in(.55,.75,.92): hang(s,c,w,U(3.,7.))
    # the crown: limbs that rise, lean out and let go of long hanging strings
    c0=at(top-.6); M=11 if not big else 16
    for k in range(M):
        a=k/M*TAU+U(-.18,.18); L=U(4.6,7.4)*(1 if not big else 1.45); q=np.array([math.cos(a),math.sin(a)]); q[1]=q[1]*.85+.28; H=U(2.6,4.4); r0=c0[3]*.46; P=[[c0[0],c0[1],top-1.6,r0*1.2],[c0[0]+q[0]*.9,c0[1]+q[1]*.9,top+H*.45,r0],[c0[0]+q[0]*L*.55,c0[1]+q[1]*L*.5,top+H,r0*.52],[c0[0]+q[0]*L*.88,c0[1]+q[1]*L*.8,top+H*.82,r0*.26],[c0[0]+q[0]*L*1.04,c0[1]+q[1]*L*.95,top+H*.30,.05]]; c=s.limb(P,24,.40,'crown')
        if c[-1][1]<dz+.9 and c[12][1]<dz+1.0: continue
        for w in np.linspace(.34,1,8 if not big else 11): hang(s,c,min(.999,w+U(-.03,.03)),U(5.5,13.5)*(1 if not big else 1.1))
    s.dz=dz; return s
def hang(s,c,w,L):
    f=w*(len(c)-1); i=min(int(f),len(c)-2); p=c[i]*(1-(f-i))+c[i+1]*(f-i)
    if p[1]<s_dz(s)+1.25: return
    s.drip.append([p[0]+s.U(-.12,.12),p[1]+s.U(-.1,.1),p[2]-p[3],L])
s_dz=lambda s:getattr(s,'dz0',0.)
def solid(s,st):
    A=np.vstack([l[0] for l in s.L]); lo=(A[:,:3]-A[:,3:4]).min(0)-.5; hi=(A[:,:3]+A[:,3:4]).max(0)+.5; n=np.ceil((hi-lo)/st).astype(int)+1; D=np.full(n,3.,np.float32); ax=[lo[j]+np.arange(n[j])*st for j in range(3)]
    for c,pitch,cls in s.L:
        k=.28 if cls in('trunk','rib','arm','root') else .12
        for p,q in zip(c[:-1],c[1:]):
            m=max(p[3],q[3],.03)+.55; a=np.maximum(0,np.floor((np.minimum(p[:3],q[:3])-m-lo)/st).astype(int)); b=np.minimum(n,np.ceil((np.maximum(p[:3],q[:3])+m-lo)/st).astype(int)+1); g=np.stack(np.meshgrid(*[ax[j][a[j]:b[j]] for j in range(3)],indexing='ij'),-1); v=q[:3]-p[:3]; t=np.clip(((g-p[:3])@v)/max(v@v,1e-9),0,1); d=np.linalg.norm(g-p[:3]-t[...,None]*v,axis=-1)-(p[3]+(q[3]-p[3])*t); sl=tuple(slice(a[j],b[j]) for j in range(3)); e=D[sl]; h=np.clip(.5+.5*(e-d)/k,0,1); D[sl]=e+(d-e)*h-k*h*(1-h)
    # bark: long plates and furrows, deep on the trunk, none to speak of on the twigs; flat where he walks
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); near=np.abs(D)<st*3; P=G[near]; f=smooth_noise(P*np.array([2.4,2.4,.55]),s.i+3,1.)+.5*smooth_noise(P*np.array([5.5,5.5,1.3]),s.i+9,1.); w=np.ones(len(P))*.085
    for c,pitch,cls in s.L:
        if cls=='walk': u=c[:,2]+c[:,3]; uu=np.interp(P[:,0],c[:,0],u); w*=1-np.exp(-((P[:,2]-uu)/.25)**2)*((P[:,0]>c[0,0]-.3)&(P[:,0]<c[-1,0]+.3)&(np.abs(P[:,1]-s.dz)<.7))*.95
    D[near]+=(np.abs(f)*1.1-.25)*w; return D,lo,st
def build(s,st,tris):
    D,lo,st=solid(s,st); V,F,_,_=marching_cubes(D,0,spacing=(st,)*3); V=V+lo; F=F[:,::-1]
    me=bpy.data.meshes.new('s'); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(F)); m.use_collapse_triangulate=True; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',P); P=P.reshape(-1,3); T=np.zeros(len(e.polygons)*3,int); e.polygons.foreach_get('vertices',T); T=T.reshape(-1,3); bpy.data.objects.remove(o)
    sam=lambda p:MC(D,((p-lo)/st).T,order=1,mode='nearest')
    def nor(p,h=.07): return nr(np.stack([sam(p+np.eye(3)[j]*h)-sam(p-np.eye(3)[j]*h) for j in range(3)],-1))
    N=nor(P); fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); 
    if (fn*N[T].mean(1)).sum()<0: T=T[:,::-1]
    # the cord and its bulbs, wound on
    cords=[]; B=[]; r=s.r
    for c,pitch,cls in s.L:
        if not pitch: continue
        k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c[:,:3],axis=0),axis=1))]; L=k[-1]; start=.3 if cls in('trunk','root') else .5
        if cls=='arm': start=1.0
        turns=L/pitch; rm=c[:,3].mean(); m=int(max(12,turns*TAU*max(rm,.12)/.10)); t=np.linspace(start/L if L>start else 0,.995,m); p=np.stack([np.interp(t*L,k,c[:,j]) for j in range(4)],-1); tg=nr(np.gradient(p[:,:3],axis=0)); up=np.array([0,1.,0]) if cls!='x' else 0; a=nr(np.cross(tg,up)+1e-6); b=np.cross(tg,a); th=t*turns*TAU+r.uniform(0,TAU)+.25*np.sin(t*turns*2.1); dr=a*np.cos(th)[:,None]+b*np.sin(th)[:,None]; q=p[:,:3]+dr*(p[:,3:4]*1.25+.15)
        q=q+tg*(.10*np.sin(t*turns*TAU*1.7+r.uniform(0,6)))[:,None]
        for _ in range(7): q=q-nor(q,.05)*(sam(q)-.030)[:,None]*.85
        n=nor(q); cords.append((q,n,cls)); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; gap=.30 if cls in('trunk',) and s.kind=='giant' else .235 if cls=='trunk' else .20; e=np.arange(.1,s_[-1],gap); i=np.clip(np.searchsorted(s_,e),0,len(q)-1); z=q[i]+n[i]*.055+r.normal(0,.012,(len(i),3)); nn=n[i]
        vis=nn[:,1]<(.45 if cls in('trunk','arm') else .8); 
        if cls=='walk': vis&=nn[:,2]<.72      # not under his feet: they would be stood on
        on=sam(z)>-.02; z=z[vis&on]; B.append(np.c_[z,np.full(len(z),dict(trunk=0,walk=1,arm=2,tip=3,twig=3,back=4,crown=5,root=6).get(cls,0))])
    B=np.vstack(B); o=np.lexsort((r.random(len(B)),B[:,3]==5)); KT=cKDTree(B[:,:3]); dead=np.zeros(len(B),bool); keep=[]      # where limbs crowd together the strings would run through each other: thinned
    for i in o:
        if dead[i]: continue
        keep.append(i); dead[KT.query_ball_point(B[i,:3],.175 if s.kind!='giant' else .21)]=True
    B=B[np.sort(keep)]; DR=np.array(s.drip) if s.drip else np.zeros((0,4)); DB=[]
    for j,(x,d,u,L) in enumerate(DR): m=int(L/.26); DB.append(np.c_[np.full(m,x),np.full(m,d),u-.15-np.arange(m)*.26,np.full(m,j),np.arange(m)/m])
    DB=np.vstack(DB) if DB else np.zeros((0,5))
    K=cKDTree(B[:,:3]); idx=K.query_ball_point(P+N*.02,1.15); S=np.zeros(len(P))      # how much bulb light falls on each bit of bark
    for i,l in enumerate(idx):
        if l: v=B[l,:3]-P[i]; d2=(v*v).sum(1); S[i]=(np.maximum(0,.22+.78*(v@N[i])/np.sqrt(d2+1e-6))/(d2+.012)).sum()
    return dict(P=P,N=N,F=T,S=S,B=B,DB=DB,DR=DR,cords=cords,x=s.T['x'],kind=s.kind)
if __name__=='__main__':
    A=[(T,i,'front',0.) for i,T in enumerate(PA['trees'])]+[(PA['giant'],7,'giant',0.)]+[(T,8+i,'back',12.) for i,T in enumerate(PA['btrees'])]
    for k in ([int(v) for v in sys.argv[1:]] or range(len(A))):
        T,i,kind,dz=A[k]; s=Tree; 
        Tree.dz0=dz; t=grow(T,i,kind,dz); b=build(t,.125 if kind!='giant' else .17,dict(front=30000,giant=62000,back=16000)[kind]); pickle.dump(b,open(O+f't{k}.pkl','wb')); print(k,len(b['F']),'tris',len(b['B']),'bulbs',len(b['DB']),'hanging on',len(b['DR']),'light',np.percentile(b['S'],[10,50,90]).round(1),'cord',sum(len(c[0]) for c in b['cords']))
