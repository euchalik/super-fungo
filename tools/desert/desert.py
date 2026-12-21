"""Sonoran desert at sunset, rendered in Blender (Cycles) as a wide panorama for the Cactus Sunset backdrop.
Refs: Saguaro National Park / Tucson Mountains sunset photos (NPS via Wikimedia Commons; ref_saguaro_sunsets.jpg): the sun
just down behind ranges that go blue-violet with distance, cloud bands lit orange from below, saguaros and scrub black
against the bright horizon. Camera: equirectangular strip, 120 deg wide."""
import bpy, bmesh, numpy as np, math, sys, mathutils
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
RW=int(args[0]) if args else 1536; SAMP=int(args[1]) if len(args)>1 else 16; OUT=args[2] if len(args)>2 else '/home/claude/desert/pano_test.png'
HF=96.0; RH=int(RW/3.2)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMP; sc.cycles.use_denoising=True
sc.render.resolution_x=RW; sc.render.resolution_y=RH; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=-0.6
rng=np.random.default_rng(7)
# ---- terrain: a heightfield over the view sector, distance spaced so near and far get the same detail on screen ----
NA,ND=1500,720
az=np.radians(np.linspace(-75,75,NA)); dist=np.concatenate([np.geomspace(2,900,240),np.linspace(950,45000,880)]); ND=len(dist)
A,D=np.meshgrid(az,dist)
X=D*np.sin(A); Y=D*np.cos(A)
def fbm(x,y,oct,base,seed,ridged=False):
    r=np.random.default_rng(seed); h=np.zeros_like(x); amp=1.0; f=base; tot=0
    for k in range(oct):
        th=r.uniform(0,np.pi); ph=r.uniform(0,6.28,2)
        u=x*np.cos(th)+y*np.sin(th); v=-x*np.sin(th)+y*np.cos(th)
        s=np.sin(u*f+ph[0])*np.cos(v*f*0.7+ph[1])
        h+= (1-np.abs(s))**2*amp if ridged else s*amp; tot+=amp; amp*=0.5; f*=2.03
    return h/tot
H=np.zeros_like(X)
# the desert floor rises gently away; small swells
H+= 2.5*fbm(X,Y,5,1/120,1)+5*fbm(X,Y,3,1/900,2)*np.clip((D-60)/600,0,1)+D*0.003
# ranges: each a band in distance whose crest wanders, ridged rock
for (d0,width,top,seed) in [(2000,700,110,11),(6500,1800,640,12),(14000,3500,2000,13),(30000,7000,5200,14)]:
    crest=d0*(1+0.18*fbm(A*40,A*0,3,1.0,seed+50))
    band=np.exp(-((D-crest)/width)**2)
    m=band>0.02; prof=np.zeros_like(X); crag=np.zeros_like(X)
    from mathutils import noise as MN, Vector as MV
    sx=1/(width*1.8); off=seed*37.1
    prof[m]=np.array([MN.ridged_multi_fractal(MV((x*sx+off,y*sx,0.3*seed)),0.9,2.1,7,1.0,2.2) for x,y in zip(X[m],Y[m])])
    prof=np.clip(prof/ (prof[m].max() if m.any() else 1),0,1)
    peaks=0.55+0.45*fbm(A*30,A*0,3,1.0,seed+70)
    crag[m]=np.array([MN.noise(MV((x*sx*6+off,y*sx*6,1.7))) for x,y in zip(X[m],Y[m])])*0.5+0.5
    H=np.maximum(H, H+band*top*peaks*(0.12+1.0*prof**1.6))
H-=14.0   # camera up on a low rise, 14 m over the floor, looking out across it
bm=bmesh.new(); vs=[bm.verts.new((X.flat[i],Y.flat[i],H.flat[i])) for i in range(X.size)]
for j in range(ND-1):
    for i in range(NA-1):
        a=j*NA+i; bm.faces.new((vs[a],vs[a+1],vs[a+NA+1],vs[a+NA]))
