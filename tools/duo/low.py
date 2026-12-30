# low.py <turtle|ant> : game mesh from Eric's model (form untouched but for the two eye sockets), its picture baked without the painted eyes, and real eyes: ball, rim, upper and lower lid, two gleams
# -> work/duo/<n>_low.npz, <n>_tex.png
import bpy,numpy as np,sys,cv2,math,json; from scipy.spatial import cKDTree; from mathutils import Vector as V
n=sys.argv[-1]; W='/home/claude/work/duo/'; Z=np.load(W+n+'_hi.npz'); P,N,C,T,TUV=[Z[k] for k in ('P','N','C','T','TUV')]; P=P.astype(float); N=N.astype(float)
un=lambda v:v/np.linalg.norm(v)
CF=dict(turtle=dict(tris=20000,a=.0325,b=.0475,grow=1.0,ring=.0045,wipe=1.45),ant=dict(tris=22000,a=.0500,b=.0705,grow=1.0,ring=.0060,wipe=1.42))[n]
L=C@[.3,.59,.11]; sat=C.max(1).astype(int)-C.min(1); dark=(L<(52 if n=='turtle' else 34))&(sat<16)
EY={}
for sd in (1,-1):
    q0=dict(turtle=(.108*sd,-.090,.925),ant=(.126*sd,-.07,.688))[n]; m=np.linalg.norm(P-q0,axis=1)<.10; 
    if n=='turtle': eye=m&(sat<22)
    else: eye=m&((sat<13)|((C[:,2].astype(int)-C[:,0]>25)))      # the black, the white, and the teal ring
    # center and frame from the eye's own outline
    q=P[eye]; c=np.median(q,0); nn=un(N[eye].mean(0)); 
    for _ in range(3):
        up=un(np.array([0,0,1])-nn*nn[2]); rt=np.cross(up,nn); u=(P-c)@rt; v=(P-c)@up; k=eye&(np.abs((P-c)@nn)<.05)&(np.hypot(u,v)<.095); lo_,hi_=np.percentile(u[k],[1,99]); l2,h2=np.percentile(v[k],[1,99]); c=c+rt*(lo_+hi_)/2+up*(l2+h2)/2; near=np.linalg.norm(P-c,axis=1)<.045; nn=un(N[near].mean(0))
    print(n,sd,'center',c.round(4),'n',nn.round(3),'half',round((hi_-lo_)/2,4),round((h2-l2)/2,4))
    EY[sd]=dict(c=c,n=nn,hw=(hi_-lo_)/2,hh=(h2-l2)/2)
# both eyes the same, mirrored
c=(EY[1]['c']+EY[-1]['c']*[-1,1,1])/2; nn=un(EY[1]['n']+EY[-1]['n']*[-1,1,1]); a=(EY[1]['hw']+EY[-1]['hw'])/2; b=(EY[1]['hh']+EY[-1]['hh'])/2; print('eye a b',a,b); 
if n=='ant': a*=.87; b*=.90       # the outline above took in the ring: the ball ends inside it
FR={}
for sd in (1,-1):
    cc=c*[sd,1,1]; nx=nn*[sd,1,1]; up=un(np.array([0,0,1])-nx*nx[2]); rt=np.cross(up,nx); FR[sd]=(cc,nx,up,rt)
def ell(Q,sd): cc,nx,up,rt=FR[sd]; q=Q-cc; return np.hypot((q@rt)/a,(q@up)/b),q@nx,q@rt,q@up
# the ball: a sphere through the head's own surface at the eye's outline
r,h,u,v=ell(P,1); m=(r>.9)&(r<1.2)&(np.abs(h)<.05); q=P[m]; M=np.c_[2*q,np.ones(len(q))]; s=np.linalg.lstsq(M,(q**2).sum(1),rcond=None)[0]; O=s[:3]; R=math.sqrt(s[3]+O@O); print('free sphere',O.round(3),round(R,4))
R=float(np.clip(R,b*1.12,b*(1.9 if n=='turtle' else 1.28))); cc,nx,up,rt=FR[1]; k=(u[m]**2+v[m]**2); O=cc+nx*(np.median(h[m]-np.sqrt(np.maximum(R*R-k,0)))); print('ball R',round(R,4),'center',O.round(4),'stands out',round(float((O-cc)@nx+R),4))
OO={sd:O*[sd,1,1] for sd in (1,-1)}
# ---- color without the eyes: the skin round each eye flows in over it
C2=C.astype(float)/255; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); wipe=np.zeros(len(P),bool)
for sd in (1,-1):
    r,h,u,v=ell(P,sd); near=(np.abs(h)<.06); bad=near&(r<CF['wipe']); ring=near&(r>=CF['wipe']+.02)&(r<CF['wipe']+.45); tr=cKDTree(P[ring]); d,i=tr.query(P[bad],k=160); w=1/(d+.012)**2; C2[bad]=(C2[ring][i]*w[...,None]).sum(1)/w.sum(1)[:,None]; wipe|=bad
