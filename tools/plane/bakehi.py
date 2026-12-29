# bakehi.py <group> [res] [samples] : bakes everything tagged hi=<group> in cabin.blend, light and gloss as seen from the game's side, into one picture, then thins
# the meshes; -> /home/claude/work/pl/hi_<group>.npy (parts) and hi_<group>.webp. (v1241)
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); import time,cv2,glob
g_=sys.argv[1]; RES=int(sys.argv[2]) if len(sys.argv)>2 else 2048; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 48; t0=time.time()
bpy.ops.wm.open_mainfile(filepath=W+'cabin.blend'); sc=bpy.context.scene; J=json.load(open(W+'goff.json')); sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.use_denoising=False; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=3; sc.cycles.glossy_bounces=2; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; sc.cycles.sample_clamp_indirect=4
OB=[o for o in sc.objects if o.type=='MESH' and o.get('hi','')==g_ and o.get('ref',1)==1]; print('objects',len(OB),flush=True)
for o in OB: o.hide_render=False
if g_=='seat':                       # the seat and arm all the others copy: nothing lying on them while their light is taken
    x4=S.sc(4)
    for o in sc.objects:
        if o.type=='MESH' and (o.get('grp','')=='stuff' or o.get('hi','')=='stuff'):
            b=[(o.matrix_world@V(c)).x for c in o.bound_box]
            if min(b)>x4-9 and max(b)<x4+9: o.hide_render=True
if g_ in ('end','cup'):                        # only the end of the cabin: the rest never reaches this wall, and it does not fit in memory
    for o in list(sc.objects):
        if o.type!='MESH' or o in OB or o.name.startswith(('top','front','rear','under','carpet','bin','ceil','wall')): continue
        b=[o.matrix_world@V(c) for c in o.bound_box]
        if max(q.x for q in b)<112 or min(q.y for q in b)>40: bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True); print('kept',len(sc.objects),flush=True)
act(OB[0])
FACE=(lambda n:-n[:,0]*.75-n[:,1]*.6+n[:,2]*.4) if g_ in ('end','cup') else (lambda n:-n[:,1]*.9+np.abs(n[:,2])*.7+np.abs(n[:,0])*.4) if g_=='roof' else (lambda n:-n[:,1]*.9+n[:,2]*.55+np.abs(n[:,0])*.25)
for i,o in enumerate(OB):            # own data, world place, its unwrapped picture place 'bk' at true size times how much it matters
    o.data=o.data.copy(); o.data.transform(o.matrix_world); o.matrix_world=Matrix.Identity(4); me=o.data; me.materials[0]=me.materials[0].copy(); src=me.uv_layers.get('uv') or me.uv_layers.new(name='uv')
    a=me.attributes.new('pid','INT','FACE'); a.data.foreach_set('value',[i]*len(me.polygons)); bk=me.uv_layers.new(name='bk'); me.uv_layers.active=bk
    if not o.get('sheet'):
        act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT'); bk=o.data.uv_layers['bk']
    me=o.data; n=len(me.loops); uv=np.zeros(n*2); (me.uv_layers['uv'] if o.get('sheet') else me.uv_layers['bk']).data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    if o.get('sheet'): uv=uv*np.array([o['sw'],o['sh']])
    else:
        me.calc_loop_triangles(); T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',T); q=uv[T.reshape(-1,3)]; e1=q[:,1]-q[:,0]; e2=q[:,2]-q[:,0]; au=abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2; ar=sum(p.area for p in me.polygons); uv=uv*math.sqrt(ar/max(au,1e-9))
    if g_ not in ('seat','end','cup') and o.get('sheet') and len(me.polygons)>30:      # the undersides and backs of a sheet: a corner of the picture
        nr=np.array([p.normal[:] for p in me.polygons]); hid=FACE(nr)<-.22; lt=np.array([p.loop_total for p in me.polygons]); m_=np.repeat(hid,lt); c_=uv.mean(0); uv=np.where(m_[:,None],(uv-c_)*.05+uv.min(0)-.5,uv)
    if len(me.polygons)>30 and not (o.get('gr') or o.get('ends')) and not o.name.startswith(('hoodie','case')) :      # islands that face away from us get a fraction of the picture
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        li=np.zeros(n,int); me.loops.foreach_get('vertex_index',li); _,kk=np.unique(np.c_[li,np.round(uv*5e3).astype(int)],axis=0,return_inverse=True); kk=kk.ravel(); ls=np.array([p.loop_start for p in me.polygons]); lt=np.array([p.loop_total for p in me.polygons]); fl=np.repeat(np.arange(len(ls)),lt); first=kk[ls][fl]; m_=kk.max()+1; _,lab=connected_components(coo_matrix((np.ones(n),(kk,first)),(m_,m_)),False); il=lab[kk]; nr=np.array([p.normal[:] for p in me.polygons]); ar_=np.array([p.area for p in me.polygons]); sf=FACE(nr)*ar_; ni=lab.max()+1; sc_=np.bincount(il[ls],sf,ni)/np.maximum(np.bincount(il[ls],ar_,ni),1e-9); k_=np.where(sc_<-.15,.12,np.where(sc_<.12,.45,1.0)); mn=np.full((ni,2),1e9); mx=-mn.copy(); np.minimum.at(mn,il,uv); np.maximum.at(mx,il,uv); ln=(mx-mn).max(1); k_=k_*np.minimum(1,3.5/np.maximum(ln,1e-6))**np.where((mx-mn).min(1)<ln*.2,1,.0); cu=np.stack([np.bincount(il,uv[:,j],ni)/np.maximum(np.bincount(il,minlength=ni),1) for j in (0,1)],1); uv=cu[il]+(uv-cu[il])*k_[il][:,None]
    uv=uv*float(o.get('wt',1)); me.uv_layers['bk'].data.foreach_set('uv',uv.ravel())
