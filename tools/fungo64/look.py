exec(open('load.py').read())
print('tris',len(I),'bounds',P.min(0),P.max(0),'hornT',len(HT)/len(P),HT.reshape(len(P),-1).max(0)); 
for k in ('tune','sole','belly','walkFit','rimUV','faceUV','heyes'): print(k,str(J[k])[:400])
open('hood_tex.png','wb').write(base64.b64decode(J['tex'].split(',')[1]))
from PIL import Image; print(Image.open('hood_tex.png').size)
w=np.zeros(len(BN)); np.add.at(w,JJ.ravel(),W.ravel()); print([(BN[i],int(w[i])) for i in np.argsort(-w) if w[i]>5]); print({k:len(v) if hasattr(v,'__len__') else v for k,v in list(J['clips'].items())[:80]} if isinstance(J['clips'],dict) else [c.get('n') for c in J['clips']])
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
me=bpy.data.meshes.new('hood'); me.from_pydata(P.tolist(),[],I.tolist()); uv=me.uv_layers.new(); 
for p in me.polygons:
    p.use_smooth=True
    for l in p.loop_indices: u=UV[me.loops[l].vertex_index]; uv.data[l].uv=(u[0],1-u[1])
o=bpy.data.objects.new('hood',me); s.collection.objects.link(o); me.normals_split_custom_set_from_vertices(N.tolist())
mt=bpy.data.materials.new('m'); mt.use_nodes=True; nt=mt.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/work/h64/hood_tex.png'); b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.8; nt.links.new(t.outputs[0],b.inputs['Base Color']); me.materials.append(mt)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/h64/hood_hi.blend')
s.render.engine='CYCLES'; s.cycles.samples=12; s.render.resolution_x=460; s.render.resolution_y=560; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
L=bpy.data.lights.new('l','SUN'); L.energy=2.5; lo=bpy.data.objects.new('l',L); lo.rotation_euler=(.8,.2,-.5); s.collection.objects.link(lo)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=1.25; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
ctr=Vector((0,0,.5))
for i,a in enumerate((0,45,90,180)):
    r=math.radians(a); co.location=ctr+Vector((math.sin(r)*4,-math.cos(r)*4,.4)); co.rotation_euler=(ctr-co.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/home/claude/work/h64/hi_{i}.png'; bpy.ops.render.render(write_still=True)
