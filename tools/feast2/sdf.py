"""solids as distance fields -> marching cubes -> thinned in Blender; normals straight from the field"""
import bpy, numpy as np, math
from skimage.measure import marching_cubes
# ---- solids
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b+(a-b)*h+k*h*(1-h)
def smin(a,b,k): return -smax(-a,-b,k)
def rbox(p,h,r): q=np.abs(p)-(np.asarray(h)-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def solid(f,lo,hi,st,tris):
    """surface of f<0, thinned to about tris triangles; normals straight from the solid"""
    g=[np.arange(a-2*st,b+2.5*st,st) for a,b in zip(lo,hi)]; X=np.stack(np.meshgrid(*g,indexing='ij'),-1); v=np.concatenate([f(x) for x in np.array_split(X,max(1,len(X)//16))]); V,F,_,_=marching_cubes(v,0,spacing=(st,)*3); V=V+[a[0] for a in g]
    me=bpy.data.meshes.new('s'); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(F)); m.use_collapse_triangulate=True; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(e.vertices); P=np.zeros(n*3); e.vertices.foreach_get('co',P); P=P.reshape(-1,3); e.calc_loop_triangles(); T=np.zeros(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); bpy.data.objects.remove(o)
    h=.012; N=np.stack([f(P+np.eye(3)[i]*h)-f(P-np.eye(3)[i]*h) for i in range(3)],-1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); bad=(fn*N[T].mean(1)).sum(1)<0; T[bad]=T[bad][:,::-1]; return P,N,T

def cone(p,a,b,ra,rb):
    a=np.array(a,float); b=np.array(b,float); ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def ell(p,c,r): r=np.array(r,float); q=(p-np.array(c,float))/r; k=np.linalg.norm(q,axis=-1); return (k-1)*k/np.maximum(np.linalg.norm(q/r,axis=-1),1e-6)
def inv(p,c,M): return (p-np.array(c,float))@np.asarray(M)      # into a part's own frame (M turns part -> world)