pw=[dict(gid=o['grp'],nm=o.name,r=float(o.get('thin',.4)),r2=float(o.get('thin2',.1)),far=int(o.get('far',1)),g=(o.get('gr',0),o.get('gc',0)),lo=tuple(o.get('lo',()))) for o in OB]
o=join(OB,'hi'); ms_=list(o.data.materials)
for i_ in range(len(ms_)): o.data.materials[i_]=None      # (v1244) with a picture in sight Blender packs for that picture's shape and squeezes whatever it turns sideways
o.data.uv_layers.active=o.data.uv_layers['bk']; act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.context.scene.tool_settings.use_uv_select_sync=True; bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,shape_method='CONCAVE',margin_method='FRACTION',margin=2.5/RES); bpy.ops.object.mode_set(mode='OBJECT')
for i_,m_ in enumerate(ms_): o.data.materials[i_]=m_
print('packed',len(o.data.vertices),round(time.time()-t0),flush=True)
GEO='geo' in sys.argv      # only the shapes again: the packing comes out the same, the picture stays
if not GEO: im=bpy.data.images.new('bakehi',RES,RES,float_buffer=True,is_data=True); 
for m in (o.data.materials if not GEO else []): nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t
cd=bpy.data.cameras.new('bc'); co=link(cd,'bc'); cx=S.sc(4); co.location=(cx,-44,24); co.rotation_euler=(V((cx,0,14))-V((cx,-44,24))).to_track_quat('-Z','Y').to_euler(); sc.camera=co
if g_ in ('end','cup'): co.location=(131,-31,24); co.rotation_euler=(V((160.5,2,20))-V((131,-31,24))).to_track_quat('-Z','Y').to_euler()
b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=b.use_pass_diffuse=b.use_pass_glossy=b.use_pass_color=b.use_pass_emit=True; b.use_pass_transmission=True; b.margin=6; b.target='IMAGE_TEXTURES'; b.view_from='ACTIVE_CAMERA'; b.use_selected_to_active=False; act(o); o.data.uv_layers['bk'].active_render=True
UV_=np.zeros(len(o.data.loops)*2); o.data.uv_layers['bk'].data.foreach_get('uv',UV_); print('layout',float(UV_[::97].sum()),'spans',UV_.reshape(-1,2).min(0).round(2),UV_.reshape(-1,2).max(0).round(2),flush=True)
if 'lay' in sys.argv:       # only see how it is packed
    u=UV_.reshape(-1,2); im_=np.zeros((1024,1024,3),np.uint8); pi=np.zeros(len(o.data.polygons),int); o.data.attributes['pid'].data.foreach_get('value',pi); rg=np.random.RandomState(3); col=rg.randint(60,255,(len(pw),3)); ar={}
    for p in o.data.polygons:
        q=np.array([(u[k][0]*1024,1024-u[k][1]*1024) for k in p.loop_indices]); cv2.fillPoly(im_,[np.round(q).astype(np.int32)],col[pi[p.index]].tolist()); n_=pw[pi[p.index]]['nm']; ar[n_]=ar.get(n_,0)+abs(cv2.contourArea(q.astype(np.float32)))/1048576
    cv2.imwrite('/tmp/lay_'+g_+'.png',im_); print('filled %.2f'%((im_.max(2)>0).mean()),[(k,round(v,3)) for k,v in sorted(ar.items(),key=lambda t:-t[1])[:40]]); sys.exit()
