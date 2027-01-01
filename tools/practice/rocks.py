"""THE PRACTICE PATH's stone (v1288, Eric: "Let's improve the quality of the tutorial level"). Layered red sandstone: outcrops on the flat, then one butte to climb, then the tops of tall spires standing out of a sea of cloud, so that nothing floats.
Hard beds stand out, soft ones are worn back; joints split the faces; the open sky and the low sun are traced onto it. Tiles: x, d away, u up. python3.13 rocks.py -> work/pr/rocks.pkl"""
import sys,math,pickle,json,numpy as np
sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import smooth_noise as _sn
smooth_noise=lambda P,sd,a:_sn(P.reshape(-1,3),sd,a).reshape(P.shape[:-1])
from scipy.ndimage import gaussian_filter1d as G1, map_coordinates as MC
from skimage.measure import marching_cubes
import bpy,trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
O='/home/claude/work/pr/'; SUN=np.array([.58,-.66,.42]); SUN/=np.linalg.norm(SUN); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); SEA=-47.
# the beds, the same through the whole country: hard ones jut, soft ones are eaten back
r=np.random.default_rng(12); Ub=np.arange(-75,30,.05); bd=np.zeros(len(Ub)); u=-75.
while u<30: h=r.choice([.25,.4,.7,1.1,1.8],p=[.25,.25,.25,.15,.10])*r.uniform(.8,1.3); k=r.uniform(-1,1); m=(Ub>=u)&(Ub<u+h); t=(Ub[m]-u)/h; bd[m]=k*(.55+.45*np.sin(np.pi*t)**.5); u+=h
BED=G1(bd,3.2); BED=np.where(BED>0,.75*BED,BED)
class M:
    """one mass: a list of blocks (x0,x1,d0,d1,top,bottom,flare) joined, with flat tops where he walks"""
    def __init__(s,n,bl,step=.17,tris=40000,pool=None,walk=(),joints=6,sd=1,er=1.,clear=(),k=1.): s.n,s.bl,s.step,s.tris,s.pool,s.walk,s.j,s.sd,s.er,s.clear,s.k=n,bl,step,tris,pool,walk,joints,sd,er,clear,k
