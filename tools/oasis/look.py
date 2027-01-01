"""python3.13 look.py 'expr;expr' out [H] : plants side by side, lit by the same tracer the level uses, drawn in Blender"""
import sys; from palm import *; import bpy; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); import tracer; from lit import ob,cam,shot; import lit as LT; LT.EMIT['glow']=1.; LT.KIND['glow']=(1,1,1,1,0); import cv2
TX={k:cv2.imread('/home/claude/work/po/tx_%s.png'%k)[...,::-1].astype(float)/255 for k in('thatch','slab','ring','rock')}; TM=dict(thatch='thatch',slab='slab',trunk='ring',rock='rock',shag='thatch')
THIN={"spine","leafk","petal","grass","horn","wool","frond","straw","frondp","shag"}
def texob(m,P,F,C,UV,k):
    me=bpy.data.meshes.new(m); me.from_pydata(P.tolist(),[],F.tolist()); u=me.uv_layers.new(); u.data.foreach_set('uv',UV[F.ravel()].ravel()); a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C*k,np.ones(len(C))].ravel()); o=bpy.data.objects.new(m,me); bpy.context.scene.collection.objects.link(o)
    M=bpy.data.materials.new(m); M.use_nodes=True; t=M.node_tree; t.nodes.clear(); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load('/home/claude/work/po/tx_%s.png'%TM[m]); v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='c'; x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; e=t.nodes.new('ShaderNodeEmission'); q=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(i.outputs[0],x.inputs[6]); t.links.new(v.outputs[0],x.inputs[7]); t.links.new(x.outputs[2],e.inputs[0]); t.links.new(e.outputs[0],q.inputs[0]); me.materials.append(M)
def draw(o,out,W,Hh,campos,look,fov,res=(1500,1000)):
    bpy.ops.wm.read_factory_settings(use_empty=True); V=[np.array([[-90,-90,0],[90,-90,0],[90,90,0],[-90,90,0.]])]; F=[np.array([[0,1,2],[0,2,3]])]; b=4
    for l in o.values():
        for q in l: V.append(q['P']); F.append(q['F']+b); b+=len(q['P'])
    tracer.setup(np.vstack(V),np.vstack(F)); g=np.stack(np.meshgrid(np.linspace(-90,90,361),np.linspace(-90,90,361),indexing='ij'),-1).reshape(-1,2); n=361; i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); o=dict(o); o['gnd']=[dict(P=np.c_[g,0*g[:,0]],F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]),N=np.tile([0,0,1.],(len(g),1)),C=np.tile([.60,.50,.40],(len(g),1)))]
    nt=0
    for m,l in o.items():
        P,N,C=[np.vstack([q[k] for q in l]) for k in 'PNC']; F=np.vstack([q['F']+z for q,z in zip(l,np.r_[0,np.cumsum([len(q['P']) for q in l])][:-1].astype(int))]); nt+=len(F); L=tracer.lit(P,nrm(N),m in THIN,5,18); lu=L.mean(1,keepdims=True); L=L/np.maximum(lu,1e-4)*(lu*1.18/(1+.52*lu)); c=np.clip(C,0,1.6)**2.2
        if m in TM: texob(m,P,F,np.clip(c*L*.8,0,4),np.vstack([q.get('UV',q['P'][:,[0,2]]/4) for q in l]),1.6 if TM[m] in('thatch','slab') else 4.4)
        else: ob('p'+m,Part(P,F,np.clip(c*L*.8,0,4)**(1/2.2)),'glow',N)
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.60,.80,1); cam(campos,look,res[0],res[1],fov); shot(out,16); return nt
if __name__=='__main__':
    S=Dish(); x=0; H=0
    for e in sys.argv[1].split(';'):
        o=eval(e); Q=np.vstack([q['P'] for l in o.values() for q in l]); a,b=Q[:,0].min(),Q[:,0].max(); print(e,sum(len(q['F']) for l in o.values() for q in l),round(b-a,1),round(Q[:,2].max(),1)); S.add(o,np.eye(3),(x-a,0,0)); x+=b-a+1; H=max(H,Q[:,2].max())
    asp=max(.5,min(1.3,(H+1)/x)); W=max(x,(H+1)/asp); draw(S,sys.argv[2],0,0,(x/2,-70,H*.5+6),(x/2,0,H*.48),2*math.degrees(math.atan(W*.52/70)),(1500,int(1500*asp)))
