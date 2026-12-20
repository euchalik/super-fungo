"""Sunken strongbox in Blender (ref/chest_refs.jpg: 16th-century iron-banded chests, domed lid, rows of rivets, hasp and
side handles), aged under the sea: dark wood, rusty iron, crust and green weed at the foot. Tiles; x wide, y up, z depth.
Parts: base (open box with gold heaped inside), lid (hinged at the back top edge: its pivot at the model origin's back)."""
import bpy, bmesh, numpy as np, math, json
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
W,D,H=1.6,1.0,0.78; T=0.07; R=0.5   # width, depth, box height, wall, lid radius (rise 0.32)
rng=np.random.default_rng(4)
def noise(P,f=7.0): return 0.5+0.25*np.sin(P[:,0]*f*1.3+P[:,1]*f*0.7)+0.25*np.sin(P[:,2]*f*1.1-P[:,0]*f*0.5)
WOOD=np.array([0.30,0.19,0.11]); IRON=np.array([0.22,0.16,0.12]); RUST=np.array([0.45,0.22,0.10]); CRUST=np.array([0.55,0.50,0.42])
def add_box(bm,cx,cy,cz,sx,sy,sz,tag):
    r=bmesh.ops.create_cube(bm,size=1.0); vs=r['verts']
    for v in vs: v.co.x=cx+v.co.x*sx; v.co.y=cy+v.co.y*sy; v.co.z=cz+v.co.z*sz
    for f in {f for v in vs for f in v.link_faces}: f.material_index=tag
def obj(name,bm,colf):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.update()
    P=np.array([v.co[:] for v in me.vertices]); mi=np.zeros(len(P),int)
    for p in me.polygons:
        for vi in p.vertices: mi[vi]=p.material_index
    C=colf(P,mi); ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,c in enumerate(C): ca.data[i].color=(c[0],c[1],c[2],1)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); return ob
def colf(P,mi):
    n=noise(P)[:,None]; C=np.where((mi==0)[:,None], WOOD*(0.75+0.5*n), IRON*(0.8+0.4*n))
    rust=(mi==1)&(noise(P,23)>0.62); C[rust]=RUST*(0.8+0.3*noise(P[rust],5))[:,None]
    gold=(mi==2); C[gold]=np.array([0.95,0.72,0.22])*(0.75+0.35*noise(P[gold],40))[:,None]
    foot=(P[:,1]<0.10)&(mi!=2); C[foot]=C[foot]*0.6+CRUST*0.4
    return C
# ---- base: an open box, its planks, iron corner straps and bands with rivets, handles, hasp plate; gold heaped inside ----
bm=bmesh.new()
add_box(bm,0,T/2,0,W,T,D,0)                                  # floor
add_box(bm,0,H/2,D/2-T/2,W,H,T,0); add_box(bm,0,H/2,-D/2+T/2,W,H,T,0)   # front, back
add_box(bm,W/2-T/2,H/2,0,T,H,D-2*T,0); add_box(bm,-W/2+T/2,H/2,0,T,H,D-2*T,0)
for x in (-0.5,0.0,0.5):                                     # vertical bands front and back
    for z in (D/2+0.012,-D/2-0.012): add_box(bm,x*W*0.9,H/2,z,0.09,H+0.01,0.025,1)
for y in (0.08,H-0.06):                                      # bands round the box
    add_box(bm,0,y,D/2+0.014,W+0.02,0.06,0.02,1); add_box(bm,0,y,-D/2-0.014,W+0.02,0.06,0.02,1)
    add_box(bm,W/2+0.014,y,0,0.02,0.06,D+0.02,1); add_box(bm,-W/2-0.014,y,0,0.02,0.06,D+0.02,1)
for x in np.linspace(-W/2+0.1,W/2-0.1,9):                    # rivets
    for y in (0.08,H-0.06): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=0.022,matrix=__import__('mathutils').Matrix.Translation((x,y,D/2+0.03)))
add_box(bm,0,H-0.13,D/2+0.03,0.16,0.2,0.03,1)                # hasp plate
for s in (1,-1):                                             # side handles: a bar on two lugs
    add_box(bm,s*(W/2+0.05),H*0.62,0,0.03,0.03,0.36,1); add_box(bm,s*(W/2+0.03),H*0.62,0.16,0.05,0.05,0.04,1); add_box(bm,s*(W/2+0.03),H*0.62,-0.16,0.05,0.05,0.04,1)