def field(m,P):
    x,d,u=P[...,0],P[...,1],P[...,2]; P=P*m.k; rn=np.random.default_rng(m.sd); f1=smooth_noise(P*np.array([.42,.42,.22]),m.sd+1,1.); f2=smooth_noise(P*np.array([1.5,1.5,.7]),m.sd+2,1.); f3=smooth_noise(P*np.array([4.,4.,2.6]),m.sd+3,1.); f4=smooth_noise(P*np.array([.17,.17,.05]),m.sd+9,1.); uw=u+.45*smooth_noise(P*np.array([.16,.16,0.]),m.sd+4,1.)+.05*x*.15; bed=np.interp(uw*m.k-(1-m.k)*20,Ub,BED); D=None
    for x0,x1,d0,d1,top,bot,fl in m.bl:
        cx,hx,cd,hd=(x0+x1)/2,(x1-x0)/2,(d0+d1)/2,(d1-d0)/2; dep=top-u; grow=fl*np.maximum(0,dep-1.5); tal=ss(bot+4,bot-.5,u)*1.9 if bot>-45 else 0      # wider with depth; a skirt of fallen sand at the foot
        deep=ss(.55,2.2,dep); w=(.12+.62*deep)*bed*m.er+(.10+.75*deep)*f1*m.er+.26*f2*deep+.07*f3*(.4+.6*deep)+.9*deep*f4
        ax=np.abs(x-cx)-(hx+grow+tal); ad=np.abs(d-cd)-(hd+grow*.8+tal); rr=min(1.3,hd*.7); q=np.hypot(np.maximum(ax+rr,0),np.maximum(ad+rr,0))+np.minimum(np.maximum(ax,ad)+rr,0)-rr; q=q-w
        # joints: the face breaks along them into buttresses, each standing forward or back; a joint opens and closes as it goes down
        js=np.sort(np.r_[x0-9,rn.uniform(x0+1,x1-1,m.j),x1+9]); off=rn.uniform(-.75,.75,(3,len(js)+1)); wx=x+.5*np.sin(u*.33+m.sd)+.35*f2; cell=np.searchsorted(js,wx); lf=np.clip((top-uw+.5*f1)/4.6,0,1.999); li=lf.astype(int); lt=ss(.80,1.,lf-li)
        dist=np.min([np.abs(wx-j) for j in js],0); soft=ss(0,.55,dist); q=q+(off[li,cell]*(1-lt)+off[li+1,cell]*lt)*.62*soft*ss(.5,2.,dep)*ss(cd+hd,cd-hd*.5,d)*.8*m.er
        for k,jx in enumerate(js): op=ss(-.1,.8,smooth_noise(np.stack([u*.28+k*7.,d*0+k,d*0],-1),m.sd+20+k,1.)); q=q+np.exp(-((wx-jx)/(.10+.06*op))**2)*op*(.12+.34*deep)*ss(cd+hd,cd-hd*.6,d)
        ed=.16; cap=u-top; a=q+ed; b=cap+ed; e=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-ed; e=np.maximum(e,(bot-2)-u); D=e if D is None else (lambda h:(D+(e-D)*h)-.5*h*(1-h))(np.clip(.5+.5*(D-e)/.5,0,1))
    if m.pool: 
        c=m.pool; X=(x-c['cx'])/c['a']; Y=(d-c['cy'])/c['b']; th=np.arctan2(Y,X); rad=(np.abs(X)**3+np.abs(Y)**3)**(1/3)/(1+.035*np.sin(3*th+.6)+.025*np.sin(5*th+2.1)); bowl=(rad-1)*min(c['a'],c['b'])*.9; fl=-23.9-u; h=np.maximum(bowl+.25*np.clip((u+22.)*-1,0,2)*.3,-(u+23.9)); D=np.maximum(D,-h)
    if m.pool:      # the lip worn low in front of the lake, so the water shows
        w=ss(89.2,90.6,x)*ss(100.2,98.6,x); lip=-22.-.44*w+.03*f2; D=np.maximum(D,np.minimum(u-lip,(-1.15-d))*1.); D=np.maximum(D,(-2.15-.12*f1-d)*ss(.5,1.,w)-3*(1-w))
    for top,a,b,back in m.clear: nn=np.maximum(0,f2)*.16+.16*np.maximum(0,f1); q=np.maximum.reduce([a+nn-x,x-b+nn,d-back,top+.0-u]); D=np.maximum(D,-np.maximum(q,-4))      # his way is kept open
    return D
