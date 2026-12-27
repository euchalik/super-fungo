# scene.blend -> every surface's light and color baked to its corners; the wall's to a picture; the room's reflection map
exec(open('/home/claude/super-fungo/tools/bath2/lib.py').read()); sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq,time
bpy.ops.wm.open_mainfile(filepath=W+'scene.blend'); sc=bpy.context.scene; sc.cycles.use_denoising=False; EXP=1.18
G={}
for o in [o for o in sc.objects if o.type=='MESH' and o.data.materials]: G.setdefault(o.data.materials[0].name,[]).append(o)
ON=[a for a in sys.argv if a.startswith('b2_')]; sk={'mask'}; parts=[]; tot=0; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.target='VERTEX_COLORS'
def smoothc(o,C,it):
    e=np.zeros(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); n=len(C)
    for _ in range(it): S=C.copy()*2; c=np.full(n,2.); np.add.at(S,e[:,0],C[e[:,1]]); np.add.at(S,e[:,1],C[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1); C=S/c[:,None]
    return C
for n,os_ in G.items():
    if (ON and n not in ON) or n in sk or n=='b2_wall' or n=='bk' or not n.startswith('b2_'): continue
    if n=='b2_ink' : os_=[o for o in os_ if not o.name.startswith('f')]
    t0=time.time(); o=join(os_,n+'_o') if len(os_)>1 else os_[0]; act(o); met=n.startswith('b2_chrome') or n=='b2_brass'
    b=o.data.materials[0].node_tree.nodes['Principled BSDF']
    if met: b.inputs['Metallic'].default_value=0
    a=o.data.color_attributes.new('lit','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a
    sc.render.bake.use_pass_color=not met; sc.cycles.samples=160 if n in('b2_tub','b2_out') else 96
    bpy.ops.object.bake(type='DIFFUSE')
    N=len(o.data.vertices); a=o.data.color_attributes['lit']; C=np.zeros(N*4,np.float32); a.data.foreach_get('color',C); C=C.reshape(-1,4)[:,:3]; C=smoothc(o,C,2 if n in('b2_tub','b2_out','b2_floor') else 1); D=tm(C*EXP)
    if met: b.inputs['Metallic'].default_value=1
    P=np.zeros(N*3); o.data.vertices.foreach_get('co',P); P=(P.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T)+np.array(o.matrix_world)[:3,3]; Nn=np.zeros(N*3); o.data.vertices.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3)
    o.data.calc_loop_triangles(); T=np.zeros(len(o.data.loop_triangles)*3,int); o.data.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); uv=None
    if o.data.uv_layers and n in('b2_leaf','b2_leafu','b2_bark','b2_towel','b2_terry'): li=np.zeros(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',li); q=np.zeros(len(li)*2); o.data.uv_layers[0].data.foreach_get('uv',q); uv=np.zeros((N,2)); uv[li]=q.reshape(-1,2)
    f=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]]; parts.append(dict(name=n,mat=n,pos=f(P),nrm=f(Nn),col=np.c_[D,np.ones(N)],idx=T,uv=uv,double=False)); tot+=N; print(n,N,len(T),'mean',D.mean(0).round(2),round(time.time()-t0,1),flush=True)
if ON: Q={p['name']:p for p in np.load(W+'parts.npy',allow_pickle=True)}; Q.update({p['name']:p for p in parts}); parts=list(Q.values())
np.save(W+'parts.npy',np.array(parts,dtype=object),allow_pickle=True)
if ON: sys.exit()
# the wall
o=G['b2_wall'][0]; act(o); im=bpy.data.images.new('lm',2048,512,float_buffer=True); nt=o.data.materials[0].node_tree; tn=nt.nodes.new('ShaderNodeTexImage'); tn.image=im; nt.nodes.active=tn; sc.render.bake.target='IMAGE_TEXTURES'; sc.render.bake.use_pass_color=True; sc.render.bake.margin=4; sc.cycles.samples=64; bpy.ops.object.bake(type='DIFFUSE')
A=np.array(im.pixels[:],np.float32).reshape(512,2048,4)[::-1,:,:3]
import cv2; L=np.log1p(A*8).astype(np.float32); L=cv2.bilateralFilter(L,5,.12,2.0); A=np.expm1(L)/8; B=(tm(A*EXP)*255).clip(0,255).astype(np.uint8); cv2.imwrite(W+'wall_lm.png',B[:,:,::-1]); print('wall',tot,flush=True)
if 'noenv' in sys.argv: sys.exit()
# what the room looks like from the middle of the tub, for reflections: with the bright window in it
sc.render.engine='CYCLES'; wq=mesh('win',[(-30,-33,-6),(205,-33,-6),(205,-33,22),(-30,-33,22)],[(0,1,2,3)],smooth=False); m=bpy.data.materials.new('we'); m.use_nodes=True; nt=m.node_tree; e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); tc=nt.nodes.new('ShaderNodeNewGeometry'); ma=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Position'],ma.inputs[0]); 
br=nt.nodes.new('ShaderNodeMath'); br.operation='PINGPONG'; br.inputs[1].default_value=9; nt.links.new(ma.outputs[0],br.inputs[0]); st=nt.nodes.new('ShaderNodeMath'); st.operation='GREATER_THAN'; st.inputs[1].default_value=2.2; nt.links.new(br.outputs[0],st.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=2.2; mu.inputs[2].default_value=.28; nt.links.new(st.outputs[0],mu.inputs[0]); nt.links.new(mu.outputs[0],e.inputs['Strength']); e.inputs['Color'].default_value=(.92,.96,1,1); wq.data.materials.append(m); wq.visible_diffuse=False; wq.visible_shadow=False
cd=bpy.data.cameras.new('e'); cd.type='PANO'; cd.panorama_type='EQUIRECTANGULAR'; co=link(cd,'e'); co.location=(88,8,-17.5); co.rotation_euler=(math.pi/2,0,0); sc.camera=co; sc.render.resolution_x=1024; sc.render.resolution_y=512; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.filepath=W+'env.exr'; bpy.ops.render.render(write_still=True); print('env')
