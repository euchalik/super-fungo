"""geometry -> light at every corner (Cycles, no color) -> what the camera can never see is dropped -> work/mk/out/*.npy"""
import sys,time; sys.path.insert(0,'.'); from lights import *; import world as W, pickle
from mathutils.bvhtree import BVHTree; from mathutils import Vector
SPP=int(sys.argv[1]) if len(sys.argv)>1 else 48; t0=time.time(); fresh(); o=W.build(); DYN=('items','scale','dinobox'); OUT={}; obs={}
base=lambda k:{'floor':'F_floor'}.get(k,k.split('__')[-1].replace('w_',''))
for key,p in o.items():
    m,k=key; OUT[key]=dict(P=p.V,F=p.F,C=p.C,UV=p.UV)
    if k in('fglass','glassd') or k.endswith('glass'): continue
    N=smooth_normals(p.V,p.F); OUT[key]['N']=N; q=p.copy()
    q.V=q.V+N*.004; b=base(k)
    if b=='F_ice': b='F_paint'
    ox=ob(m+'|'+k,q,b); obs[key]=ox
    if m in DYN: ox.location.z=900+300*DYN.index(m)      # moving things: only their own shading, far from the store
for m in bpy.data.materials:
    b=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Normal'].links)]; b.inputs['Metallic'].default_value=0; b.inputs['Roughness'].default_value=.8; b.inputs['Specular IOR Level'].default_value=.2; b.inputs['Emission Strength'].default_value=min(b.inputs['Emission Strength'].default_value,1.2) if 'glow' in m.name else 0
rig(); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=3; sc.cycles.use_denoising=False; sc.cycles.sample_clamp_indirect=4; sc.render.bake.target='VERTEX_COLORS'; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
def bake(keys,kind):
    bpy.ops.object.select_all(action='DESELECT')
    for k in keys: me=obs[k].data; a=me.color_attributes.new('Bake','FLOAT_COLOR','POINT') if 'Bake' not in me.color_attributes else me.color_attributes['Bake']; me.color_attributes.active_color=a; obs[k].select_set(True)
    bpy.context.view_layer.objects.active=obs[keys[0]]; bpy.ops.object.bake(type=kind)
    for k in keys: me=obs[k].data; n=len(me.vertices); a=np.zeros(n*4,np.float32); me.color_attributes['Bake'].data.foreach_get('color',a); OUT[k]['L']=a.reshape(-1,4)[:,:3]
bake([k for k in obs if k[0] not in DYN],'DIFFUSE'); print('light',round(time.time()-t0),'s',flush=True)
for m in DYN:
    ks=[k for k in obs if k[0]==m]; groups={}
    for k in ks: groups.setdefault(k[1].split('__')[0] if m=='items' else m,[]).append(k)
    for i,(g,l) in enumerate(groups.items()):
        for k in l: obs[k].location.x=i*40
    sc.world.light_settings.distance=2.5; bake(ks,'AO')
print('own shade',round(time.time()-t0),'s',flush=True)
pickle.dump(OUT,open('/home/claude/work/mk/out/baked.pkl','wb'))
