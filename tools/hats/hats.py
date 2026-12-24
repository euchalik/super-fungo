"""Holiday hats for the baddies (v1202, Eric: "In snow and Christmas level give snails and frogs and porcupines different holiday hats").
snail: a Santa hat on the back of its shell. frog: an elf hat with a bell. porcupine (hedge): reindeer antlers on a headband + a red nose.
Built in Blender: each hat's pieces are lofted/placed as solids, then fused with a voxel remesh + smooth + decimate (no tube joints),
and vertex-coloured by region. Output: rest-pose verts in each critter's model space (x forward, y up, z across) + the bone to ride."""
import bpy, bmesh, numpy as np, math, json
from mathutils import Vector
rng=np.random.default_rng(7)
def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
def mesh_obj(V,F,name):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); return ob
def loft(spine,radii,ns=24,wob=0.0,squash=1.0):
    """rings round a spine (list of 3D points), closed at both ends"""
    spine=np.array(spine,float); V=[];F=[]; n=len(spine)
    for i in range(n):
        t=spine[min(i+1,n-1)]-spine[max(i-1,0)]; t/=np.linalg.norm(t)+1e-9
        a=np.array([0,0,1.0]) if abs(t[2])<0.9 else np.array([1.0,0,0]); u=np.cross(t,a); u/=np.linalg.norm(u); w=np.cross(t,u)
        for j in range(ns):
            th=2*math.pi*j/ns; r=radii[i]*(1+wob*math.sin(3*th+i*0.7))
            V.append(spine[i]+r*(math.cos(th)*u*squash+math.sin(th)*w))
    for i in range(n-1):
        for j in range(ns):
            a=i*ns+j; b=i*ns+(j+1)%ns; F.append((a,b,b+ns,a+ns))
    c0=len(V); V.append(spine[0]); c1=len(V); V.append(spine[-1])
    for j in range(ns): F.append((c0,(j+1)%ns,j)); F.append((c1,(n-1)*ns+j,(n-1)*ns+(j+1)%ns))
    return V,F