me=bpy.data.meshes.new('terrain'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth=True
ter=bpy.data.objects.new('terrain',me); sc.collection.objects.link(ter)
def mat(name,col,rough=0.9,noisecol=None,sc_=40.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=rough
    if noisecol:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=8
        cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*col,1); cr.color_ramp.elements[1].color=(*noisecol,1)
        nt.links.new(n.outputs['Fac'],cr.inputs['Fac']); nt.links.new(cr.outputs['Color'],bs.inputs['Base Color'])
    else: bs.inputs['Base Color'].default_value=(*col,1)
    return m
# rock and desert floor: warm brown, darker rocky ranges (geometry-space noise so it reads at every distance)
tm=mat('ground',(0.075,0.05,0.036),0.95,(0.17,0.105,0.07),0.004); ter.data.materials.append(tm)
_nt=tm.node_tree; _b=_nt.nodes.new('ShaderNodeBump'); _n2=_nt.nodes.new('ShaderNodeTexNoise'); _n2.inputs['Scale'].default_value=0.08; _n2.inputs['Detail'].default_value=14; _n2.inputs['Roughness'].default_value=0.75
_b.inputs['Strength'].default_value=0.6; _nt.links.new(_n2.outputs['Fac'],_b.inputs['Height']); _nt.links.new(_b.outputs['Normal'],_nt.nodes['Principled BSDF'].inputs['Normal'])
# ---- plants: saguaros, palo verde, creosote and bursage, scattered out over the floor ----
def saguaro_mesh(h,seed):
    r=np.random.default_rng(seed); bm=bmesh.new()
    def column(base,top,rad):
        n=14; rings=10; prev=None
        for k in range(rings+1):
            t=k/rings; p=base+(top-base)*t; rr=rad*(1.0 if t<0.85 else math.sqrt(max(0.02,1-((t-0.85)/0.15)**2)))
            ring=[]
            for j in range(n):
                a=j/n*6.283; rib=1+0.07*math.cos(a*n/2*2/1)  # ribs
                ring.append(bm.verts.new((p[0]+math.cos(a)*rr*rib, p[1]+math.sin(a)*rr*rib, p[2])))
            if prev:
                for j in range(n): bm.faces.new((prev[j],prev[(j+1)%n],ring[(j+1)%n],ring[j]))
            prev=ring
        c=bm.verts.new(tuple(top+np.array([0,0,rad*0.2])))
        for j in range(n): bm.faces.new((prev[j],prev[(j+1)%n],c))
    R=0.22+0.03*h/10; column(np.array([0,0,-0.3]),np.array([0,0,h]),R)
    for k in range(r.integers(0,4)):
        a=r.uniform(0,6.28); z=h*r.uniform(0.35,0.6); L=r.uniform(0.5,0.9); up=h*r.uniform(0.2,0.35)
        d=np.array([math.cos(a),math.sin(a),0])
        column(d*R*0.5+np.array([0,0,z]), d*L+np.array([0,0,z+0.3]), R*0.7)
        column(d*L+np.array([0,0,z+0.1]), d*L+np.array([0,0,z+up]), R*0.72)
    me=bpy.data.meshes.new('sag%d'%seed); bm.to_mesh(me); bm.free(); return me
cactus=mat('cactus',(0.035,0.05,0.025),0.7); scrub=mat('scrub',(0.035,0.033,0.018),0.95); wood=mat('pv',(0.06,0.075,0.03),0.9)
SAG=[saguaro_mesh(h,s) for s,h in enumerate([8,9.5,11,12.5,7,10])]
for m in SAG: m.materials.append(cactus)
def bush_mesh(seed,rad,hh):
    r=np.random.default_rng(seed); bm=bmesh.new()
    for k in range(7):
        c=r.normal(0,rad*0.35,3); c[2]=abs(c[2])*0.6+hh*0.4
        bmesh.ops.create_icosphere(bm,subdivisions=2,radius=rad*r.uniform(0.35,0.6),matrix=mathutils.Matrix.Translation(c)@mathutils.Matrix.Diagonal((1,1,hh/rad*0.8,1)))
    for v in bm.verts: v.co+=mathutils.Vector(r.normal(0,rad*0.05,3))
    me=bpy.data.meshes.new('b%d'%seed); bm.to_mesh(me); bm.free(); return me
BUSH=[bush_mesh(s,1.0,0.9) for s in range(4)]
for m in BUSH: m.materials.append(scrub)
PV=[bush_mesh(10+s,3.0,2.2) for s in range(3)]
for m in PV: m.materials.append(wood)
from scipy.interpolate import RegularGridInterpolator
Hi=RegularGridInterpolator((dist,az),H,bounds_error=False,fill_value=None)
CL=[(math.exp(rng.uniform(math.log(100),math.log(5000))), rng.uniform(-60,60)) for _ in range(70)]
def place(meshes,n,dmin,dmax,smin,smax,rangeband=True,clump=False):
    obs=0
    for i in range(n):
        if clump:
            cd,ca=CL[rng.integers(len(CL))]; d=cd*math.exp(rng.normal(0,0.25)); a=math.radians(ca+rng.normal(0,2.5)*400/cd*3)
            if not (dmin<d<dmax): continue
        else:
            d=math.exp(rng.uniform(math.log(dmin),math.log(dmax))); a=math.radians(rng.uniform(-64,64))
        z=float(Hi((d,a)))
        if z>40 and rangeband: continue     # not up on the ranges' cliffs (only the near hills)
        o=bpy.data.objects.new('p',meshes[rng.integers(len(meshes))]); o.location=(d*math.sin(a),d*math.cos(a),z-0.2)
        s=rng.uniform(smin,smax); o.scale=(s,s,s*rng.uniform(0.9,1.1)); o.rotation_euler=(0,0,rng.uniform(0,6.28)); sc.collection.objects.link(o); obs+=1
    return obs
print('saguaros',place(SAG,700,120,5000,0.7,1.2,clump=True)+place(SAG,14,45,120,0.9,1.1))
print('bushes',place(BUSH,6000,20,3000,0.5,1.3))
for o in bpy.data.objects: pass
print('palo verde',place(PV,500,90,4000,0.7,1.3))
# ---- sky: Nishita, the sun just down behind the ranges a little left of the middle ----
w=bpy.data.worlds.new('sky'); sc.world=w; w.use_nodes=True; nt=w.node_tree
sky=nt.nodes.new('ShaderNodeTexSky'); sky.sky_type='MULTIPLE_SCATTERING'
SUN_EL=math.radians(0.9); SUN_AZ=math.radians(-18)
sky.sun_elevation=SUN_EL; sky.sun_rotation=SUN_AZ; sky.air_density=2.2; sky.aerosol_density=1.6; sky.ozone_density=1.0; sky.sun_size=math.radians(0.6); sky.sun_intensity=1.0
nt.links.new(sky.outputs['Color'], nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value=0.9
sun=bpy.data.lights.new('sun','SUN'); sun.energy=0.7; sun.color=(1.0,0.55,0.30); sun.angle=math.radians(1.0)
so=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so)
dvec=mathutils.Vector((math.sin(SUN_AZ)*math.cos(SUN_EL), math.cos(SUN_AZ)*math.cos(SUN_EL), math.sin(SUN_EL)))
so.rotation_euler=(-dvec).to_track_quat('-Z','Y').to_euler()
# ---- clouds: a high thin deck in streaks, lit from underneath by the low sun ----
cm=bpy.data.materials.new('cloud'); cm.use_nodes=True; ct=cm.node_tree; ct.nodes.clear()
outn=ct.nodes.new('ShaderNodeOutputMaterial'); mix=ct.nodes.new('ShaderNodeMixShader'); tr=ct.nodes.new('ShaderNodeBsdfTransparent')
em=ct.nodes.new('ShaderNodeEmission'); df=ct.nodes.new('ShaderNodeBsdfTranslucent'); add=ct.nodes.new('ShaderNodeAddShader')
tc=ct.nodes.new('ShaderNodeTexCoord'); mp=ct.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(0.00005,0.00016,1)
nz=ct.nodes.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value=14; nz.inputs['Roughness'].default_value=0.7
rp=ct.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=0.54; rp.color_ramp.elements[1].position=0.78
ct.links.new(tc.outputs['Object'],mp.inputs['Vector']); ct.links.new(mp.outputs['Vector'],nz.inputs['Vector']); ct.links.new(nz.outputs['Fac'],rp.inputs['Fac'])
em.inputs['Color'].default_value=(1.0,0.50,0.30,1); em.inputs['Strength'].default_value=1.6
df.inputs['Color'].default_value=(1,0.8,0.7,1)
ct.links.new(em.outputs[0],add.inputs[0]); ct.links.new(df.outputs[0],add.inputs[1])
ct.links.new(rp.outputs['Color'],mix.inputs['Fac']); ct.links.new(tr.outputs[0],mix.inputs[1]); ct.links.new(add.outputs[0],mix.inputs[2]); ct.links.new(mix.outputs[0],outn.inputs['Surface'])
cl=bpy.data.meshes.new('clouds'); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=60000); bm.to_mesh(cl); bm.free()
co=bpy.data.objects.new('clouds',cl); co.location=(0,40000,2600); co.scale=(2.2,0.6,1); co.rotation_euler=(0,0,math.radians(8)); sc.collection.objects.link(co); cl.materials.append(cm); co.visible_shadow=False; co.hide_render=True   # (the game paints its own sky)
# ---- the air: a slab of thin dusty air up to 1.5 km, glowing toward the sun, hiding the far ranges' feet ----
vm=bpy.data.materials.new('air'); vm.use_nodes=True; vt=vm.node_tree; vt.nodes.remove(vt.nodes['Principled BSDF'])
pv=vt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value=0.000042; pv.inputs['Anisotropy'].default_value=0.65; pv.inputs['Color'].default_value=(1.0,0.78,0.70,1)
vt.links.new(pv.outputs[0], vt.nodes['Material Output'].inputs['Volume'])
am=bpy.data.meshes.new('air'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0); bm.to_mesh(am); bm.free()
ao=bpy.data.objects.new('air',am); ao.scale=(120000,120000,1500); ao.location=(0,30000,600); sc.collection.objects.link(ao); am.materials.append(vm)
sc.cycles.volume_bounces=1
# ---- camera ----
cam=bpy.data.cameras.new('cam'); cam.type='PERSP'; cam.sensor_fit='HORIZONTAL'; cam.angle=math.radians(HF); cam.shift_y=0.10; cam.clip_start=0.5; cam.clip_end=200000
co_=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co_); sc.camera=co_
co_.location=(0,0,0); co_.rotation_euler=(math.radians(90),0,0)
# ---- haze: mix toward the sky behind by the mist pass, so ranges go blue-violet with distance ----
vl=sc.view_layers[0]; vl.use_pass_mist=True; vl.use_pass_environment=True
w.mist_settings.start=300; w.mist_settings.depth=45000; w.mist_settings.falloff='LINEAR'
T=bpy.data.node_groups.new('C','CompositorNodeTree'); sc.compositing_node_group=T
T.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=T.nodes.new('CompositorNodeRLayers'); go=T.nodes.new('NodeGroupOutput')
mm=T.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=1.0
tint=T.nodes.new('ShaderNodeMixRGB'); tint.blend_type='MULTIPLY'; tint.inputs['Color2'].default_value=(0.55,0.45,0.72,1); tint.inputs['Factor'].default_value=0.85
mx=T.nodes.new('ShaderNodeMixRGB')
T.links.new(rl.outputs['Mist'],mm.inputs[0]); T.links.new(mm.outputs[0],mx.inputs['Factor'])
T.links.new(rl.outputs['Image'],mx.inputs['Color1']); mx.inputs['Color2'].default_value=(0.62,0.33,0.36,1)   # the game sky's colour low on the horizon (linear)
sa=T.nodes.new('CompositorNodeSetAlpha'); T.links.new(mx.outputs[0],sa.inputs['Image']); T.links.new(rl.outputs['Alpha'],sa.inputs['Alpha'])
T.links.new(sa.outputs[0],go.inputs['Image'])
sc.render.film_transparent=True; sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
bpy.ops.render.render(write_still=True); print('rendered',RW,RH,OUT)
