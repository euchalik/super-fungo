# pre.py <turtle|ant> : Eric's Meshy model -> work/duo/<n>_hi.npz : 1.0 tall, feet on 0, facing -Y; color per vertex; where his painted eyes are
import bpy,numpy as np,sys,cv2
n=sys.argv[-1]; W='/home/claude/work/duo/'; U='/mnt/user-data/uploads/'; src=dict(turtle='8d6ac0de-Meshy_AI_Emerald_Shellwalker_20261230_texture_2.glb',ant='b5947c62-Meshy_AI_Bronze_Bunny_Bot_20261230_texture.glb')[n]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=U+src); o=[q for q in bpy.context.scene.objects if q.type=='MESH'][0]; me=o.data; me.transform(o.matrix_world)
P=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.empty_like(P).ravel(); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); TL=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',TL); TL=TL.reshape(-1,3)
uv=np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
nt=me.materials[0].node_tree; b=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]; im=b.inputs['Base Color'].links[0].from_node.image; im.filepath_raw=W+n+'_base.png'; im.file_format='PNG'; im.save(); A=cv2.imread(W+n+'_base.png')[:,:,2::-1]
# weld by place
key=np.round(P*2e5).astype(np.int64); _,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); h=np.ptp(P[:,2]); z0=P[:,2].min(); S=1/h; cx=(P[:,0].max()+P[:,0].min())/2; Q=(P[f]-[cx,0,z0])*S; NN=np.zeros((len(f),3)); np.add.at(NN,iv,N); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9
H,Wd=A.shape[:2]; px=lambda u:A[np.clip(((1-u[:,1]%1)*H).astype(int),0,H-1),np.clip((u[:,0]%1*Wd).astype(int),0,Wd-1)]
vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); C=np.zeros((len(f),3)); k=np.zeros(len(f)); np.add.at(C,iv[vi],px(uv)); np.add.at(k,iv[vi],1); C/=k[:,None]
T2=iv[T]; ok=(T2[:,0]!=T2[:,1])&(T2[:,1]!=T2[:,2])&(T2[:,0]!=T2[:,2]); print(n,'verts',len(f),'tris',ok.sum(),'scale',S)
np.savez_compressed(W+n+'_hi.npz',P=Q.astype(np.float32),N=NN.astype(np.float32),C=C.astype(np.uint8),T=T2[ok],TUV=uv[TL][ok].astype(np.float32))
# the eyes: near black or near white, up on the head
L=C@[.3,.59,.11]; sat=C.max(1)-C.min(1); dark=(L<(52 if n=='turtle' else 34))&(sat<16); 
for sd in (1,-1):
    m=dark&(Q[:,0]*sd>.04)&(Q[:,2]>.6)&(Q[:,1]<.02); q=Q[m]; 
    for _ in range(4): c=np.median(q,0); q=q[np.linalg.norm(q-c,axis=1)<.13]
    m=(np.linalg.norm(Q-c,axis=1)<.16)&dark; nn=NN[m].mean(0); nn/=np.linalg.norm(nn); print('eye',sd,'n',m.sum(),'c',c.round(4),'normal',nn.round(3),'box',Q[m].min(0).round(3),Q[m].max(0).round(3))