def sphere(c,r,name,seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=tuple(c)); o=bpy.context.object; o.name=name; return o
def torus(c,R,r,name):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=48,minor_segments=14,location=tuple(c),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.name=name; return o
def fuse(objs,voxel,smooth=6,ratio=None,name='fused'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.object
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel; bpy.ops.object.modifier_apply(modifier='r')
    m=o.modifiers.new('s','SMOOTH'); m.iterations=smooth; m.factor=0.6; bpy.ops.object.modifier_apply(modifier='s')
    if ratio:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d')
    o.name=name; return o
def grab(o):
    me=o.data; me.calc_loop_triangles() if hasattr(me,'calc_loop_triangles') else None
    bm=bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.normal_update()   # object transforms (a primitive's location/rotation) applied
    V=np.array([v.co[:] for v in bm.verts]); N=np.array([v.normal[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return V,N,F
def fluff(o,amt,scale=40.0):
    """little bumps for fur (white trims, pompoms)"""
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    for v in bm.verts:
        p=v.co; n=(math.sin(p.x*scale)*math.sin(p.y*scale*1.3)*math.sin(p.z*scale*0.9))
        v.co=p+v.normal*amt*(0.5+0.5*n)
    bm.to_mesh(o.data); bm.free()
OUT={}
def place(V,N,org,tilt_z=0.0,tilt_x=0.0,yaw=0.0):
    """hat space (y up, base at origin) -> critter model space at org, tilted"""
    def R(axis,a):
        c,s=math.cos(a),math.sin(a)
        return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis]
    M=R('z',tilt_z)@R('x',tilt_x)@R('y',yaw)
    return V@M.T+np.array(org), N@M.T
def pack(name,V,N,F,C,bone,extra=None):
    d=dict(n=len(V), pos=[round(float(x),4) for x in V.ravel()], nrm=[round(float(x),3) for x in N.ravel()], col=[int(x) for x in (np.clip(C,0,1)*255).ravel()], idx=[int(x) for x in F.ravel()], bone=bone)
    OUT.setdefault(name,[]).append(d)

# ---------------- SANTA HAT (snail, on the back hump of its shell) ----------------
clear()
sp=[]; rr=[]
for t in np.linspace(0,1,26):
    # straight up, then flopping over toward the back (-x) and down
    a=t*1.9
    x=-0.10*math.sin(min(1,t*1.4)*math.pi/2)**2-0.13*max(0,t-0.55)/0.45
    y=0.30*math.sin(min(t,0.75)/0.75*math.pi/2) - 0.10*max(0,t-0.7)/0.3
    sp.append((x,y,0)); rr.append(0.145*(1-t)**0.85+0.012)
V,F=loft(sp,rr,28,wob=0.04); body=mesh_obj(V,F,'body')
tip=np.array(sp[-1]); pom=sphere(tip+np.array([-0.01,-0.02,0]),0.055,'pom')
trim=torus((0,0.012,0),0.148,0.042,'trim')
santa=fuse([body,pom,trim],0.0065,smooth=5,ratio=0.12,name='santa')
fluff(santa,0.0)  # (fluff is colour-only below; geometry stays smooth)
V,N,F=grab(santa)
# colour: white fur round the brim and the pompom, red felt between, with a soft fold shading
C=np.zeros((len(V),4))
dtip=np.linalg.norm(V-tip,axis=1); brim=np.hypot(np.hypot(V[:,0],V[:,2])-0.148, V[:,1]-0.012)<0.06; pomm=dtip<0.072
red=np.array([0.80,0.07,0.08]); white=np.array([0.97,0.96,0.94])
fold=0.88+0.12*np.sin(V[:,1]*40+V[:,0]*25)
C[:,:3]=red*fold[:,None]; C[brim|pomm,:3]=white*(0.9+0.1*rng.random(((brim|pomm).sum(),1)))
C[:,3]=1.0
Vp,Np=place(V,N,(-0.14,0.765,0.0),tilt_z=0.10)
pack('snail',Vp,Np,F,C,'shell')

# ---------------- ELF HAT (frog, between its eyes) ----------------
clear()
sp=[]; rr=[]
for t in np.linspace(0,1,30):
    # tall, then curling back over itself at the tip
    ang=max(0,t-0.45)/0.55*2.4
    x=-0.02*t - 0.10*(1-math.cos(ang))*(t>0.45)
    y=0.36*min(t,0.6)/0.6 + 0.07*math.sin(ang)*(t>0.45)
    sp.append((x,y,0)); rr.append(0.125*(1-t)**1.0+0.010)
V,F=loft(sp,rr,26,wob=0.0); body=mesh_obj(V,F,'body')
tip=np.array(sp[-1]); bell=sphere(tip+np.array([0,-0.035,0]),0.042,'bell')
cuff=torus((0,0.02,0),0.122,0.032,'cuff')
elf=fuse([body,bell,cuff],0.006,smooth=4,ratio=0.12,name='elf')
V,N,F=grab(elf)
C=np.zeros((len(V),4)); C[:,3]=1
green=np.array([0.10,0.55,0.20]); gold=np.array([1.0,0.80,0.25])
C[:,:3]=green*(0.9+0.1*np.sin(V[:,1]*30))[:,None]
cuffm=np.hypot(np.hypot(V[:,0],V[:,2])-0.122, V[:,1]-0.02)<0.045; ang=np.arctan2(V[:,2],V[:,0]); zz=(np.sin(ang*8)>0)            # red-and-white zig-zag points round the cuff
C[cuffm,:3]=np.where(zz[cuffm,None],np.array([0.85,0.10,0.10]),np.array([0.97,0.96,0.94]))
bellm=np.linalg.norm(V-(tip+np.array([0,-0.035,0])),axis=1)<0.05; C[bellm,:3]=gold
Vp,Np=place(V,N,(0.245,0.612,0.0),tilt_z=-0.22)
pack('frog',Vp,Np,F,C,'DEF-spine.010')

# ---------------- REINDEER ANTLERS + RED NOSE (porcupine) ----------------
clear()
objs=[]
# the headband: an arc over the head, across (z), sitting into the spines a little
band=[]; 
for t in np.linspace(-1,1,25):
    a=t*1.25; band.append((0.0, 0.0+0.07*math.cos(a)-0.07, 0.16*math.sin(a)))
V,F=loft(band,[0.022]*len(band),14); objs.append(mesh_obj(V,F,'band'))
for sg in (-1,1):
    z0=0.16*math.sin(0.85)*sg; base=np.array([0.0,0.04,z0])
    main=[base+np.array([-0.02*t, 0.30*t, 0.07*sg*t+0.03*sg*t*t]) for t in np.linspace(0,1,14)]
    V,F=loft(main,[0.030*(1-0.55*t)+0.008 for t in np.linspace(0,1,14)],14); objs.append(mesh_obj(V,F,'ant'))
    for (k,dx,dy,dz,L) in [(0.45,0.10,0.07,0.02,1.0),(0.72,0.07,0.06,0.01,0.8),(0.6,-0.07,0.05,0.03,0.6)]:
        p0=main[int(k*13)]; tine=[p0+np.array([dx,dy,dz*sg])*L*t for t in np.linspace(0,1,9)]
        V,F=loft(tine,[0.02*(1-0.5*t)+0.006 for t in np.linspace(0,1,9)],12); objs.append(mesh_obj(V,F,'tine'))
ant=fuse(objs,0.006,smooth=5,ratio=0.25,name='antlers')
V,N,F=grab(ant)
C=np.zeros((len(V),4)); C[:,3]=1
brown=np.array([0.55,0.36,0.20]); bandc=np.array([0.80,0.10,0.12])
C[:,:3]=brown*(0.85+0.15*np.clip(V[:,1]/0.3,0,1))[:,None]
onband=(V[:,1]<0.03)&(np.abs(V[:,2])<0.2); C[onband,:3]=brown*0.7
Vp,Np=place(V,N,(0.31,0.70,0.0),tilt_z=-0.30)
pack('hedge',Vp,Np,F,C,'DEF-spine.010')
clear()
nose=sphere((0,0,0),0.045,'nose',seg=18); V,N,F=grab(nose)
C=np.zeros((len(V),4)); C[:,3]=1; C[:,:3]=np.array([0.92,0.08,0.08])*(0.8+0.2*np.clip(V[:,1]/0.045,0,1))[:,None]
Vp,Np=place(V,N,(0.49,0.345,0.0))
pack('hedge',Vp,Np,F,C,'DEF-spine.011')
json.dump(OUT,open('/home/claude/hats/bd_hats.json','w'),separators=(',',':'))
print({k:[d['n'] for d in v] for k,v in OUT.items()})
