# thinhi.py <group> name=tris ... : thins finished parts of hi_<group>.npy further, seams kept
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); fresh(); g=sys.argv[1]; T=dict((a.split('=')[0],int(a.split('=')[1])) for a in sys.argv[2:]); A=list(np.load(W+f'hi_{g}.npy',allow_pickle=True)); out=[]
for p in A:
    if p['name'] not in T or len(p['idx'])<=T[p['name']]: out.append(p); continue
    P=np.c_[p['pos'][:,0],-p['pos'][:,2],p['pos'][:,1]]; key,inv=np.unique(P.round(4),axis=0,return_inverse=True); inv=inv.ravel(); I=inv[p['idx']]; ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]); I=I[ok]; J_=p['idx'][ok]; _,u=np.unique(np.sort(I,1),axis=0,return_index=True); I=I[u]; J_=J_[u]
    me=bpy.data.meshes.new('m'); me.from_pydata(key.tolist(),[],I.tolist()); assert len(me.polygons)==len(I); uv=me.uv_layers.new(name='uv'); uv.data.foreach_set('uv',p['uv'][J_].ravel().astype(np.float32)); o=link(me,'m'); smooth(o,50); mod(o,'DECIMATE',ratio=T[p['name']]/len(I)); me=o.data
    L=len(me.loops); li=np.zeros(L,int); me.loops.foreach_get('vertex_index',li); vn=np.zeros(L*3); me.corner_normals.foreach_get('vector',vn); vn=vn.reshape(-1,3); uvs=np.zeros(L*2); me.uv_layers[0].data.foreach_get('uv',uvs); uvs=uvs.reshape(-1,2); v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',t)
    k=np.c_[li,np.round(uvs*4096).astype(int),np.round(vn*5).astype(int)]; _,fi,iv=np.unique(k,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); f=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]]
    out.append(dict(p,pos=f(v[li[fi]]),nrm=f(vn[fi]),uv=uvs[fi],idx=iv[t].reshape(-1,3))); print(p['name'],len(p['idx']),'->',len(t)//3,len(fi))
np.save(W+f'hi_{g}.npy',np.array(out,dtype=object),allow_pickle=True)
