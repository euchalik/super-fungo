import sys; sys.path.insert(0,'/home/claude/work')
from wn import *
import bpy, bmesh, math, random
from mathutils import Vector, noise, Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def load(i):
    n=d['nodes'][i]; p=d['meshes'][n['mesh']]['primitives'][0]; q=acc(p['attributes']['POSITION'])/32767.0*np.array(n['scale'])+np.array(n['translation'])
    V=[(x,-z,y) for x,y,z in q]                                  # blender: x, depth, up
    me=bpy.data.meshes.new(n['name']); me.from_pydata(V,[],acc(p['indices']).reshape(-1,3).tolist()); o=bpy.data.objects.new(n['name'],me); S.collection.objects.link(o)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.004); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def mod(o,t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,b) for a,b in k.items()]; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=t)
def fb(v,o=3): return noise.fractal(v,1.0,2.0,o)
hat,nose,band=load(42),load(47),load(38)
# --- hat: smooth the felt, set the front of the brim level with where he walks
for v in hat.data.vertices:
    x,y=v.co.x-133,v.co.y-6; r=math.hypot(x,y)
    if v.co.z<-24.2 and r>2.45:
        a=math.atan2(-y,x); f=max(0,math.sin(a))*max(0,min(1,(r-2.45)/0.4)); v.co.z-=f*(0.27-0.30*x/3.8*(1 if x>0 else 0.35))
mod(hat,'SUBSURF',levels=1)
for v in hat.data.vertices: v.co+=v.normal*0.018*fb(v.co*1.6)
bvh=lambda o:BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
HB=bvh(hat)
def surf(x,y,frm): h=HB.ray_cast(Vector((x,y,frm)),Vector((0,0,-1))); return h[0].z if h[0] else None
# --- snow settled on it
def ico(c,r,s):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(c)@Matrix.Diagonal((*s,1))); o=bpy.data.objects.new('b',me); S.collection.objects.link(o); return o
def fuse(os,vox,n):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os]; bpy.context.view_layer.objects.active=os[0]; bpy.ops.object.join(); o=os[0]
    mod(o,'REMESH',mode='VOXEL',voxel_size=vox); mod(o,'SMOOTH',factor=0.6,iterations=n); return o
rnd=random.Random(12)
top=[(133+x*.5,6+y*.5) for x in range(-5,6) for y in range(-5,6) if math.hypot(x,y)<=4.6]
zc=max(surf(a,b,-20) or -99 for a,b in top); cx=sum(v.co.x for v in hat.data.vertices if v.co.z>zc-.4)/max(1,sum(1 for v in hat.data.vertices if v.co.z>zc-.4)); cy=sum(v.co.y for v in hat.data.vertices if v.co.z>zc-.4)/max(1,sum(1 for v in hat.data.vertices if v.co.z>zc-.4))
R=max(math.hypot(v.co.x-cx,v.co.y-cy) for v in hat.data.vertices if v.co.z>zc-.35)
print('crown top',zc,'centre',cx,cy,'R',R)
B=[ico(Vector((cx,cy,-22.42)),1,(R*0.97,R*0.97,0.50))]
for k in range(17):                                            # its edge: slumped over the rim, fatter here, thinner there, hugging the felt
    a=k/17*6.2832+rnd.uniform(-.12,.12); w=rnd.uniform(.40,.62); dr=[.02,.16,.05,0,.22,.10,.03,.34,.12,0,.06,.20,.02,.12,.28,.04,.09][k]; B.append(ico(Vector((cx+(R-.26)*math.cos(a),cy+(R-.26)*math.sin(a),-22.50-dr)),w,(1.25,1.25,.55+dr*.9)))
cap=fuse(B,.07,34)
for v in cap.data.vertices:
    v.co.z+=0.05*fb(Vector((v.co.x*.8,v.co.y*.8,3)))
m=max(v.co.z for v in cap.data.vertices)
for v in cap.data.vertices:
    v.co.z+=-22.0-m+.03
# the brim's drifts: laid along it at the back and sides, following it, never through it
def drift(a0,a1,r0,h,seed):
    q=random.Random(seed); B=[]; n=int(abs(a1-a0)/0.13)+1
    for k in range(n):
        u=k/max(1,n-1); a=a0+(a1-a0)*u; rr=r0+q.uniform(-.12,.12); x=133+rr*math.cos(a); y=6-rr*math.sin(a); z=surf(x,y,-24.35)
        if z is None or z<-26: continue
        w=(.30+.22*math.sin(u*math.pi)**.6)*q.uniform(.85,1.15); B.append(ico(Vector((x,y,z)),w,(1.15,1.15,h/w*math.sin(.25+u*2.64)**.5)))
    o=fuse(B,.06,7)
    for v in o.data.vertices:
        z=surf(v.co.x,v.co.y,-24.3)
        if z is not None and z>-26:
            if v.co.z<z-.05: v.co.z=z-.05
        else: 
            dx=Vector((v.co.x-133,v.co.y-6,0)); s=3.72/max(3.72,dx.length); v.co.x=133+dx.x*s; v.co.y=6+dx.y*s; z=surf(v.co.x,v.co.y,-24.3); v.co.z=max(v.co.z,(z if z and z>-26 else v.co.z)-.05)
    return o
