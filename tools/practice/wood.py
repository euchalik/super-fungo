"""The old juniper over the drop, and the floats: twisted, sun-bleached wood, carved as a solid. -> work/pr/wood.pkl. Tiles x,d,u"""
import sys,math,pickle,numpy as np
sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import smooth_noise as _sn
from scipy.interpolate import CubicSpline; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates as MC
from skimage.measure import marching_cubes; import bpy,trimesh; import rocks as RK
sn=lambda P,sd:_sn(P,sd,1.); nr=RK.nr; ss=RK.ss
def sweep(Q,R,n=26):
    """points along a limb: place, radius, along, and a frame that turns with the grain"""
    Q=np.array(Q,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; c=CubicSpline(t,Q); m=int(t[-1]*n)+2; s=np.linspace(0,t[-1],m); P=c(s); T=nr(c(s,1)); r=np.interp(s,t,R); a=np.array([0,-1.,0.3]); A=[]
    for k in range(m): a=a-T[k]*(a@T[k]); a=a/np.linalg.norm(a); A.append(a)
    A=np.array(A); return P,r,s,T,A,np.cross(T,A)
def solid(limbs,step,tris,sd=1,grain=1.,strands=7,twist=.55,cut=None,rough=1.):
    S=[sweep(*l[:2]) for l in limbs]; P=np.vstack([q[0] for q in S]); rmax=max(q[1].max() for q in S); lo=P.min(0)-rmax*1.7-.1; hi=P.max(0)+rmax*1.7+.1; n=np.ceil((hi-lo)/step).astype(int)+1; D=np.full(n,1.,np.float32); G=np.indices(n).reshape(3,-1).T*step+lo; out=np.full(len(G),1.,np.float32)
    for j,(q,r,s,T,A,B) in enumerate(S):
        tr=cKDTree(q); dist,i=tr.query(G,distance_upper_bound=r.max()*1.8+.12); ok=np.isfinite(dist); g=G[ok]; i=i[ok]; v=g-q[i]; al=(v*T[i]).sum(1); v=v-al[:,None]*T[i]*(~((i==0)|(i==len(q)-1)))[:,None]; rr=np.linalg.norm(v,axis=1); th=np.arctan2((v*B[i]).sum(1),(v*A[i]).sum(1)); ss_=s[i]+al; sdj=sd*10+j
        tw=th*1.+twist*ss_/np.maximum(r[i],.1)*.45; ro=r[i]
        c1=np.abs(np.sin(tw*strands/2+.7*np.sin(ss_*1.3+j))); c2=np.abs(np.sin(tw*strands*1.5+1.3+.9*np.sin(ss_*2.1))); h=sn(np.c_[np.cos(tw)*1.6,np.sin(tw)*1.6,ss_*.55],sdj); f=sn(np.c_[np.cos(tw)*7,np.sin(tw)*7,ss_*.9],sdj+1)
        R_=ro*(1+rough*(.20*(c1**.6-.72)+.07*(c2**.6-.7)+.16*h+grain*.045*f)); d=rr-R_; d=d*.75; o=out[ok]; k=np.minimum(.11,ro*.45); hh=np.clip(.5+.5*(o-d)/k,0,1); out[ok]=o*(1-hh)+d*hh-k*hh*(1-hh)
    D=out.reshape(n); 
    if cut is not None: D=np.maximum(D,cut(G).reshape(n))
    D[0]=D[-1]=1; D[:,0]=D[:,-1]=1; D[:,:,0]=D[:,:,-1]=1; V,F,_,_=marching_cubes(D,0,spacing=(step,)*3); V+=lo; F=F[:,::-1]; T=trimesh.Trimesh(V,F,process=False); T=max(T.split(only_watertight=False),key=lambda q:len(q.faces)); return mesh(D,lo,step,np.asarray(T.vertices),np.asarray(T.faces),tris)
def mesh(D,lo,st,V,F,tris):
    me=bpy.data.meshes.new('r'); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o); q=o.modifiers.new('d','DECIMATE'); q.ratio=min(1,tris/len(F)); q.use_collapse_triangulate=True; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',P); P=P.reshape(-1,3); K=np.zeros(len(e.polygons)*3,int); e.polygons.foreach_get('vertices',K); K=K.reshape(-1,3); bpy.data.objects.remove(o)
    at=lambda Q:MC(D,((Q-lo)/st).T,order=1,mode='nearest'); N=nr(np.stack([at(P+np.eye(3)[j]*st*.8)-at(P-np.eye(3)[j]*st*.8) for j in range(3)],-1)); fn=np.cross(P[K[:,1]]-P[K[:,0]],P[K[:,2]]-P[K[:,0]]); K=K if (fn*N[K].mean(1)).sum()>0 else K[:,::-1]; return P,N,K