np.save(W+n+'_wipe.npy',wipe)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mesh(nm,p,t): me=bpy.data.meshes.new(nm); me.from_pydata(p.tolist(),[],t.tolist()); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
hi=mesh('hi',P,T); at=hi.data.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[lin(C2),np.ones(len(P))].astype(np.float32).ravel()); wa=hi.data.attributes.new('wipe','FLOAT','POINT'); wa.data.foreach_set('value',wipe.astype(np.float32))
ul=hi.data.uv_layers.new(name='uv'); lv=np.empty(len(hi.data.loops),int); hi.data.loops.foreach_get('vertex_index',lv); assert (lv.reshape(-1,3)==T).all(); ul.data.foreach_set('uv',TUV.reshape(-1,2).ravel())
lo=mesh('lo',P,T); bpy.context.view_layer.objects.active=lo; lo.select_set(True); d=lo.modifiers.new('d','DECIMATE'); d.ratio=110000/len(T); bpy.ops.object.modifier_apply(modifier='d')      # first evenly, then the eyes keep more
g=lo.vertex_groups.new(name='k'); p1=np.array([v.co[:] for v in lo.data.vertices]); r1=np.minimum(ell(p1,1)[0]+(p1[:,0]<0)*9,ell(p1,-1)[0]+(p1[:,0]>0)*9); hd=np.clip(1-(r1-1.3)/.5,0,1)
for i in np.flatnonzero(hd>.01): g.add([int(i)],float(hd[i]),'REPLACE')
d=lo.modifiers.new('d','DECIMATE'); d.ratio=CF['tris']/110000; d.vertex_group='k'; d.invert_vertex_group=True; d.vertex_group_factor=.3; bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
Q=np.empty(len(lo.data.vertices)*3); lo.data.vertices.foreach_get('co',Q); Q=Q.reshape(-1,3); print('low',len(Q),len(lo.data.polygons))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('b',1024,1024); mt=bpy.data.materials.new('l'); mt.use_nodes=True; tn=mt.node_tree.nodes.new('ShaderNodeTexImage'); tn.image=im; mt.node_tree.nodes.active=tn; lo.data.materials.append(mt)
mh=bpy.data.materials.new('h'); mh.use_nodes=True; nt=mh.node_tree; nt.nodes.clear(); ot=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(W+n+'_base.png'); vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='c'; wn=nt.nodes.new('ShaderNodeAttribute'); wn.attribute_name='wipe'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(wn.outputs['Fac'],mx.inputs[0]); nt.links.new(ti.outputs[0],mx.inputs[6]); nt.links.new(vc.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],em.inputs[0]); nt.links.new(em.outputs[0],ot.inputs[0]); hi.data.materials.append(mh)
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.view_settings.view_transform='Standard'; bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=.012,max_ray_distance=.03,margin=8); im.filepath_raw=W+n+'_tex.png'; im.file_format='PNG'; im.save()
# normals of the fine model on the light one
tr=cKDTree(P); _,i=tr.query(Q,k=6); NQ=N[i].mean(1); NQ/=np.linalg.norm(NQ,axis=1,keepdims=True)
# ---- the sockets: skin inside the eye's outline goes in behind the ball; just outside, it closes round the lids
for sd in (1,-1):
    r,h,u,v=ell(Q,sd); near=(np.abs(h)<.05)&(r<1.5); d=Q-OO[sd]; l=np.linalg.norm(d,axis=1); sm=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
    inn=near&(r<1.02); want=np.where(r<.93,R*.90,R*(.90+.12*sm(.93,1.02,r))); Q[inn]=OO[sd]+d[inn]/l[inn][:,None]*np.minimum(l[inn],want[inn])[:,None]
    out=near&(r>=1.02); need=R+.0068*(1-sm(1.02,1.42,r)); low=out&(l<need); Q[low]=OO[sd]+d[low]/l[low][:,None]*need[low][:,None]; print('lifted',low.sum(),'most',round(float((need-l)[low].max()),4) if low.any() else 0)
