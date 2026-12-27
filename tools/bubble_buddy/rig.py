# Bubble Buddy on the embers' rig (Blender): body, two feet, two eyes that shut (solid caps of their own). Clips: the embers' pauses, plus swim, float, leap.
# Clips keyed in Blender with the dust bunny's names and lengths: sleep, idle, wake, walk. Out: models/bd_flame.json, bd_coal.json
import bpy,numpy as np,sys,math,json,base64,zlib
from mathutils import Matrix,Vector
n=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f'/home/claude/work/buddy/{n}_lo.blend'); C=bpy.context; sc=C.scene; o=bpy.data.objects[n]; C.view_layer.objects.active=o; o.select_set(True)
for _ in range(4):
    break
    d=o.modifiers.new('d','DECIMATE'); d.ratio=12500/len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
me=o.data; P=np.array([v.co[:] for v in me.vertices]); K=np.zeros(len(P)*4,np.float32); me.color_attributes['col'].data.foreach_get('color',K); K=K.reshape(-1,4); EM=K[:,3]<.5; K=K[:,:3]
# size: the little dust bunny's 0.62 tiles (the flame's point rises a touch over it, so the two have the same body and eyes)
HT=.74; z0=P[:,2].min(); s=HT/(P[:,2].max()-z0); P=np.c_[P[:,0]-(P[:,0].min()+P[:,0].max())/2,P[:,1]-(P[:,1].min()+P[:,1].max())/2,P[:,2]-z0]*s; me.vertices.foreach_set('co',P.ravel()); me.update()
raw=[(x,z,a,b) for x,z,a,b in np.load('/home/claude/work/buddy/eyes.npy')]; cx0=0
xs=np.array([v.co[:] for v in me.vertices])
E_=[((x)*s,(z-z0)*s,a*s,b*s) for x,z,a,b in raw]
legz=(-.60-z0)*s
ar=bpy.data.armatures.new('rig'); ao=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ao); bpy.ops.object.select_all(action='DESELECT'); ao.select_set(True); C.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
def bone(nm,h,t,par=None):
    b=ar.edit_bones.new(nm); b.head=h; b.tail=t; b.roll=0
    if par: b.parent=ar.edit_bones[par]
    return b
body=bone('body',(0,0,legz*.9),(0,0,legz*.9+.2)); lx=.32*s
fr=P[(P[:,2]<legz*.5)]; ly=(fr[:,1].min()+fr[:,1].max())/2
bone('leg.L',(lx,ly+.02,legz*1.15),(lx,ly+.02,0)); bone('leg.R',(-lx,ly+.02,legz*1.15),(-lx,ly+.02,0))
bv=[]
for nm,(x,z,a,b) in zip(('eye.R','eye.L'),E_):
    q=EM&(np.abs(P[:,0]-x)<a*.6)&(np.abs(P[:,2]-z)<b*.6)&(P[:,1]<0); y=P[q][:,1].mean(); bone(nm,(x,y,z),(x,y-.05,z),'body')
if n=='flame': bone('tip',(0,0,HT*.68),(0,0,HT),'body')
bpy.ops.object.mode_set(mode='OBJECT')
NB=['body','leg.L','leg.R','eye.L','eye.R']+(['tip'] if n=='flame' else [])
W=np.zeros((len(P),len(NB))); ss=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
low=1-ss(legz*.80,legz*1.25,P[:,2]); side=P[:,0]>0
W[:,1]=low*side; W[:,2]=low*~side; W[:,0]=1-low
W[EM]=0; W[EM&(P[:,0]<0),4]=1; W[EM&(P[:,0]>=0),3]=1
if n=='flame': w=ss(HT*.66,HT*.95,P[:,2]); W[:,5]=W[:,0]*w; W[:,0]*=1-w
W/=W.sum(1,keepdims=True)
for i,b in enumerate(NB):
    g=o.vertex_groups.new(name=b); 
    for v in np.flatnonzero(W[:,i]>.004): g.add([int(v)],float(W[v,i]),'REPLACE')