def carve(m):
    B=np.array(m.bl); st=m.step; grow=max((b[4]-max(b[5],SEA-6))*b[6] for b in m.bl)+(2.2 if B[:,5].min()>-45 else .6); lo=np.array([B[:,0].min()-grow-1,B[:,2].min()-grow-1,B[:,5].min()-.5]); hi=np.array([B[:,1].max()+grow+1,B[:,3].max()+grow+1,B[:,4].max()+.5]); n=np.ceil((hi-lo)/st).astype(int)+1; X=[lo[j]+np.arange(n[j])*st for j in range(3)]; D=np.empty(n,np.float32)
    for a in range(0,n[0],24): D[a:a+24]=field(m,np.stack(np.meshgrid(X[0][a:a+24],X[1],X[2],indexing='ij'),-1))
    D[0]=D[-1]=3; D[:,0]=D[:,-1]=3; D[:,:,0]=3; V,F,_,_=marching_cubes(D,0,spacing=(st,)*3); V+=lo; F=F[:,::-1]
    T=trimesh.Trimesh(V,F,process=False); c=T.split(only_watertight=False); T=max(c,key=lambda q:len(q.faces)); V,F=np.asarray(T.vertices),np.asarray(T.faces)
    me=bpy.data.meshes.new('r'); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o); fr=np.zeros(len(V)) if m.n[0]=='b' else 1-ss(-.25,.35,-MC(np.gradient(D,axis=1),((V-lo)/st).T,order=1,mode='nearest')/st)*ss(3.,1.5,V[:,1])*(.12+.88*ss(-37.5,-35.5,V[:,2]) if min(b[5] for b in m.bl)<-50 else 1); vg=o.vertex_groups.new(name='w'); lv=np.round(fr*4).astype(int); [vg.add(np.where(lv==k)[0].tolist(),.02+.245*k,'REPLACE') for k in range(5)]; q=o.modifiers.new('d','DECIMATE'); q.ratio=min(1,m.tris/len(F)); q.use_collapse_triangulate=True; (setattr(q,'vertex_group','w'),setattr(q,'vertex_group_factor',1.)) if m.n[0]=='r' else 0; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',P); P=P.reshape(-1,3); K=np.zeros(len(e.polygons)*3,int); e.polygons.foreach_get('vertices',K); K=K.reshape(-1,3); bpy.data.objects.remove(o)
    for top,a,b,d0,d1 in m.walk: k=(np.abs(P[:,2]-top)<.14)&(P[:,0]>a)&(P[:,0]<b)&(P[:,1]>d0)&(P[:,1]<d1); P[k,2]=top      # dead level where he stands
    N=np.stack([MC(D,(((P+np.eye(3)[j]*st*.9)-lo)/st).T,order=1,mode='nearest')-MC(D,(((P-np.eye(3)[j]*st*.9)-lo)/st).T,order=1,mode='nearest') for j in range(3)],-1); N=nr(N); fn=np.cross(P[K[:,1]]-P[K[:,0]],P[K[:,2]]-P[K[:,0]]); K=K if (fn*N[K].mean(1)).sum()>0 else K[:,::-1]
    print('front share',(N[K].mean(1)[:,1]<-.3).mean().round(2)); return P,N,K
def sky(P,N,scene,n=40):
    rg=np.random.default_rng(0); R=RMI(scene); S=10.; o=(P+N*.13)*S; acc=np.zeros(len(P))
    z=(np.arange(n)+.5)/n; ph=np.arange(n)*2.39996; L=np.c_[np.sqrt(1-z*z)*np.cos(ph),np.sqrt(1-z*z)*np.sin(ph),z]; W=np.zeros(len(P))
    for l in L: c=np.maximum(0,N@l)+.15; h=R.intersects_any(o,np.tile(l,(len(P),1))); acc+=c*~h; W+=c
    up=acc/W; sun=np.zeros(len(P)); jit=[nr(SUN+rg.normal(0,.045,3)) for _ in range(10)]
    for l in jit: sun+=~R.intersects_any(o,np.tile(l,(len(P),1)))
    return up,sun/len(jit)
