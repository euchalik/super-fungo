"""one evening's light over all of it (Cycles) -> every corner; also the kitchen's reflection, flat. python3.13 bake.py <spp>"""
import sys,pickle,time; from lit import *; import scene as S, food as FD; SPP=int(sys.argv[1]); t0=time.time(); O=S.scene(); print('built',round(time.time()-t0),flush=True); fresh(); evening()
import mathutils
def pt(x,d,u,pw,col=(1,.60,.26),r=.35): l=bpy.data.lights.new('P','POINT'); l.energy=pw; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('P',l); o.location=(x,d,u); bpy.context.scene.collection.objects.link(o)
for x,row in ((152.5,104.8),(154.2,104.2),(156,103.3),(157.8,104.4),(159.5,104.9)): pt(x,.3,112-row+.8,330)
for x,d in zip(FD.VOT,FD.VD): pt(x,d,1.45,240)
area(105,-46,52,380,16,150000,(1,.86,.68),(0,.72,-.70),math.radians(130),'pend'); area(105,30,58,380,8,32000,(1,.80,.56),(0,-.28,-1),math.radians(120),'pend2')
SKIP=('glass','wine','water','flame','strip','lamp','led','screen','oven','votive'); obs={}
for (n,m),d in O.items():
    if m in SKIP: continue
    p=Part(d['P']+d['N']*.004,d['F'],d['C'],UV=d['UV']); o=ob(n+'|'+m,p,m if m in KIND else 'wall',d['N']); obs[(n,m)]=o
for m in bpy.data.materials: b=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Normal'].links)]; b.inputs['Metallic'].default_value=0; b.inputs['Roughness'].default_value=.9; b.inputs['Specular IOR Level'].default_value=.1; b.inputs['Coat Weight'].default_value=0
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=3; sc.cycles.use_denoising=False; sc.cycles.sample_clamp_indirect=3; sc.render.bake.target='VERTEX_COLORS'; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
for o in obs.values(): a=o.data.color_attributes.new('Bake','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a; o.select_set(True)
bpy.context.view_layer.objects.active=next(iter(obs.values())); bpy.ops.object.bake(type='DIFFUSE'); print('baked',round(time.time()-t0),flush=True)
for k,o in obs.items(): n=len(o.data.vertices); a=np.zeros(n*4,np.float32); o.data.color_attributes['Bake'].data.foreach_get('color',a); O[k]['L']=a.reshape(-1,4)[:,:3]
pickle.dump(O,open('/home/claude/work/fe/baked.pkl','wb')); print('done',round(time.time()-t0))
for k,o in obs.items():
    L=O[k]['L']; 
    if k[1] in('top','tile','cab','skin','mash','roll','china','wood','ceil'): print(k,np.round(np.percentile(L.mean(1),[5,50,95]),2))
