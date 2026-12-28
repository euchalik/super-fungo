# stuff2.py : what people brought, as real things: scans from Google's library (CC-BY 4.0) with makers' marks painted out, and pieces made here (v1242)
import cv2
GS='/home/claude/work/shoes/ref/mujoco_scanned_objects/models/'
def scan(nm,s,tint=None,mark=None,rot=0,smoothn=0):    # mark: boxes in the thing's own 0..1 space whose surface gets plain material; tint: rgb for the saturated part
    bpy.ops.wm.obj_import(filepath=GS+nm+'/model.obj',forward_axis='Y',up_axis='Z'); o=bpy.context.selected_objects[0]; me=o.data; N=len(me.vertices); P=np.zeros(N*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); lo,hi=P.min(0),P.max(0); u=(P-lo)/(hi-lo)
    T=cv2.imread(GS+nm+'/texture.png')[:,:,:3]; H,W_=T.shape[:2]; L=len(me.loops); uv=np.zeros(L*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(L,int); me.loops.foreach_get('vertex_index',li)
    for (a0,a1,b0,b1,c0,c1) in (mark or []):
        v=(u[:,0]>a0)&(u[:,0]<a1)&(u[:,1]>b0)&(u[:,1]<b1)&(u[:,2]>c0)&(u[:,2]<c1); m=np.zeros((H,W_),np.uint8); ring=np.zeros_like(m); v2=(u[:,0]>a0-.05)&(u[:,0]<a1+.05)&(u[:,1]>b0-.03)&(u[:,1]<b1+.05)&(u[:,2]>c0-.05)&(u[:,2]<c1+.05)
        for p in me.polygons:
            vs=list(p.vertices)
            if v2[vs].all(): q=uv[list(p.loop_indices)]*[W_,H]; q[:,1]=H-q[:,1]; cv2.fillConvexPoly(m if v[vs].all() else ring,np.round(q).astype(np.int32),255)
        px=T[ring>0]; px=px[(px.max(1).astype(int)-px.min(1))>70] if len(px) and ((px.max(1).astype(int)-px.min(1))>70).sum()>50 else px; med=np.median(px,0) if len(px) else np.median(T.reshape(-1,3),0); m=cv2.dilate(m,np.ones((5,5))); g=np.random.default_rng(3).normal(0,4,(H,W_,1)); w=(cv2.GaussianBlur(m,(0,0),1.5)/255.)[:,:,None]; T=(T*(1-w)+(med+cv2.GaussianBlur(g,(0,0),1.2)[:,:,None]*4)*w).clip(0,255).astype(np.uint8)
    if tint:
        f=T.astype(np.float32); sat=f.max(2)-f.min(2); w=np.clip((sat-22)/40,0,1)[:,:,None]; y=f.max(2); y0=np.median(y[sat>45]); f=f*(1-w)+w*np.array(tint[::-1],np.float32)*np.clip(y/y0,.2,1.7)[:,:,None]; T=f.clip(0,255).astype(np.uint8)
    c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]); me.vertices.foreach_set('co',((P-c)*25*s).ravel()); me.update(); xf(o,(0,0,0),(0,0,rot))
    if smoothn: mod(o,'SMOOTH',factor=.5,iterations=smoothn)
    me=o.data; me.uv_layers[0].name='uv'; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',t); q=uv[t.reshape(-1,3)]; e1=q[:,1]-q[:,0]; e2=q[:,2]-q[:,0]; k=math.sqrt(sum(p.area for p in me.polygons)/max(1e-9,abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2)); o['sheet']=1; o['sw']=k; o['sh']=k
    im=bpy.data.images.new(nm+str(len(bpy.data.images)),W_,H); a=np.ones((H,W_,4),np.float32); a[:,:,:3]=T[::-1,:,::-1]/255.; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
    m=bpy.data.materials.new('sc_'+nm); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.62; x=nt.nodes.new('ShaderNodeTexImage'); x.image=im; uvn=nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map='uv'; nt.links.new(uvn.outputs[0],x.inputs[0]); nt.links.new(x.outputs[0],b.inputs['Base Color']); return giv(smooth(o),m)
def own(L,grp,r,wt=1): # one loose or still thing for the 'stuff' picture
    for o in L: o['hi']='stuff'; o['grp']=grp; o['ref']=1; o['thin']=r; o['far']=0; o['wt']=wt
    return L
BAGMARK=[(.36,.88,-.01,.24,.30,.70)]
q=scan('Jansport_School_Backpack_Blue_Streak',.86,(206,74,52),BAGMARK,rot=.16); xf(q,(S.sc(0)+.5,10.6,0)); own([q],'still',.16)      # (Eric: "put a backpack or bag here instead to make the first set of moving feet a surprise")
q=scan('Sootheze_Cold_Therapy_Elephant',.95,None,None,rot=-.35); xf(q,(S.sc(3)+2.4,9.6,0)); own([q],'still',.09)
