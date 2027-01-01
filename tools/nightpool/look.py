"""python3.13 look.py 'expr;expr' out : the kit in Blender, dusk sky, a warm lamp, pool light from below"""
import sys,cv2; from kit import *; import pics
A=pics.atlas(); cv2.imwrite('/home/claude/work/np/atlas.png',(A[...,::-1]*255).astype(np.uint8))
def draw(S,out,res,cam,look,fov,spp=40):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    def ob(m,q,i):
        me=bpy.data.meshes.new(m); me.from_pydata(q['P'].tolist(),[],q['F'].tolist()); me.normals_split_custom_set_from_vertices(q['N'].tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); C=np.clip(q['C'],0,1)**2.2; a.data.foreach_set('color',np.c_[C,np.ones(len(C))].ravel()); M=bpy.data.materials.new(m); M.use_nodes=True; t=M.node_tree; b=t.nodes['Principled BSDF']; v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='c'; src=v.outputs[0]
        if q.get('kind') in pics.CELL:
            cx,cy=pics.CELL[q['kind']]; u=me.uv_layers.new(); w=np.clip(q['UV'],.004,.996); w=np.c_[(w[:,0]+cx)/3,1-(1-w[:,1]+cy)/2]; u.data.foreach_set('uv',w[q['F'].ravel()].ravel()); T=t.nodes.new('ShaderNodeTexImage'); T.image=bpy.data.images.load('/home/claude/work/np/atlas.png',check_existing=True); src=T.outputs[0]
        t.links.new(src,b.inputs['Base Color']); b.inputs['Roughness'].default_value={'vinyl':.22,'dark':.4,'clearc':.1,'wicker':.55}.get(m,.8)
        if m=='clearc': b.inputs['Alpha'].default_value=.3
        me.materials.append(M); o=bpy.data.objects.new(m,me); sc.collection.objects.link(o)
    for m,l in S.items():
        for i,q in enumerate(l): ob(m,q,i)
    ob('floor',dict(P=np.array([[-400,-400,-.02],[400,-400,-.02],[400,400,-.02],[-400,400,-.02]],float),F=np.array([[0,1,2],[0,2,3]]),N=np.tile([0,0,1.],(4,1)),C=np.tile([.55,.50,.52],(4,1))),0)
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.38,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    def L(p,c,e,s): d=bpy.data.lights.new('l','AREA'); d.color=c; d.energy=e; d.size=s; o=bpy.data.objects.new('l',d); o.location=p; from mathutils import Vector as V3; o.rotation_euler=(V3(look)-V3(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    D=float(np.linalg.norm(np.array(cam)-np.array(look))); L((look[0]-D*.6,cam[1]*.5,look[2]+D*.5),(1,.72,.42),D*D*9,D*.12); L((look[0]+D*.5,cam[1]*.4,look[2]-D*.02+1),(.35,1,.85),D*D*6,D*.25); L((look[0]+D*.1,D*.6,look[2]+D*.5),(.7,.75,1),D*D*5,D*.2)
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; from mathutils import Vector as V3; o.location=cam; o.rotation_euler=(V3(look)-V3(cam)).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(fov); sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    S=Dish(); x=0; H=0
    for e in sys.argv[1].split(';'):
        o=eval(e); Q=np.vstack([q['P'] for l in o.values() for q in l]); a,b=Q[:,0].min(),Q[:,0].max(); S.add(o,np.eye(3),(x-a,0,-min(0,Q[:,2].min()) if 'pole' not in e else 0)); x+=b-a+1.2; H=max(H,Q[:,2].max()-min(0,Q[:,2].min()))
    asp=max(.35,min(1.2,(H+2)/x)); W=max(x,(H+2)/asp); draw(S,sys.argv[2],(1500,int(1500*asp)),(x/2-W*.18,-W*1.5,H*.5+W*.42),(x/2,0,H*.42),2*math.degrees(math.atan(W*.53/(W*1.55))))