uv=np.empty(len(lo.data.loops)*2); lo.data.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); lv=np.empty(len(lo.data.loops),int); lo.data.loops.foreach_get('vertex_index',lv); key=np.c_[lv,np.round(uv*8191)].astype(int); _,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel()
out=dict(P=Q[lv[f]],N=NQ[lv[f]],UV=uv[f],T=iv.reshape(-1,3),O=np.array([OO[1],OO[-1]]),R=R,ab=np.array([a,b]),n=np.array([FR[1][1],FR[-1][1]]),c=np.array([FR[1][0],FR[-1][0]]),up=np.array([FR[1][2],FR[-1][2]]),rt=np.array([FR[1][3],FR[-1][3]]),ring=CF['ring'])
# ---- eye parts, on the sphere. Left (+x) first
def cap(sd,rad,ea,eb,NR,NA,cu=0,cv_=0):      # an oval patch of the sphere: (u,v) about the eye's middle
    p=[];q=[];t=[]; cc,nx,up,rt=FR[sd]
    def pt(rho,ph):
        x=cu+ea*rho*math.cos(ph); y=cv_+eb*rho*math.sin(ph); base=cc+rt*x+up*y; w=base-OO[sd]; w0=w-nx*(w@nx); z=math.sqrt(max(1e-6,rad*rad-w0@w0)); g=w0+nx*z; return OO[sd]+g,g/np.linalg.norm(g)
    for i in range(NR+1):
        for j in range(1 if i==0 else NA): a_,b_=pt(i/NR,2*math.pi*j/NA); p.append(a_); q.append(b_)
    I=lambda i,j:0 if i==0 else 1+(i-1)*NA+j%NA; t=[[0,I(1,j),I(1,j+1)] for j in range(NA)]+[x for i in range(1,NR) for j in range(NA) for x in ([I(i,j),I(i+1,j),I(i+1,j+1)],[I(i,j),I(i+1,j+1),I(i,j+1)])]; p=np.array(p);q=np.array(q);t=np.array(t); uvd=[[.5,.5]]+[[.5+.5*i/NR*math.cos(2*math.pi*j/NA),.5+.5*i/NR*math.sin(2*math.pi*j/NA)] for i in range(1,NR+1) for j in range(NA)]
    fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); 
    if (fn*q[t[:,0]]).sum()<0: t=t[:,::-1]
    return p,q,t,np.array(uvd)
def lid(sd,top,NE=16,NW=22):       # a shell round the ball, shut in this rest pose; its edge a soft round roll
    cc,nx,up,rt=FR[sd]; rr=R+.0022; p=[];q=[]; e0=-10 if top else -4; sg=1 if top else -1; rows=[(rr-.0030,e0),(rr-.001,e0-1.2*sg),(rr+.0010,e0-.9*sg),(rr+.0013,e0+1.5*sg),(rr+.0005,e0+6*sg)]+[(rr,e0+sg*k) for k in np.linspace(12,118,NE)]
    for rad,e in rows:
        for j in range(NW+1):
            az=math.radians(-88+176*j/NW); el=math.radians(e); g=nx*math.cos(el)*math.cos(az)+rt*math.sin(az)+up*math.sin(el)*math.cos(az); p.append(OO[sd]+g*rad); q.append(g)
    t=[]; W_=NW+1
    for i in range(len(rows)-1):
        for j in range(NW): k=i*W_+j; t+=[[k,k+1,k+W_+1],[k,k+W_+1,k+W_]]
    p=np.array(p);q=np.array(q);t=np.array(t); fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); 
    if (fn*q[t[:,0]]).sum()<0: t=t[:,::-1]
    nq=np.zeros_like(p); fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); 
    for k in range(3): np.add.at(nq,t[:,k],fn)
    return p,nq/(np.linalg.norm(nq,axis=1,keepdims=True)+1e-12),t
def ring(sd,rad,NA=64,NB=10):
    p=[];q=[];cc,nx,up,rt=FR[sd]; path=[]
    for j in range(NA): ph=2*math.pi*j/NA; x=a*1.035*math.cos(ph); y=b*1.03*math.sin(ph); w=cc+rt*x+up*y-OO[sd]; w0=w-nx*(w@nx); path.append(OO[sd]+w0+nx*math.sqrt(max(1e-6,(R+.0015)**2-w0@w0)))
    path=np.array(path)
    for j in range(NA):
        tg=un(path[(j+1)%NA]-path[j-1]); o_=un(path[j]-OO[sd]); s_=np.cross(tg,o_)
        for k in range(NB): t_=2*math.pi*k/NB; g=o_*math.cos(t_)+s_*math.sin(t_); p.append(path[j]+g*rad); q.append(g)
    t=[x for j in range(NA) for k in range(NB) for x in ([j*NB+k,((j+1)%NA)*NB+k,((j+1)%NA)*NB+(k+1)%NB],[j*NB+k,((j+1)%NA)*NB+(k+1)%NB,j*NB+(k+1)%NB])]; p=np.array(p);q=np.array(q);t=np.array(t); fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
    if (fn*q[t[:,0]]).sum()<0: t=t[:,::-1]
    return p,q,t
for sd,s_ in ((1,'L'),(-1,'R')):
    e=sd     # the big gleam sits up and toward the front of the face on both, as in his picture
    for nm,x in (('ball',cap(sd,R,a*1.05,b*1.05,10,40)),('glA',cap(sd,R+.0009,a*.34,b*.29,4,22,-sd*a*.02 if n=='ant' else sd*0,b*.42)),('glB',cap(sd,R+.0009,a*.16,b*.115,3,16,(a*.30)*(1 if sd>0 else -1)*(-1 if n=='turtle' else 1)*1.0,-b*.02)),('lidU',lid(sd,True)),('lidD',lid(sd,False)),('ring',ring(sd,CF['ring']))):
        out[nm+s_+'_P'],out[nm+s_+'_N'],out[nm+s_+'_T']=x[:3]
        if len(x)>3: out[nm+s_+'_UV']=x[3]
np.savez_compressed(W+n+'_low.npz',**out)