dr=[drift(math.radians(188),math.radians(262),3.15,.26,2),drift(math.radians(285),math.radians(352),3.2,.22,5)]
snow=cap; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [cap]+dr]; bpy.context.view_layer.objects.active=cap; bpy.ops.object.join()
mod(snow,'TRIANGULATE'); mod(snow,'DECIMATE',ratio=min(1,7000/len(snow.data.polygons)))
# --- the carrot: his own, rounded off; the shallow uneven rings a carrot grows with
mod(nose,'SUBSURF',levels=2)
ys=[v.co.y for v in nose.data.vertices]; y0,y1=max(ys),min(ys)
def ring_(u,a): return sum(g*math.exp(-((u-c)/.013)**2)*(.35+.65*max(0,math.cos(a-p))) for c,g,p in ((.10,1,.4),(.19,.7,3),(.27,1,1.8),(.38,.6,5),(.45,1,2.6),(.57,.8,.2),(.68,1,4),(.80,.6,1.5)))
def nu(v): return (y0-v.y)/(y0-y1)
def na(v): return math.atan2(v.z+26.95,v.x-133)
for v in nose.data.vertices: v.co-=v.normal*.035*ring_(nu(v.co),na(v.co))
mod(hat,'TRIANGULATE'); mod(hat,'DECIMATE',ratio=.45); mod(nose,'TRIANGULATE'); mod(nose,'DECIMATE',ratio=.5)
for o in (hat,snow,nose):
    for p in o.data.polygons: p.use_smooth=True
    o.data.update()
SN=bvh(snow)
def col_hat(v,n):
    c=.075*(1+.35*fb(v*2.5)); hit=SN.find_nearest(v)[3]; c*=.55+.45*min(1,hit/.35); return (c,c,c*1.12)
def col_snow(v,n): 
    t=max(0,n.z); g=.93+.05*fb(v*1.2); return tuple(((.60,.75,.97)[i]*(1-t)+(.98,.99,1)[i]*t)*g for i in range(3))
def col_nose(v,n):
    u=nu(v); f=(.95+.12*fb(v*4))*(1-.40*min(1,ring_(u,na(v))))*(1-.12*u); return (min(1,1.0*f),.36*f,.045*f)
for o,f in ((hat,col_hat),(snow,col_snow),(nose,col_nose)):
    ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); o['tris']=0
    for i,v in enumerate(o.data.vertices): ca.data[i].color=(*[max(0,min(1,c)) for c in f(v.co,v.normal)],1)
# --- write back
def put(arr,typ,norm=False):
    global raw
    while len(raw)%4: raw+=b'\0'
    b=arr.tobytes(); d['bufferViews'].append({'buffer':0,'byteOffset':len(raw),'byteLength':len(b)}); raw+=b
    a={'bufferView':len(d['bufferViews'])-1,'componentType':{np.dtype(v):k for k,v in CT.items()}[arr.dtype],'count':len(arr) if arr.ndim>1 else arr.size,'type':typ}
    if norm: a['normalized']=True
    d['accessors'].append(a); return len(d['accessors'])-1
old={c:np.ptp(acc(d['meshes'][d['nodes'][c]['mesh']]['primitives'][0]['attributes']['COLOR_0']),0) for c in (42,47)}; print('old col ranges',old, acc(d['meshes'][47]['primitives'][0]['attributes']['COLOR_0']).mean(0))
for i,o in ((42,hat),(44,snow),(47,nose)):
    mod(o,'TRIANGULATE'); me=o.data; V=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); C=np.array([c.color[:] for c in me.color_attributes['Col'].data])
    V=np.stack([V[:,0],V[:,2],-V[:,1]],1); N=np.stack([N[:,0],N[:,2],-N[:,1]],1); T=np.array([p.vertices[:] for p in me.polygons]); mn,mx=V.min(0),V.max(0); c=(mn+mx)/2; s=(mx-mn)/2
    n=d['nodes'][i]; n['translation']=c.tolist(); n['scale']=s.tolist(); p=d['meshes'][n['mesh']]['primitives'][0]
    uv=np.stack([V[:,0]*.5,V[:,2]*.5+V[:,1]*.5],1).astype(np.float32)
    p['attributes']={'POSITION':put(np.round((V-c)/s*32767).astype(np.int16),'VEC3',True),'NORMAL':put(np.round(N*127).astype(np.int8),'VEC3',True),'TEXCOORD_0':put(uv,'VEC2'),'COLOR_0':put(np.round(C*255).astype(np.uint8),'VEC4',True)}
    p['indices']=put(T.astype(np.uint16).ravel(),'SCALAR'); print(n['name'],len(V),len(T))
# drop orphaned data
used=sorted({x for m in d['meshes'] for p in m['primitives'] for x in [p['indices'],*p['attributes'].values()]}); nr=bytearray(); na_=[]; nb=[]; mp={}
for x in used:
    a=dict(d['accessors'][x]); bv=dict(d['bufferViews'][a['bufferView']]); o=bv.get('byteOffset',0); by=raw[o:o+bv['byteLength']]
    while len(nr)%4: nr+=b'\0'
    bv['byteOffset']=len(nr); nr+=by; a['bufferView']=len(nb); nb.append(bv); mp[x]=len(na_); na_.append(a)
for m in d['meshes']:
    for p in m['primitives']: p['indices']=mp[p['indices']]; p['attributes']={k:mp[v] for k,v in p['attributes'].items()}
d['accessors'],d['bufferViews']=na_,nb
src=json.load(open(F))['buffers'][0]; print({k:(v if k!='uri' else v[:45]) for k,v in src.items()},len(nr))
d['buffers'][0]=dict(src,uri=src['uri'].split(',',1)[0]+','+base64.b64encode(zlib.compress(bytes(nr),9)).decode())
if src.get('byteLength')!=None: d['buffers'][0]['byteLength']=len(nr) if src['byteLength']>1.3e6 else src['byteLength']
json.dump(d,open('/home/claude/work/wn_props.json','w'),separators=(',',':'))
