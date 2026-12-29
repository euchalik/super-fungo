# pretzel.py : (v1252, Eric: "Add a variant of the trash dude that has pretzel and wrapper in it") his Meshy pretzel ball down to game size. The upload was cut off in its bump map,
# so the glb is read by hand: shape and color picture are whole. -> work/trash2/lo.npz, tex.png
import json,struct,numpy as np,cv2,sys,os,subprocess
W='/home/claude/work/trash2/'
if 'blend' not in sys.argv:
    import fast_simplification
    b=open(W+'p.glb','rb').read(); n,_=struct.unpack('<II',b[12:20]); j=json.loads(b[20:20+n]); o=28+n; bv=j['bufferViews']; g=lambda i,t,c: np.frombuffer(b,t,j['accessors'][i]['count']*c,o+bv[j['accessors'][i]['bufferView']].get('byteOffset',0)).reshape(-1,c)
    P=g(0,np.float32,3); UV=g(1,np.float32,2); F=g(3,np.uint32,1).reshape(-1,3); v=bv[4]; im=cv2.imdecode(np.frombuffer(b,np.uint8,v['byteLength'],o+v.get('byteOffset',0)),1); h,w=im.shape[:2]; print(P.shape,F.shape,im.shape,P.min(0),P.max(0),j.get('nodes'))
    C=im[np.clip((UV[:,1]*h).astype(int),0,h-1),np.clip((UV[:,0]*w).astype(int),0,w-1)]; P=np.c_[P[:,0],-P[:,2],P[:,1]]
    q,inv=np.unique(np.round(P,5),axis=0,return_inverse=True); F2=inv.reshape(-1)[F].astype(np.int32); F2=F2[(F2[:,0]!=F2[:,1])&(F2[:,1]!=F2[:,2])&(F2[:,0]!=F2[:,2])]
    p,f=fast_simplification.simplify(q.astype(np.float32),F2,target_count=15000,agg=3); print('lo',p.shape,f.shape); np.savez(W+'a.npz',p=p,f=f,P=P,C=C); subprocess.run(['python3.13',__file__,'blend'],check=True)
    from scipy.spatial import cKDTree
    Z=np.load(W+'lo0.npz'); p,T,uv,N=Z['P'],Z['T'],Z['uv'].reshape(-1,3,2),Z['N']; S=1024; X=np.zeros((S,S,3)); M=np.zeros((S,S),bool)
    for t in range(len(T)):
        a=uv[t]*S; lo=np.floor(a.min(0)-1).astype(int); hi=np.ceil(a.max(0)+1).astype(int); gx,gy=np.meshgrid(np.arange(max(0,lo[0]),min(S,hi[0]))+.5,np.arange(max(0,lo[1]),min(S,hi[1]))+.5); d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-9: continue
        w0=((a[1,1]-a[2,1])*(gx-a[2,0])+(a[2,0]-a[1,0])*(gy-a[2,1]))/d; w1=((a[2,1]-a[0,1])*(gx-a[2,0])+(a[0,0]-a[2,0])*(gy-a[2,1]))/d; w2=1-w0-w1; k=(w0>-.02)&(w1>-.02)&(w2>-.02)
        iy,ix=gy[k].astype(int),gx[k].astype(int); X[iy,ix]=w0[k][:,None]*p[T[t,0]]+w1[k][:,None]*p[T[t,1]]+w2[k][:,None]*p[T[t,2]]; M[iy,ix]=True
    d,i=cKDTree(P).query(X[M],k=3); wt=1/(d+1e-4); c=(C[i]*wt[:,:,None]).sum(1)/wt.sum(1)[:,None]; tx=np.zeros((S,S,3),np.uint8); tx[M]=c.clip(0,255); hole=(~M).astype(np.uint8)
    for _ in range(8): dl=cv2.dilate(tx,np.ones((3,3))); m2=cv2.dilate(1-hole,np.ones((3,3))); add=(m2>0)&(hole>0); tx[add]=dl[add]; hole[add]=0
    cv2.imwrite(W+'tex.png',tx[::-1]); np.savez(W+'lo.npz',P=p,N=N,T=T,li=T.ravel(),uv=Z['uv'])
    subprocess.run(['python3.13',__file__,'blend','look'],check=True)
else:
    import bpy,math; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    if 'look' not in sys.argv:
        Z=np.load(W+'a.npz'); me=bpy.data.meshes.new('m'); me.from_pydata(Z['p'].tolist(),[],Z['f'].tolist()); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); me.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); np.savez(W+'lo0.npz',P=np.array([v.co[:] for v in me.vertices]),N=np.array([v.normal[:] for v in me.vertices]),T=np.array([p.vertices[:] for p in me.polygons]),uv=uv.reshape(-1,2))
    else:
        Z=np.load(W+'lo.npz'); me=bpy.data.meshes.new('m'); me.from_pydata(Z['P'].tolist(),[],Z['T'].tolist()); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); me.uv_layers.new(name='uv'); me.uv_layers[0].data.foreach_set('uv',Z['uv'].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); m=bpy.data.materials.new('v'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(W+'tex.png'); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); me.materials.append(m)
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=2.1; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=640
        for n,a in (('f',0),('s',.9),('b',3.14)): co.location=(math.sin(a)*5,-math.cos(a)*5,0); co.rotation_euler=(-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=W+n+'.png'; bpy.ops.render.render(write_still=True)
