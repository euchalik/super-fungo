"""The sand flat with its dunes, out to the horizon, broken off in a cliff where the sea of cloud begins. -> work/pr/land.pkl (P N F, sun, sky). x,d,u"""
import pickle,numpy as np,trimesh; import rocks as RK; from rocks import ss,nr,SUN
sn=lambda P,sd:RK.smooth_noise(P,sd,1.)
SD=-39.4; rim=lambda d:71.5-.20*d+4*np.sin(.045*d)+2*np.sin(.11*d+1.3)
def H(x,d):
    z=0*x; q=np.stack([x,d,z],-1); near=ss(5,26,d)+ss(-7,-16,d)*.25; w=d+.30*x+9*sn(q*[.018,.018,0],3); ph=w/21.; f=ph-np.floor(ph); cr=np.where(f<.72,ss(0,.72,f),1-ss(.72,1.,f)); amp=(1.1+.011*np.clip(d,0,260))*(.55+.45*sn(q*[.02,.03,0],5)); h=near*np.maximum(0,amp)*cr*1.25+.28*sn(q*[.10,.14,0],7)*(.35+near)+.10*sn(q*[.42,.5,0],9)*(.6+.4*near)
    e=x-rim(d)-1.6*sn(q*[.22,.22,0],11)-.7*sn(q*[.9,.9,0],12); up=ss(-9,-1,e)*.35; return SD+.04+h*(1-ss(-9,-2,e))+up-ss(-.3,1.3,e)*3-ss(.8,3.2,e)*7-ss(3.2,9,e)*13
X=np.r_[np.linspace(-260,-62,50)[:-1],np.linspace(-62,-16,58)[:-1],np.linspace(-16,86,410)]; D_=np.r_[np.linspace(-15,14,120)[:-1],np.linspace(14,60,110)[:-1],60*(560/60)**np.linspace(0,1,110)]
x,d=np.meshgrid(X,D_,indexing='ij'); u=H(x,d); import bpy
P=np.stack([x,d,u],-1).reshape(-1,3); m,n=len(X),len(D_); i=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel(); F=np.r_[np.c_[i,i+n,i+n+1],np.c_[i,i+n+1,i+1]]; F=F[~(P[F][:,:,2]<SD-20.5).all(1)]; us,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3); P=P[us]
me=bpy.data.meshes.new('r'); me.from_pydata(P.tolist(),[],F.tolist()); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o); nw=ss(-16,-8,P[:,0])*ss(80,72,P[:,0])*ss(16,9,P[:,1]); vg=o.vertex_groups.new(name='w'); lv=np.round(nw*4).astype(int); [vg.add(np.where(lv==k)[0].tolist(),.10+.225*k,'REPLACE') for k in range(5)]; q=o.modifiers.new('d','DECIMATE'); q.ratio=92000/len(F); q.vertex_group='w'; q.vertex_group_factor=1.; q.use_collapse_triangulate=True; e_=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.zeros(len(e_.vertices)*3); e_.vertices.foreach_get('co',P); P=P.reshape(-1,3); F=np.zeros(len(e_.polygons)*3,int); e_.polygons.foreach_get('vertices',F); F=F.reshape(-1,3); x,d=P[:,0],P[:,1]; u=H(x,d); k=F[:,[0,1,2]]; fn=np.cross(P[k[:,1]]-P[k[:,0]],P[k[:,2]]-P[k[:,0]])[:,2]; F[fn<0]=F[fn<0][:,::-1]
e=.12; N=nr(np.stack([-(H(x+e,d)-H(x-e,d))/2/e,-(H(x,d+e)-H(x,d-e))/2/e,np.ones_like(x)],-1))
# the land's own long shadows, and the stones'
sh=np.ones_like(x); h2=np.hypot(SUN[0],SUN[1]); s=.5
for k in range(40): s*=1.13; g=H(x+SUN[0]*s,d+SUN[1]*s)-(u+SUN[2]*s); sh=np.minimum(sh,1-ss(-.10*s**.5,.06*s**.5,g))
P=np.stack([x,d,u],-1); R=pickle.load(open(RK.O+'rocks.pkl','rb')); B=pickle.load(open(RK.O+'parts.pkl','rb')); V=[];Fq=[];z=0
for a in [R[k] for k in('r1','r2','r3')]+[B['boulders']]: V.append(a['P']);Fq.append(a['F']+z);z+=len(V[-1])
S=trimesh.Trimesh(np.vstack(V)*10,np.vstack(Fq),process=False); nb=(P[:,0]>-20)&(P[:,0]<86)&(P[:,1]>-15)&(P[:,1]<34); sky=np.ones(len(P)); q,w=RK.sky(P[nb]+[0,0,.03],N[nb],S,36); sky[nb]=q; sh[nb]*=w
cl=ss(.93,.55,N[:,2])
pickle.dump(dict(P=P,N=N,F=F,sky=sky,sun=sh,cl=cl),open(RK.O+'land.pkl','wb')); print('land',len(P),len(F),P.min(0).round(1),P.max(0).round(1),sh.mean().round(2))
