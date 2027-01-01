"""the big ones in Blender: python3.13 lookb.py name cam.. -> /tmp/b_<name>.png"""
import sys,pickle; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import *; from mathutils import Vector as V3
B=pickle.load(open('/home/claude/work/rf/beast.pkl','rb')); O='/home/claude/work/rf/'
def spine(P,N,S,UP,L0,L1):      # bend: P along x onto the curve S
    from scipy.interpolate import make_interp_spline as MS; k_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; S=res(MS(k_,S,3)(np.linspace(0,k_[-1],600)),200); T=nrm(np.gradient(S,axis=0)); u=np.clip((P[:,0]-L0)/(L1-L0),0,1)*199; i=np.minimum(u.astype(int),198); f=(u-i)[:,None]; c=S[i]*(1-f)+S[i+1]*f; t=nrm(T[i]*(1-f)+T[i+1]*f); up=np.array(UP,float); up=up(u/199) if callable(UP) else np.tile(up,(len(P),1)); b=nrm(np.cross(up,t)); n=np.cross(t,b); g=lambda Q,w:t*Q[:,0:1]*w+b*Q[:,1:2]+n*Q[:,2:3]; q=P.copy(); q[:,0]=0; return c+g(q,0),g(N,1)
def go(items,out,cam,look,fov=32,res_=(1100,720),spp=36):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    for P,N,F,C,UV,tex,kind in items:
        me=bpy.data.meshes.new('m'); me.from_pydata(P.tolist(),[],F.tolist()); me.normals_split_custom_set_from_vertices(N.tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.clip(C,0,1)**2.2,np.ones(len(C))].ravel()); M=bpy.data.materials.new('m'); M.use_nodes=True; t=M.node_tree; b=t.nodes['Principled BSDF']; v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='c'
        if tex: u=me.uv_layers.new(); w=np.c_[UV[:,0],1-UV[:,1]]; u.data.foreach_set('uv',w[F.ravel()].ravel()); T=t.nodes.new('ShaderNodeTexImage'); T.image=bpy.data.images.load(O+'sk_%s.png'%tex,check_existing=True); X=t.nodes.new('ShaderNodeMix'); X.data_type='RGBA'; X.blend_type='MULTIPLY'; X.inputs[0].default_value=1; t.links.new(T.outputs[0],X.inputs[6]); t.links.new(v.outputs[0],X.inputs[7]); t.links.new(X.outputs[2],b.inputs['Base Color'])
        else: t.links.new(v.outputs[0],b.inputs['Base Color'])
        b.inputs['Roughness'].default_value=.12 if kind=='eye' else .5; me.materials.append(M); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.42,.58,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    s=bpy.data.lights.new('s','SUN'); s.energy=3.6; s.color=(1,.97,.86); s.angle=.1; o=bpy.data.objects.new('s',s); o.rotation_euler=V3((-.25,.55,-.85)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; o.location=cam; o.rotation_euler=(V3(look)-V3(cam)).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(fov); c.clip_end=500; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=res_; sc.view_settings.view_transform='Standard'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
EYE=lambda k,q:np.where((np.linalg.norm((q['P']-np.array(q['c'][:3]))[:,[0,2]],axis=1)<q['c'][3]*.52)[:,None],[.01,.01,.02],{'moray':[.95,.72,.25],'ribbon':[.9,.9,.3]}.get(k,[.05,.05,.07]))
def it(k,S=None,UP=(0,0,1),M=None,t=(0,0,0)):
    R=[]; L=B[k][0].get('L')
    for q in B[k]:
        P,N=q['P'],q['N']; C=q['C'] if q['m']!='eye' else EYE(k,q)
        if q['m']=='skin' and k in('octo','arm'): C=np.tile([.78,.20,.10],(len(P),1))*(1+.35*smooth_noise(P,2,.7)+.2*smooth_noise(P,5,2.4))[:,None]
        if S is not None: P,N=spine(P,N,np.array(S,float),UP,*(L or (0,19.)))
        if M is not None: P=P@M.T+np.array(t,float); N=N@M.T
        R.append((P,N,q['F'],C,q['UV'],k if q['m']=='skin' and k not in('octo','arm') else None,q['m']))
    return R
def eelpath(s=1.): x=np.linspace(-20,12,12); return np.r_[np.c_[x,3*np.sin(x*.28),1.5*np.sin(x*.2+1)],[[16,-2,4.5],[16.5,-4.,8.5],[13,-6,11],[8,-7,11.3]]]
def octopus():
    from beast import arms_at; R=it('octo')
    for i,a in enumerate(arms_at()):
        u=np.array([math.cos(a),math.sin(a),0]); v=np.array([-u[1],u[0],0]); s=1 if i%2 else -1; P=[u*3.4+[0,0,1.15],u*6+[0,0,1.05],u*9+v*s*.8+[0,0,1.0+.9*(i%3)],u*12+v*s*2.5+[0,0,1.2+1.6*(i%3)],u*14+v*s*4.6+[0,0,2.5+1.5*(i%3)],u*13.4+v*s*6.6+[0,0,4.0+1.2*(i%3)],u*11.6+v*s*6.8+[0,0,4.4+1.*(i%3)],u*11.0+v*s*5.6+[0,0,3.6+1.*(i%3)]]; R+=it('arm',P,(0,0,1))
    return R
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k=='moray': go(it('moray',eelpath()),'/tmp/b_moray.png',(8,-46,12),(0,0,4.5),50)
        if k=='mhead': go(it('moray'),'/tmp/b_mhead.png',(13,-15,2.5),(3.5,0,0),34)
        if k=='ribbon': go(it('ribbon',eelpath()),'/tmp/b_ribbon.png',(8,-42,12),(0,0,4.5),54)
        if k=='shark': go(it('shark'),'/tmp/b_shark.png',(40,-36,9),(2,0,.5),48)
        if k=='manta': go(it('manta'),'/tmp/b_manta.png',(20,-20,15),(-2,0,0),54)
        if k=='octo': go(octopus(),'/tmp/b_octo.png',(8,-42,17),(0,-1,5),42)
