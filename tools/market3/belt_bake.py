"""belt.py's groceries -> their own shade (Cycles) -> models/mk3_belt.json; sheet B -> data_mk3.js"""
import sys; sys.path.insert(0,'.'); from belt import *; import glq,gzip,re,base64,io,os
from PIL import Image
fresh(); L=[(k,KIND[k][0]()) for k in KIND]; bpy.ops.wm.read_factory_settings(use_empty=True); MT.clear(); m0=bpy.data.materials.new('m'); obs=[]
for i,(k,l) in enumerate(L):
    for j,q in enumerate(l):
        if not len(q['F']): continue
        me=bpy.data.meshes.new('%s%d'%(k,j)); me.from_pydata((q['P']+q['N']*.004+[i*30,0,0]).tolist(),[],q['F'].tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(q['N'].tolist()); a=me.color_attributes.new('Bake','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a; me.materials.append(m0); o=bpy.data.objects.new(me.name,me); bpy.context.scene.collection.objects.link(o); obs.append((o,q,k))
    g=bpy.data.meshes.new('g'); g.from_pydata([(i*30-9,-9,-.03),(i*30+9,-9,-.03),(i*30+9,9,-.03),(i*30-9,9,-.03)],[],[(0,1,2,3)]); bpy.context.scene.collection.objects.link(bpy.data.objects.new('g',g))
world(); sc=bpy.context.scene; sc.world.light_settings.distance=2.2; sc.render.engine='CYCLES'; sc.cycles.samples=64; sc.render.bake.target='VERTEX_COLORS'; bpy.ops.object.select_all(action='DESELECT')
for o,q,k in obs: o.select_set(True)
bpy.context.view_layer.objects.active=obs[0][0]; bpy.ops.object.bake(type='AO'); by={}
for o,q,k in obs:
    n=len(o.data.vertices); a=np.zeros(n*4,np.float32); o.data.color_attributes['Bake'].data.foreach_get('color',a); A=np.clip(a.reshape(-1,4)[:,0],0,1); A=.10+.90*A; T=np.clip(q['C'],0,4)**2.2*dict(cheese=1.35,ketchup=1.6,netbag=1.4,jam=1.3).get(k,1); col=np.c_[np.sqrt(np.clip(A[:,None]*T/2,0,1)),A]; by.setdefault((k,q['m']),[]).append((q,col))
g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); ps=[]
for (k,m),l in by.items():
    o=0; X=[[],[],[],[],[]]
    for q,c in l: X[0].append(g(q['P']));X[1].append(g(q['N']));X[2].append(c);X[3].append(q['UV']);X[4].append(q['F']+o); o+=len(q['P'])
    ps.append(dict(name=k+m,mat='it_%s__%s'%(k,m),pos=np.vstack(X[0]),nrm=np.vstack(X[1]),col=np.vstack(X[2]),uv=np.vstack(X[3]),idx=np.vstack(X[4])))
f='/home/claude/super-fungo/models/mk3_belt.json'; glq.write(f,ps); print('belt',len(ps),'pieces',sum(len(p['idx']) for p in ps),'tris',len(gzip.compress(open(f,'rb').read(),9))//1024,'KB')
