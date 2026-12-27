# shared: tile units, x along the path, y = depth into the screen, z up (z = -row)
import bpy,bmesh,math,random,json,sys,os,numpy as np
from mathutils import Vector as V,Matrix,noise
from mathutils.bvhtree import BVHTree
W='/home/claude/work/b2/'; MOD='/home/claude/super-fungo/models/'
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def link(me,n): o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); return o
def mesh(n,vs,fs,uv=None,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],fs); me.validate()
    if uv is not None:
        l=me.uv_layers.new(name='uv'); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,float)[li].ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return link(me,n)
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def mod(o,t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,b) for a,b in k.items()]; act(o); bpy.ops.object.modifier_apply(modifier=m.name); return o
def join(os,n):
    act(os[0]); [o.select_set(True) for o in os]; bpy.ops.object.join(); os[0].name=n; return os[0]
def smooth(o,ang=None):
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if ang: act(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    return o
def fb(p,o=3,s=1): return noise.fractal(V(p)*s,1.0,2.0,o)
def grid(n,rows,closed=False,uv=None,caps=False):   # rows of points -> surface
    R=len(rows);K=len(rows[0]); vs=[p for r in rows for p in r]; fs=[]
    for i in range(R-1):
        for k in range(K if closed else K-1): a=i*K+k;b=i*K+(k+1)%K; fs.append((a,b,b+K,a+K))
    if caps: fs.append(tuple(range(K))[::-1]); fs.append(tuple((R-1)*K+k for k in range(K)))
    return mesh(n,vs,fs,uv)
def spline(P,n):   # smooth curve through points
    P=[V(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]; m=len(P)-1
    for i in range(n+1):
        t=i/n*m; k=min(int(t),m-1); u=t-k; a,b,c,d=Q[k:k+4]; out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return out
def tube(n,P,rf,K=14,sq=lambda t,a:1,caps=True,up=None):   # a tube along points; rf(t) its radius; frames carried along (no twist)
    P=[V(p) for p in P]; N=len(P); T=[(P[min(N-1,i+1)]-P[max(0,i-1)]).normalized() for i in range(N)]; u=(V(up) if up else (V((0,0,1)) if abs(T[0].z)<.9 else V((0,1,0)))); u=(u-T[0]*u.dot(T[0])).normalized(); rows=[]
    for i in range(N):
        u=(u-T[i]*u.dot(T[i])).normalized(); w=T[i].cross(u); t=i/(N-1); r=rf(t); rows.append([P[i]+(u*math.cos(a)+w*math.sin(a))*r*sq(t,a) for a in [k/K*2*math.pi for k in range(K)]])
    o=grid(n,rows,True,[(k/K,i/(N-1)) for i in range(N) for k in range(K)],caps); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return smooth(o)
def lathe(n,c,prof,K=48,wob=0,seed=0):   # profile (r,z)
    rows=[]
    for r,z in prof: rows.append([V((c[0]+(r+wob*fb((math.cos(a)*2+seed,math.sin(a)*2,z*.7)))*math.cos(a),c[1]+(r+wob*fb((math.cos(a)*2+seed,math.sin(a)*2,z*.7)))*math.sin(a),c[2]+z)) for a in [k/K*2*math.pi for k in range(K)]])
    o=grid(n,rows,True,[(k/K,i/(len(prof)-1)) for i in range(len(prof)) for k in range(K)]); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return smooth(o)
def rprof(pts,n=6):   # polyline profile -> smooth-cornered: (r,z,radius)
    out=[]
    for i,(r,z,rd) in enumerate(pts):
        if rd<=0 or i in(0,len(pts)-1): out.append((r,z)); continue
        p=V((r,z,0)); a=V((*pts[i-1][:2],0))-p; b=V((*pts[i+1][:2],0))-p; d=min(rd,a.length*.49,b.length*.49); a=p+a.normalized()*d; b=p+b.normalized()*d
        for k in range(n+1): t=k/n; q=a*(1-t)**2+p*2*t*(1-t)+b*t*t; out.append((q.x,q.y))
    return out
def box(n,c,h,bev=.1,seg=4,sub=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(c)@Matrix.Diagonal((*h,1))); o=link(me,n)
    if sub:
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=sub,use_grid_fill=True); bm.to_mesh(me); bm.free()
    if bev: mod(o,'BEVEL',width=bev,segments=seg,limit_method='ANGLE')
    return smooth(o)
MATS={}
def mat(n,col=(.8,.8,.8),rough=.5,metal=0,colfn=None):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; return m
def setm(o,n,col=(.8,.8,.8),rough=.5,metal=0): o.data.materials.clear(); o.data.materials.append(mat(n,col,rough,metal)); o['mat']=n; c=tuple(col); return paint(o,lambda p,q:c)
def paint(o,fn):   # albedo per vertex, linear: fn(co,normal)->rgb; read by the material while baking
    me=o.data; a=me.color_attributes.get('alb') or me.color_attributes.new('alb','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.array([(*fn(v.co,v.normal),1) for v in me.vertices],np.float32).ravel())
    m=me.materials[0]; nt=m.node_tree
    if 'albn' not in nt.nodes: n=nt.nodes.new('ShaderNodeAttribute'); n.name='albn'; n.attribute_name='alb'; nt.links.new(n.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    return o
def tm(x):   # linear light -> what the screen shows, with a soft shoulder
    x=np.maximum(0,x); y=x**(1/2.2); return np.where(y<.78,y,.78+.22*(1-np.exp(-(y-.78)/.22)))