def put(A,n,m,ground=None,**k): P,N,F=m; S=P*10; T=trimesh.Trimesh(S if ground is None else np.vstack([S,np.array([[-90,-90,ground],[90,-90,ground],[90,90,ground],[-90,90,ground]])*10]),F if ground is None else np.vstack([F,np.array([[0,1,2],[0,2,3]])+len(S)]),process=False); sk,su=RK.sky(P,N,T); A[n]=dict(P=P,N=N,F=F,sky=sk,sun=su,**k); print(n,len(F),P.min(0).round(2),P.max(0).round(2),flush=True)
if __name__=='__main__':
    A={}; g=-22.
    # the juniper stands at the stone's edge (x 78.4) and leans out over the drop: the limb over cols 71-74, its underside by u -17.9
    J=[([(79.3,2.0,g-.5),(79.0,1.95,g+.9),(78.3,1.75,g+2.3),(77.3,1.3,g+3.5),(76.0,.75,g+4.15),(74.4,.30,g+4.30),(72.8,.08,g+4.42),(71.2,0,g+4.40),(70.2,.1,g+4.75)],[.72,.60,.50,.46,.36,.29,.24,.20,.07]),
       ([(78.1,1.65,g+2.7),(78.1,1.9,g+4.2),(78.7,2.1,g+5.7),(78.4,2.3,g+7.2),(79.1,2.5,g+8.5)],[.42,.34,.27,.18,.05]),
       ([(78.5,2.05,g+5.5),(79.6,2.2,g+6.3),(80.7,2.1,g+7.6),(81.2,2.,g+8.3)],[.22,.17,.10,.03]),
       ([(76.6,1.0,g+3.9),(76.0,1.4,g+5.2),(75.0,1.6,g+6.3),(74.8,1.8,g+7.4)],[.27,.20,.12,.04]),
       ([(75.3,1.5,g+6.0),(74.2,1.3,g+6.3),(73.4,1.4,g+7.0)],[.12,.08,.03]),
       ([(73.9,.20,g+4.36),(73.3,.5,g+5.3),(73.5,.7,g+6.1)],[.15,.09,.03]), ([(71.9,.02,g+4.42),(71.3,-.3,g+5.1),(70.7,-.3,g+5.5)],[.13,.08,.03]),
       ([(79.1,1.9,g+.4),(78.3,1.6,g+.12),(77.6,1.35,g+.02),(77.0,1.3,g-.5)],[.34,.24,.17,.10]), ([(79.2,1.9,g+.4),(80.0,1.45,g+.13),(81.0,1.2,g+.0),(81.8,1.2,g-.3)],[.34,.23,.15,.06]), ([(79.2,2.0,g+.4),(80.2,2.5,g+.15),(81.5,2.8,g-.05),(82.2,2.9,g-.3)],[.3,.2,.13,.05]), ([(79.0,1.8,g+.35),(78.9,1.2,g+.10),(79.2,.85,g-.06),(79.3,.7,g-.35)],[.26,.17,.10,.05])]
    put(A,'juniper',solid(J,.046,42000,sd=3),ground=g)
    # floats (their own space: water at 0): a round of trunk, a raft of limbs, by x
    L=[([(-1.42,y,.0),(-.5,y+.03,.02),(.6,y-.02,0),(1.42,y,.01)],[.27,.29,.28,.25]) for y in(-.78,-.26,.26,.78)]; V=[]
    for k,l in enumerate(L): put(A,f'raft{k}',solid([l],.034,5000,sd=20+k,strands=5,twist=.12,rough=.55,cut=lambda G:np.abs(G[:,0])-1.36-.05*k%.09))
    put(A,'log',solid([([(0,0,-.55),(0,0,-.1),(0,0,.34)],[1.22,1.2,1.16])],.045,14000,sd=31,strands=17,twist=0,rough=.42,cut=lambda G:np.maximum(G[:,2]-.30-.02*np.cos(np.hypot(G[:,0],G[:,1])*34)*(np.hypot(G[:,0],G[:,1])<1.05),-.5-G[:,2])))
    pickle.dump(A,open(RK.O+'wood.pkl','wb'))