o.parent=ao; m=o.modifiers.new('a','ARMATURE'); m.object=ao
# ---- clips, keyed on the bones (Blender): places in armature axes
PB=ao.pose.bones
for b in PB: b.rotation_mode='XYZ'
def key(f,bn,loc=(0,0,0),rot=(0,0,0),scl=(1,1,1)):   # loc/rot/scale given in world axes about the bone's head
    b=PB[bn]; R=b.bone.matrix_local.to_3x3(); T=Matrix.Translation(b.bone.head_local); D=Matrix.Translation(Vector(loc))@T@(Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X')@Matrix.Diagonal((*scl,1)))@T.inverted()
    M=b.bone.matrix_local.inverted()@D@b.bone.matrix_local; b.matrix_basis=M
    for p in ('location','rotation_euler','scale'): b.keyframe_insert(p,frame=f)
CL={}
def clip(nm,N,fps,fn,loop=True):
    a=bpy.data.actions.new(nm); ao.animation_data_create(); ao.animation_data.action=a
    for f in range(0,N+1,1): 
        t=f/N if loop else f/(N-1) if N>1 else 0
        if not loop and f>=N: break
        fn(f,t)
    a.use_fake_user=True; CL[nm]=(N,fps,a)
pi2=2*math.pi; S=math.sin; Co=math.cos
def eyes(f,k):   # shut: squashed flat along the lid line
    for e in ('eye.L','eye.R'): key(f,e,scl=(1+.06*(1-k),1,max(.10,k)))
def tip(f,sx,sy=0,h=1):
    if n=='flame': key(f,'tip',rot=(sy,sx,0),scl=(1,1,h))
def slp(f,t):
    b=S(t*pi2); q=.90+.025*b; drop=-legz*1.02+(1-q)*.0; key(f,'body',loc=(0,0,drop),scl=(1+(1-q)*.55,1+(1-q)*.55,q)); 
    for sd,x in(('leg.L',1),('leg.R',-1)): key(f,sd,loc=(0,-.012,-legz*.80),scl=(1.02,1.02,.30))
    eyes(f,.0); tip(f,.18*S(t*pi2+.6),0,.95+.05*b)
def idl(f,t):
    b=S(t*pi2); key(f,'body',loc=(.004*S(t*pi2),0,0),rot=(0,.035*S(t*pi2),0),scl=(1-.012*b,1-.012*b,1+.02*b)); key(f,'leg.L'); key(f,'leg.R'); u=(t*24)%24; k=1 if not 17<=u<20 else (.35 if u<18 or u>=19 else 0.); eyes(f,k); tip(f,.22*S(t*pi2*2),.1*Co(t*pi2),1+.06*S(t*pi2*3))
def wak(f,t):   # pops up: crouch, spring, land, settle; the eyes snap open on the way
    kf=lambda pts:np.interp(t,[p[0] for p in pts],[p[1] for p in pts]); h=kf([(0,0),(.16,0),(.42,.20),(.66,0),(1,0)]); hh=S(min(1,max(0,(t-.16)/.5))*math.pi)*.20; q=kf([(0,.90),(.14,.74),(.30,1.16),(.46,1.05),(.66,.96),(.74,.82),(.88,1.05),(1,1)]); dr=kf([(0,-legz*1.02),(.14,-legz*1.02),(.24,0),(1,0)]); ld=kf([(0,-legz*.80),(.14,-legz*.80),(.24,0),(1,0)])
    key(f,'body',loc=(0,0,hh+dr),scl=(1+(1-q)*.55,1+(1-q)*.55,q))
    ls=kf([(0,.30),(.14,.30),(.26,1.1),(.66,1),(1,1)])
    for sd in('leg.L','leg.R'): key(f,sd,loc=(0,0,hh+ld),scl=(1.03,1.03,ls),rot=(.5*S(min(1,max(0,(t-.16)/.5))*math.pi),0,0))
    eyes(f,kf([(0,0),(.14,0),(.30,1.14),(.5,1.1),(.7,1),(1,1)])); tip(f,.5*S(t*9)*(1-t),0,kf([(0,.95),(.14,.8),(.34,1.3),(.7,.85),(1,1)]))
def wlk(f,t):   # a quick waddle: the feet swing forward in turn, the body tips over the one it stands on
    a=t*pi2; key(f,'body',loc=(.012*S(a),0,.012*abs(Co(a))),rot=(.06,-.11*S(a),.07*Co(a)),scl=(1,1,1+.03*Co(2*a)))
    for sd,ph in(('leg.L',0),('leg.R',math.pi)):
        u=(t+ph/pi2)%1; 
        if u<.5: y=-.075+.15*(u/.5); z=0; rx=0      # on the floor, sliding back under him
        else: v=(u-.5)/.5; y=.075-.15*(v*v*(3-2*v)); z=.055*S(v*math.pi); rx=-.5*S(v*math.pi)
        key(f,sd,loc=(0,y,z),rot=(rx,0,0))
    eyes(f,1); tip(f,.24*S(a-.9),.28,1)
# ---- the pauses (v1221): each starts and ends standing as in idle, so they fade into one another
kfs=lambda t,pts:float(np.interp(t,[p[0] for p in pts],[p[1] for p in pts])); sm=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
def ease(t,pts):   # holds and smooth moves between (time, value) keys
    for (t0,v0),(t1,v1) in zip(pts,pts[1:]):
        if t<=t1: return v0+(v1-v0)*sm((t-t0)/(t1-t0))
    return pts[-1][1]
def lok(f,t):   # looks one way, blinks, looks the other, leans in, back
    y=ease(t,[(0,0),(.10,.75),(.34,.75),(.46,-.80),(.80,-.80),(.92,0),(1,0)]); ln=ease(t,[(0,0),(.52,0),(.62,.16),(.74,.16),(.84,0),(1,0)]); dip=.05*(S(sm(t/.10)*math.pi)+S(sm((t-.34)/.12)*math.pi)+S(sm((t-.80)/.12)*math.pi)); b=S(t*pi2*3)
    key(f,'body',loc=(-.01*y,0,-.10*dip),rot=(ln,-.07*y,y),scl=(1+.5*dip-.008*b,1+.5*dip-.008*b,1-dip+.014*b)); key(f,'leg.L',rot=(0,0,.25*y)); key(f,'leg.R',rot=(0,0,.25*y))
    eyes(f,kfs(t,[(0,1),(.03,1),(.06,.1),(.09,1),(.24,1),(.26,.1),(.29,1),(.36,1),(.40,.1),(.44,1),(.60,1.08),(.74,1.08),(.83,1),(.86,.1),(.90,1),(1,1)])); tip(f,-.35*S((t-.03)*pi2*2)*(1-t)+.10*S(t*pi2*5),.1*S(t*pi2*2))
def sit(f,t):   # plops down, feet out in front, sways, nods off, jerks awake, gets up
    d=ease(t,[(0,0),(.07,1),(.90,1),(.97,0),(1,0)]); im=.16*math.exp(-((t-.095)/.02)**2)-.10*math.exp(-((t-.955)/.02)**2); nd=ease(t,[(0,0),(.40,0),(.62,.30),(.70,.34),(.735,-.10),(.80,0),(1,0)]); b=S(t*pi2*3); sw=S(t*pi2*2)*d*(1-min(1,nd*3))
    key(f,'body',loc=(.012*sw,0,-legz*.98*d),rot=(nd,.06*sw,0),scl=(1+.6*im+.05*d-.01*b,1+.6*im+.05*d-.01*b,1-im-.05*d+.018*b))
    for sd,q in(('leg.L',1),('leg.R',-1)):
        w=.22*S(t*pi2*4+q)*d*(1-min(1,nd*3)); key(f,sd,loc=(q*.015*d,-.13*d,-legz*.72*d),rot=(-1.15*d,0,q*(.30*d+w)),scl=(1,1,1-.15*d))
    eyes(f,kfs(t,[(0,1),(.08,1),(.10,.2),(.13,1),(.30,1),(.33,.1),(.36,1),(.44,.8),(.56,.35),(.62,0),(.71,0),(.735,1.15),(.80,1.1),(.84,1),(.86,.1),(.89,1),(1,1)])); tip(f,.22*S(t*pi2*4)*(1-nd),.6*nd,1-.12*max(0,nd)/.34)
def shk(f,t):   # shakes itself off like a wet dog, then a puff-up
    e=S(min(1,t/.72)*math.pi) if t<.72 else 0; pf=S(sm((t-.70)/.30)*math.pi); y=.55*e*S(t*pi2*7); key(f,'body',loc=(0,0,-.02*e),rot=(.12*e,.10*e*Co(t*pi2*7),y),scl=(1+.06*e+.07*pf,1+.06*e+.07*pf,1-.07*e+.07*pf)); key(f,'leg.L',loc=(.012*e,0,0)); key(f,'leg.R',loc=(-.012*e,0,0))
    eyes(f,kfs(t,[(0,1),(.08,.12),(.70,.12),(.78,1.12),(1,1)])); tip(f,-.8*e*S(t*pi2*7-1.1),0,1+.15*pf)
def hop(f,t):   # two happy hops
    h=0;q=1;air=0
    for t0 in(.04,.50):
        u=(t-t0)/.46
        if 0<=u<=1: a_=min(1,max(0,(u-.20)/.56)); h=.17*4*a_*(1-a_); air=S(a_*math.pi); q=kfs(u,[(0,1),(.16,.80),(.30,1.14),(.48,1.04),(.74,.98),(.83,.80),(1,1)])
    key(f,'body',loc=(0,0,h-legz*.35*max(0,1-q)),rot=(0,.10*S(t*pi2)*air,0),scl=(1+(1-q)*.55,1+(1-q)*.55,q))
    for sd,g_ in(('leg.L',1),('leg.R',-1)): key(f,sd,loc=(0,0,h),rot=(.35*air,0,g_*.3*air),scl=(1,1,1-.4*max(0,1-q)))
    eyes(f,1+.12*air); tip(f,.15*S(t*pi2*2),0,1+.25*S(t*pi2*2-.6)*(1 if .04<t<.98 else 0))
def swm(f,t):   # upright in the water, leaning into it, the feet kicking behind in turn
    a=t*pi2; key(f,'body',loc=(.010*S(a),0,.018*S(2*a)),rot=(.20+.04*S(2*a),.09*S(a),.08*S(a)),scl=(1-.015*S(2*a),1-.015*S(2*a),1+.03*S(2*a)))
    for sd,ph in(('leg.L',0),('leg.R',math.pi)): key(f,sd,loc=(0,.05,.01+.02*S(a+ph)),rot=(.75+.60*S(a+ph),0,0))
    eyes(f,kfs(t,[(0,1),(.80,1),(.84,.1),(.90,1),(1,1)]))
def flt(f,t):   # lies back and drifts, feet up in front, eyes slowly shutting and opening
    a=t*pi2; key(f,'body',loc=(.012*S(a),.02,.012*S(2*a)),rot=(-.42+.05*S(a),.08*S(a+.8),0),scl=(1+.012*S(2*a),1+.012*S(2*a),1-.02*S(2*a)))
    for sd,q in(('leg.L',1),('leg.R',-1)): key(f,sd,loc=(q*.015,-.10,.05+.012*S(2*a+q)),rot=(-1.25+.18*S(2*a+q*1.2),0,q*.22))
    eyes(f,kfs(t,[(0,1),(.20,.9),(.32,.35),(.38,0),(.62,0),(.70,.5),(.76,1),(1,1)]))
def lep(f,t):   # one leap, start to landing: stretched on the way up, tucked at the top, reaching down
    q=kfs(t,[(0,.80),(.10,1.20),(.32,1.08),(.50,.95),(.72,1.02),(.90,1.10),(1,1.04)]); rx=ease(t,[(0,.2),(.12,.75),(.34,.55),(.55,-.75),(.78,-.35),(1,0)]); lz=ease(t,[(0,0),(.3,-.02),(.55,.07),(.8,.01),(1,-.01)])
    key(f,'body',rot=(ease(t,[(0,.18),(.3,-.16),(.6,.10),(1,.05)]),0,0),scl=(1+(1-q)*.5,1+(1-q)*.5,q))
    for sd,g_ in(('leg.L',1),('leg.R',-1)): key(f,sd,loc=(0,0,lz),rot=(rx+.12*g_,0,g_*.18*S(t*math.pi)))
    eyes(f,kfs(t,[(0,1),(.10,1.14),(.85,1.10),(1,1)]))
clip('swim',24,20,swm); clip('float',60,15,flt); clip('leap',22,22,lep)
clip('look',54,18,lok); clip('sit',84,18,sit); clip('shake',30,24,shk); clip('hop',26,24,hop)
clip('sleep',24,12,slp); clip('idle',24,12,idl); clip('wake',16,24,wak,False); clip('walk',12,24,wlk)
# ---- out: game axes are x forward (-Y here), y up, z = -X
G=Matrix(((0,-1,0,0),(0,0,1,0),(-1,0,0,0),(0,0,0,1))); Gi=G.inverted(); Gn=np.array(G)[:3,:3]
me.calc_loop_triangles(); T=np.array([t.vertices[:] for t in me.loop_triangles]); Nn=np.array([v.normal[:] for v in me.vertices]); gp=P@Gn.T; gn=Nn@Gn.T
col=np.clip(K,0,1); # the picture's own values (already as he sees them)
# soft darkening where it closes in on itself (under the body, between the feet, the cracks of the coal)
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons(P.tolist(),T.tolist()); rg=np.random.default_rng(1); dirs=rg.normal(size=(40,3)); dirs/=np.linalg.norm(dirs,axis=1,keepdims=True); ao_=np.ones(len(P))
for i in range(len(P)):
    q=Vector(P[i])+Vector(Nn[i])*.004; h=0;c=0
    for d in dirs:
        if d@Nn[i]<=.1: continue
        c+=1; r=bv.ray_cast(q,Vector(d),.12); h+=r[0] is not None
    ao_[i]=1-.75*h/max(1,c)
ao_=np.where(EM,0,1)   # the fourth channel here: 0 = eye (solid), 1 = bubble
ps=float(np.abs(gp).max()/32000); z=lambda a:base64.b64encode(zlib.compress(a.tobytes(),9)).decode()
top=np.argsort(-W,1)[:,:4]; w4=np.take_along_axis(W,top,1); w4/=w4.sum(1,keepdims=True); wi=np.floor(w4*255+.5).astype(int); wi[:,0]+=255-wi.sum(1)
F=dict(pos=np.round(gp/ps).astype(np.int16),nrm=np.round(gn*127).astype(np.int8),col=np.c_[np.round(col*255),np.round(ao_*255)].astype(np.uint8),idx=T.astype(np.uint16),sj=top.astype(np.uint8),sw=wi.astype(np.uint8))
mesh=dict(n=len(P),q=1,ps=ps,i32=False,z=1); 
for k,a in F.items(): mesh[k]=z(a); mesh['L_'+k]=a.nbytes
clips={}
for nm,(N,fps,a) in CL.items():
    ao.animation_data.action=a
    if hasattr(ao.animation_data,'action_slot') and a.slots: ao.animation_data.action_slot=a.slots[0]
    out=[]
    for f in range(N):
        sc.frame_set(f); C.view_layer.update()
        for b in NB: pb=PB[b]; M=G@pb.matrix@pb.bone.matrix_local.inverted()@Gi; out.append(np.array(M).T.ravel())
    A=np.array(out,np.float16); clips[nm]=dict(fps=fps,n=N,h=1,m=z(A),L=A.nbytes)
json.dump(dict(bones=NB,mesh=mesh,clips=clips),open(f'/home/claude/super-fungo/models/bd_{n}.json','w'),separators=(',',':'))
import os; print(n,'verts',len(P),'tris',len(T),'KB',os.path.getsize(f'/home/claude/super-fungo/models/bd_{n}.json')//1024,'legz',round(legz,3),'eyes',np.round(E_,3).tolist())
bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/work/buddy/{n}_rig.blend')
# ---- a look at every clip
mt=bpy.data.materials.new('v'); mt.use_nodes=True; nt=mt.node_tree; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='col'; v=me.color_attributes['col']; v.data.foreach_set('color',np.c_[np.clip(K,0,1)**2.2,np.ones(len(K))].astype(np.float32).ravel()); nt.links.new(at.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6; me.materials.clear(); me.materials.append(mt); at2=nt.nodes.new('ShaderNodeMix'); fr=nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.35; ev=me.attributes.new('ey','FLOAT','POINT'); ev.data.foreach_set('value',EM.astype(np.float32)); en=nt.nodes.new('ShaderNodeAttribute'); en.attribute_name='ey'; ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MAXIMUM'; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=.8; mu.inputs[2].default_value=.12; nt.links.new(fr.outputs['Facing'],mu.inputs[0]); nt.links.new(mu.outputs[0],ad.inputs[0]); nt.links.new(en.outputs['Fac'],ad.inputs[1]); nt.links.new(ad.outputs[0],nt.nodes['Principled BSDF'].inputs['Alpha'])
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.72,.78,1); L=bpy.data.lights.new('l','SUN'); L.energy=3; l=bpy.data.objects.new('l',L); l.rotation_euler=(.8,.2,-.5); sc.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=9); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=1.15; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; ctr=Vector((0,0,.40)); a=.55; co.location=ctr+Vector((S(a)*4,-Co(a)*4,.7)); co.rotation_euler=(ctr-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.render.resolution_x=sc.render.resolution_y=240
import os
for i,(nm,f) in enumerate((('idle',4),('look',10),('look',36),('sit',22),('sit',55),('shake',8),('walk',3),('swim',5),('swim',17),('float',5),('float',30),('leap',2),('leap',7),('leap',13),('leap',18))):
    ac=CL[nm][2]; ao.animation_data.action=ac
    if ac.slots: ao.animation_data.action_slot=ac.slots[0]
    sc.frame_set(f); sc.render.filepath=f'/home/claude/work/buddy/r_{n}_{i:02d}.png'; bpy.ops.render.render(write_still=True)