# gold heap: a mound of coins inside, spilling over the front edge
rng2=np.random.default_rng(9)
import mathutils
for k in range(140):
    x=rng2.uniform(-W/2+0.12,W/2-0.12); z=rng2.uniform(-D/2+0.12,D/2-0.12)
    y=H-0.10+0.16*math.exp(-(x*x/0.35+z*z/0.12))+rng2.uniform(-0.03,0.02)
    m=mathutils.Matrix.Translation((x,y,z))@mathutils.Euler((rng2.uniform(-0.6,0.6),rng2.uniform(0,6.3),rng2.uniform(-0.6,0.6))).to_matrix().to_4x4()
    r=bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=0.055,radius2=0.055,depth=0.012,matrix=m)
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index=2
for k in range(14):   # a few spilled on the front lip and the sand
    x=rng2.uniform(-0.5,0.5); z=D/2+rng2.uniform(0.05,0.35); y=0.015
    r=bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=0.055,radius2=0.055,depth=0.012,matrix=mathutils.Matrix.Translation((x,y,z))@mathutils.Euler((rng2.uniform(-0.3,0.3),0,rng2.uniform(-0.3,0.3))).to_matrix().to_4x4())
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index=2
base=obj('chest_base',bm,colf)
# ---- lid: a half-barrel vault (rise R*0.64), banded, hinged on the back top edge. Built closed, pivot at (0,H,-D/2) ----
bm=bmesh.new(); NA=18
def vault(rad,thick,zs,tag,x0=-W/2,x1=W/2):
    vs=[]
    for k in range(NA+1):
        a=math.pi*k/NA; z=-math.cos(a)*D/2; y=H+math.sin(a)*rad
        vs.append((z,y))
    pts=[]
    for x in (x0,x1):
        for (z,y) in vs: pts.append(bm.verts.new((x,y,z)))
        for (z,y) in vs:
            n=np.array([0,y-H,z]); n=n/ (np.linalg.norm(n)+1e-9); pts.append(bm.verts.new((x,y-n[1]*thick,z-n[2]*thick)))
    M=NA+1
    def q(a,b,c,d): f=bm.faces.new((pts[a],pts[b],pts[c],pts[d])); f.material_index=tag
    for k in range(NA):
        q(k,k+1,2*M+k+1,2*M+k)                       # outer
        q(M+k,2*M+M+k,2*M+M+k+1,M+k+1)               # inner
        q(k,M+k,M+k+1,k+1); q(2*M+k,2*M+k+1,3*M+k+1,3*M+k)   # ends
    q(0,2*M,3*M,M); q(NA,M+NA,3*M+NA,2*M+NA)         # front and back edges
vault(0.32,0.06,None,0)
for x in (-0.68,-0.34,0.0,0.34,0.68): vault(0.335,0.03,None,1,x-0.045,x+0.045)   # iron bands over the vault
for x in (-0.68,-0.34,0.0,0.34,0.68):
    for k in range(1,NA,3):
        a=math.pi*k/NA; bmesh.ops.create_icosphere(bm,subdivisions=1,radius=0.02,matrix=mathutils.Matrix.Translation((x,H+math.sin(a)*0.34,-math.cos(a)*D/2)))
for v in bm.verts: v.co.y-=H; v.co.z+=D/2        # pivot: the back top edge at the origin
lid=obj('chest_lid',bm,colf)
# vault radius in y: squash to a 0.32 rise is built in (rad=0.32 over a half-depth of 0.5): it is elliptical already
out={}
for k,ob in (('base',base),('lid',lid)):
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    for p in me.polygons: p.use_smooth=False
    me.update()
    # flat normals: split verts per face
    P=[];N=[];C=[];I=[]
    cen=np.array([p.center[:] for p in me.polygons]); mis=np.array([p.material_index for p in me.polygons])
    if k=='lid': cen=cen+np.array([0,0.78,-0.5])
    FC=colf(cen,mis)
    for p,fc in zip(me.polygons,FC):
        for vi in p.vertices: P.append(me.vertices[vi].co[:]); N.append(p.normal[:]); C.append(list(fc)+[1])
        I.append((len(P)-3,len(P)-2,len(P)-1))
    out[k]=dict(pos=P,nrm=N,col=C,idx=I)
json.dump(dict(hingeY=0.78,hingeZ=-0.5,parts=out),open('/home/claude/eelshark/chest.json','w'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/eelshark/chest.blend'); print('ok',{k:len(v['idx']) for k,v in out.items()})