POOL=dict(cx=94.5,cy=.15,a=5.85,b=1.62); SD=-39.4
W=lambda *a:a
MASS=[ M('r1',[(.8,13.1,-1.7,3.6,-36.,SD,.05),(-7.,3.5,3.2,9.,-33.2,SD,.10)],tris=26000,walk=[(-36.,.9,13.,-1.9,3.4)],sd=3,clear=[(-36.,-9.,17.,2.1),(SD,13.02,17.,3.6)]),
 M('r2',[(15.9,22.,-1.7,3.6,-36.,SD,.05),(20.9,45.1,-1.7,3.8,-34.,SD,.05),(27.,38.,4.,9.5,-30.6,SD,.09)],tris=46000,walk=[(-34.,21.05,45.,-1.9,3.6),(-36.,16.,20.7,-1.9,3.4)],joints=9,sd=7,clear=[(-36.,12.,20.98,2.1),(-34.,20.9,50.,2.1),(SD,12.,15.96,3.6),(SD,45.04,50.,3.6)]),
 M('r3',[(48.9,56.,-1.7,3.8,-34.,SD,.05),(54.95,62.1,-1.8,5.2,-22.,SD-8,.055),(61.,69.1,-1.6,3.4,-22.,-25.2,-.02),(57.,64.5,4.,10.,-17.,SD-8,.07)],tris=60000,walk=[(-34.,49.,54.8,-1.9,3.6),(-22.,55.,69.,-2.,3.3)],joints=8,sd=11,clear=[(-34.,44.,54.97,2.1),(SD,44.,48.96,3.6),(-22.,54.,76.,2.1)]),
 M('r4',[(76.9,113.1,-2.9,5.6,-22.,-60.,.02),(82.,90.,5.,11.,-18.4,-60.,.04),(101.,109.,5.2,11.5,-16.4,-60.,.05)],step=.19,tris=72000,pool=POOL,walk=[(-22.,77.,88.2,-3.,5.),(-22.,100.8,113.,-3.,5.)],joints=12,sd=17,clear=[(-22.,70.,118.,2.1)]),
 M('r5',[(119.9,135.1,-1.9,3.2,-22.,-60.,.03)],step=.18,tris=36000,walk=[(-22.,120.,135.,-2.,3.)],joints=6,sd=23,clear=[(-22.,110.,140.,2.1)]),
 M('r6',[(149.9,179.6,-1.9,4.4,-22.,-60.,.022),(123.9,153.1,6.3,10.6,-22.,-60.,.02),(160.,172.,5.,11.5,-17.2,-60.,.05)],step=.20,tris=72000,walk=[(-22.,150.,179.,-2.,4.2),(-22.,124.,153.,6.4,10.4)],joints=12,sd=29,clear=[(-22.,148.,184.,2.3)]),
 M('b1',[(-9,9,-7,7,16.,-22.,.13),(-5,4,-4,4,22.,-22.,.05)],step=.34,tris=20000,joints=7,sd=41,er=1.25,k=.55), M('b2',[(-3.2,3.2,-3,3,24.,-24.,.09)],step=.36,tris=9000,joints=4,sd=43,er=1.0,k=.7), M('b3',[(-16,15,-8,8,12.,-22.,.16),(6,12,-4,4,15.,-22.,.08)],step=.42,tris=18000,joints=9,sd=47,er=1.4,k=.5), M('b4',[(-5,-1.,-3,3,21.,-24.,.08),(1.,4.6,-3,3,17.,-24.,.09)],step=.36,tris=10000,joints=4,sd=53,er=.95,k=.7)]
if __name__=='__main__':
    A={}; only=sys.argv[1:]
    if only and __import__('os').path.exists(O+'rocks.pkl'): A=pickle.load(open(O+'rocks.pkl','rb'))
    for m in MASS:
        if only and m.n not in only: continue
        P,N,K=carve(m); A[m.n]=dict(P=P,N=N,F=K); print(m.n,len(K),P.min(0).round(1),P.max(0).round(1),flush=True)
    big=[k for k in A if k[0]=='r']; V=[];F=[];n=0
    for k in big: V.append(A[k]['P']); F.append(A[k]['F']+n); n+=len(V[-1])
    V=np.vstack(V); F=np.vstack(F); gp=np.array([[-200,-200,SD],[72,-200,SD],[72,200,SD],[-200,200,SD]]); F=np.vstack([F,[[n,n+1,n+2],[n,n+2,n+3]]]); S=trimesh.Trimesh(np.vstack([V,gp])*10,F,process=False)
    for k in A:
        if only and k not in only: continue
        a=A[k]; a['sky'],a['sun']=sky(a['P'],a['N'],S if k[0]=='r' else trimesh.Trimesh(a['P']*10,a['F'],process=False)); print(k,'sky',a['sky'].mean().round(2),'sun',a['sun'].mean().round(2))
    pickle.dump(A,open(O+'rocks.pkl','wb'))