if not GEO: bpy.ops.object.bake(type='COMBINED'); P=np.zeros(RES*RES*4,np.float32); im.pixels.foreach_get(P); P=P.reshape(RES,RES,4)[::-1,:,:3].copy(); np.save(W+f'hi_{g_}_raw.npy',P); np.save(W+f'hi_{g_}_lay.npy',UV_[::97]); print('baked',round(time.time()-t0),flush=True)
# thin each piece on its own, then split it at its seams for the writer
bm0=o.data; pid=np.zeros(len(bm0.polygons),int); bm0.attributes['pid'].data.foreach_get('value',pid); OUT={}
for i,q in enumerate(pw):
    c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); bm=bmesh.new(); bm.from_mesh(c.data); l=bm.faces.layers.int['pid']; bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[l]!=i],context='FACES'); bm.to_mesh(c.data); bm.free()
    for far in ((0,1) if q['far'] else (0,)):
        if q['lo']:
            me=c.data; R,K=q['g']; ny,nx=(q['lo'][3],q['lo'][2]) if far else (q['lo'][1],q['lo'][0]); v=np.zeros(R*K*3); me.vertices.foreach_get('co',v); v=v.reshape(R,K,3); L=len(me.loops); li=np.zeros(L,int); me.loops.foreach_get('vertex_index',li); u=np.zeros(L*2); me.uv_layers['bk'].data.foreach_get('uv',u); uu=np.zeros((R*K,2)); uu[li]=u.reshape(-1,2); uu=uu.reshape(R,K,2)
            n_=np.cross(np.gradient(v,axis=1),np.gradient(v,axis=0)); n_/=np.linalg.norm(n_,axis=2,keepdims=True)+1e-9
            def pick(n,arc): s=np.r_[0,np.cumsum(arc)]; return np.unique(np.searchsorted(s,np.linspace(0,s[-1],n+1)).clip(0,len(s)-1))
            tn=lambda A,ax: (1-np.clip((np.diff(A,axis=ax)*1).__abs__().max(2).mean(1-ax),0,0))      # even steps, more where it bends
            by=.35/R+np.linalg.norm(np.diff(n_[:,::7],axis=0),axis=2).mean(1)/8; bx=.35/K+np.linalg.norm(np.diff(n_[::7],axis=1),axis=2).mean(0)/8; iy=pick(ny,by+by.mean()*.8); ix=pick(nx,bx+bx.mean()*.8); S_=np.ix_(iy,ix); pos=v[S_].reshape(-1,3); nn=n_[S_].reshape(-1,3); uv=uu[S_].reshape(-1,2); r_,k_=len(iy),len(ix); a,e=np.mgrid[:r_-1,:k_-1]; z=(a*k_+e).ravel(); T=np.r_[np.c_[z,z+1,z+k_+1],np.c_[z,z+k_+1,z+k_]]
            go=np.array(J['goff'].get(q['gid'],[0,0,0])); f=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]]; OUT.setdefault(q['gid']+('2' if far else ''),[]).append((f(pos-go),f(nn),uv,T)); print(q['nm'],far,len(T)); continue
        d=c.copy(); d.data=c.data.copy(); sc.collection.objects.link(d); r=q['r2'] if far else q['r']
        if r<=0: bpy.data.objects.remove(d); continue
        if r<1: mod(d,'DECIMATE',ratio=r)
        me=d.data; N=len(me.vertices); v=np.zeros(N*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); L=len(me.loops); vn=np.zeros(L*3); me.corner_normals.foreach_get('vector',vn); vn=vn.reshape(-1,3); li=np.zeros(L,int); me.loops.foreach_get('vertex_index',li); uv=np.zeros(L*2); me.uv_layers['bk'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); me.calc_loop_triangles(); T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',T)
        key=np.c_[li,np.round(uv*RES*2).astype(int),np.round(vn*6).astype(int)]; _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); pos=v[li[fi]]; nn=vn[fi]; go=np.array(J['goff'].get(q['gid'],[0,0,0])); pos=pos-go
        f=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]]; OUT.setdefault(q['gid']+('2' if far else ''),[]).append((f(pos),f(nn),np.c_[uv[fi][:,0],uv[fi][:,1]],inv[T].reshape(-1,3))); bpy.data.objects.remove(d)
    bpy.data.objects.remove(c)
parts=[]
for k,L in OUT.items():
    n=0; I=[]
    for q in L: I.append(q[3]+n); n+=len(q[0])
    pos=np.vstack([q[0] for q in L])
    if k in ('seat','seat2'): t=np.clip((pos[:,1]-15.2)/2,0,1); pos[:,0]*=1+.118*t*t*(3-2*t)
    parts.append(dict(name=k,mat=k,pos=pos,nrm=np.vstack([q[1] for q in L]),uv=np.vstack([q[2] for q in L]),idx=np.vstack(I),col=None,double=False)); print(k,n,sum(len(q[3]) for q in L))
np.save(W+f'hi_{g_}.npy',np.array(parts,dtype=object),allow_pickle=True); print('done',round(time.time()-t0))
