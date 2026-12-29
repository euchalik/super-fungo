# foot.py [look] : (v1246, Eric: "The toe nails are hideous and the movement and bone structure is so gross and wrong") the bare leg: MakeHuman's body (CC0) as the ground form, then the anatomy on it:
# ankle bones, Achilles and its hollows, shin edge, extensor tendons fanning from the ankle to each toe, knuckles and the valleys between them, veins, creases over the toe joints, arch and heel;
# nail plates set into their beds. Skin baked with light scattering in it. -> work/legs/bare2.npy (bare-leg with picture, bare-nail) and t_bare.png
import sys; _A=sys.argv; sys.argv=['legs.py']; __name__='x'
exec(open('/home/claude/super-fungo/tools/plane/legs.py').read()); sys.argv=_A
from scipy.ndimage import gaussian_filter
D_=np.load(WL_+'sim_bare.npz',allow_pickle=True); P=D_['P']; F=[list(map(int,f)) for f in D_['F']]; J=dict(ankle=D_['ankle'],knee=D_['knee']); S0=sit(P,J,90)
o=mesh('leg',S0.tolist(),F); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y>J['knee'][1]+7],context='VERTS'); fs=[f for f in bm.faces if f.calc_center_median().z<5.2]; bmesh.ops.subdivide_edges(bm,edges=list({e for f in fs for e in f.edges}),cuts=1,use_grid_fill=True,smooth=.6); fs=[f for f in bm.faces if f.calc_center_median().z<2.4 and f.calc_center_median().y<3.6]; bmesh.ops.subdivide_edges(bm,edges=list({e for f in fs for e in f.edges}),cuts=1,use_grid_fill=True,smooth=.6); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(o.data); bm.free(); smooth(o)
# into the game's frame: toes turned out, tip at 0
ya=math.radians(SPLAY['bare']); R=np.array([[math.cos(ya),-math.sin(ya),0],[math.sin(ya),math.cos(ya),0],[0,0,1]]); pv=np.array([0,6.6,0]); V_=np.array([v.co[:] for v in o.data.vertices]); V_=(V_-pv)@R.T+pv; V_[:,1]-=V_[V_[:,2]<2.5][:,1].min(); V_[:,2]-=V_[:,2].min()
def put_(A): o.data.vertices.foreach_set('co',A.ravel()); o.data.update()
def nor(): n=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',n); return n.reshape(-1,3)
put_(V_); N_=nor(); G=lambda d,s: np.exp(-(d/s)**2)
OLD={p['name']:p for p in np.load(WL_+'feet.npy',allow_pickle=True)}; q=OLD['bare-nail']; np_=np.c_[q['pos'][:,0],-q['pos'][:,2],q['pos'][:,1]]
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
K_,w_=np.unique(np_.round(3),axis=0,return_inverse=True); w_=w_.ravel(); I_=w_[q['idx']]; _,lab=connected_components(coo_matrix((np.ones(len(I_)*2),(np.r_[I_[:,0],I_[:,1]],np.r_[I_[:,1],I_[:,2]])),(len(K_),len(K_))),False); NC=sorted([K_[lab==i].mean(0) for i in range(lab.max()+1) if (lab==i).sum()>30],key=lambda c:c[0]); print('nails at',np.round(NC,2))
AX=np.array([.05,5.35]); TOE=[]
for i,c in enumerate(NC[:5]):
    d=np.array([AX[0]+(i-2)*.16-c[0],AX[1]-c[1]]); d/=np.linalg.norm(d); d=d*.55+np.array([0,1])*.45; d/=np.linalg.norm(d); ln=(1.75,2.05,1.95,1.75,1.45)[i]; TOE.append(dict(c=c,d=d,m=c[:2]+d*ln,pip=c[:2]+d*(.72 if i else .80),dip=c[:2]+d*.36))
x,y,z=V_.T; up=np.clip((N_[:,2]+.05)/.35,0,1); top=up*(z<4.2); H=np.zeros(len(V_)); foot=(z<5.0)
def seg(a,b,px,py): ab=b-a; t=np.clip(((px-a[0])*ab[0]+(py-a[1])*ab[1])/(ab@ab),0,1); return np.hypot(px-a[0]-ab[0]*t,py-a[1]-ab[1]*t),t
for i,T in enumerate(TOE):
    A=np.array([AX[0]+(i-2)*.10,AX[1]+.25]); d,t=seg(T['m'],A,x,y); H+=top*(.050 if i==0 else (0,.030,.028,.024,.016)[i])*G(d,.13 if i else .16)*sst(0,.12,t+.02)*(1-(.45 if i==0 else .95)*sst(.35,.85,t))            # tendon
    r=np.hypot(x-T['m'][0],y-T['m'][1]); H+=top*(.075 if i in (0,4) else .045)*G(r,.34 if i==0 else .27)                                                                                  # knuckle
    if i<4: B=TOE[i+1]; M2=(T['m']+B['m'])/2; e=M2*.45+A*.55; d,t=seg(M2-T['d']*.1,e,x,y); H-=top*.026*G(d,.17)*(1-sst(.35,.8,t))
    n=np.array([-T['d'][1],T['d'][0]]); s=(x-T['pip'][0])*T['d'][0]+(y-T['pip'][1])*T['d'][1]; l=(x-T['pip'][0])*n[0]+(y-T['pip'][1])*n[1]; wid=.42 if i==0 else .25
    H+=top*.045*G(np.hypot(s,l*.8),.20)*(z<2.2); bend=s+.10*(l/wid)**2
    for k_,am in ((-.07,.55),(0,1),(.075,.6)): H-=top*.0085*am*G(bend-k_,.020)*G(l,wid*.8)*(z<2.2)
    s2=(x-T['dip'][0])*T['d'][0]+(y-T['dip'][1])*T['d'][1]
    if i: 
        for k_ in (-.03,.03): H-=top*.004*G(s2-k_+.05*(l/wid)**2,.016)*G(l,wid*.7)*(z<2.2)
E3=lambda c,s:np.exp(-(((x-c[0])/s[0])**2+((y-c[1])/s[1])**2+((z-c[2])/s[2])**2)); ax_,ay_=0.0,V_[(z>3.2)&(z<3.6)][:,1].mean(); xl,xr=V_[(z>3.1)&(z<3.9)][:,0].min(),V_[(z>3.1)&(z<3.9)][:,0].max(); print('ankle y',ay_.round(2),'x',xl.round(2),xr.round(2))
H+=.15*E3((xl,ay_-.10,3.75),(.55,.48,.52))+.20*E3((xr,ay_+.30,3.25),(.55,.42,.55))                       # inner ankle bone higher and further forward, outer one lower and further back
H-=.09*E3((xl,ay_-.05,2.95),(.5,.55,.26))+.08*E3((xr,ay_+.25,2.5),(.5,.5,.24))
yb=V_[(z>4.2)&(z<4.8)][:,1].max(); 
for sg,xx in ((-1,xl),(1,xr)): H-=.17*np.exp(-(((x-xx*.72)/.34)**2+((y-(yb-.55))/.38)**2))*sst(2.7,3.4,z)*sst(6.6,4.6,z)                                                               # hollows beside the Achilles
H+=.05*G(x-ax_,.22)*(N_[:,1]>.5)*sst(2.4,3.2,z)*sst(7.5,5.5,z); H-=.13*E3((-1.0,4.55,.55),(.55,1.15,.50))*(N_[:,0]<0)                                                                     # Achilles; arch
H+=.045*G(x+.28,.16)*(N_[:,1]<-.35)*sst(4.4,6,z)*sst(15.5,13,z)                                         # the shin's edge
def poly(Q,w,a):
    global H
    dd=np.full(len(x),9.)
    for a_,b_ in zip(Q,Q[1:]): dd=np.minimum(dd,seg(np.array(a_),np.array(b_),x,y)[0])
    H+=top*a*G(dd,w); return top*G(dd,w*1.6)
m=[T['m'] for T in TOE]; vein=poly([m[1]*.5+m[2]*.5+[0,.2],(m[1]+m[2])/2+[-.1,.75],m[1]+[.05,1.35],m[0]+[.55,2.0],(xl*.75,5.2)],.07,.013)+poly([(m[3]+m[4])/2+[0,.25],m[3]+[.05,.9],m[2]+[.15,1.25],m[1]+[.15,1.35]],.06,.010)
H*=foot|(z>4)
# the nail beds: smooth plates found by fitting the toe's own top
bv=BVHTree.FromPolygons(V_.tolist(),[p.vertices[:] for p in o.data.polygons]); PL=[]; bed=np.zeros(len(x)); rim=np.zeros(len(x))
for i,T in enumerate(TOE):
    d=-T['d']; n=np.array([d[1],-d[0]]); hw=(.30,.170,.162,.152,.130)[i]; hl=(.335,.20,.19,.175,.135)[i]; c=np.array(T['c'][:2]); near=(np.hypot(x-c[0],y-c[1])<(.5 if i==0 else .28))&(z<2.0)&(N_[:,2]>.15); nn=N_[near].mean(0); nn/=np.linalg.norm(nn); nn=nn*.75+np.array([0,0,1])*.25; nn/=np.linalg.norm(nn)
    u=np.array([n[0],n[1],0.]); u-=nn*(u@nn); u/=np.linalg.norm(u); v=np.cross(nn,u); v*=np.sign(v[:2]@d); cz=np.median(V_[near][:,2]); C0=np.array([c[0],c[1],cz]); 
    # sideways to the middle of the toe
    sl=(np.abs((V_-C0)@v)<.12)&(z<2.2)&(np.abs((V_-C0)@u)<hw*2.0); a_=(V_[sl]-C0)@u; C0=C0+u*(np.percentile(a_,3)+np.percentile(a_,97))/2*.8
    U,W=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,13)); A=[];b=[]
    for a1,a2 in zip(U.ravel(),W.ravel()):
        p=C0+u*a1*hw+v*a2*hl+nn*1.2; h=bv.ray_cast(V(p),V(-nn))[0]
        if h: A.append([1,a1,a2,a1*a1,a2*a2]); b.append(1.2-(p-np.array(h)).dot(nn))
    A=np.array(A); b=np.array(b); cf=np.linalg.lstsq(A,b,rcond=None)[0]; res=np.abs(A@cf-b); ok=res<np.percentile(res,80); cf=np.linalg.lstsq(A[ok],b[ok],rcond=None)[0]; cf[3]=min(cf[3],-.16*hw-.02); cf[3]=max(cf[3],-.55*hw); cf[4]=np.clip(cf[4],-.10*hl,0); hf=lambda a1,a2:cf[0]+cf[1]*a1+cf[2]*a2+cf[3]*a1*a1+cf[4]*a2*a2
    PL.append((C0,u,v,nn,hw,hl,hf)); Q=V_-C0; a1=Q@u/hw; a2=Q@v/hl; a3=Q@nn; e=(np.abs(a1)**3.2+np.abs(a2)**3.0)**(1/3.1); on=(np.abs(a3-hf(np.clip(a1,-1.3,1.3),np.clip(a2,-1.3,1.3)))<.22)&(N_[:,2]>-.2)
    tgt=hf(a1,a2)-.035; k=on*sst(1.06,.92,e); bed=np.maximum(bed,k); V_+= (nn[None]*(tgt-a3)[:,None])*k[:,None]; rim+=on*G(e-1.16,.10)*(a2<.55)*(.030 if i==0 else .022)
H=H*(1-bed)+rim*(1-bed); put_(V_+N_*H[:,None]); 
for it in range(2):                                                                                                   # one light pass so nothing is razor sharp
    A=np.array([v.co[:] for v in o.data.vertices]); e=np.array([ed.vertices[:] for ed in o.data.edges]); S1=A*3; cn=np.full(len(A),3.); np.add.at(S1,e[:,0],A[e[:,1]]); np.add.at(S1,e[:,1],A[e[:,0]]); np.add.at(cn,e[:,0],1); np.add.at(cn,e[:,1],1); put_(S1/cn[:,None])
A=np.array([v.co[:] for v in o.data.vertices]); A[:,2]=np.maximum(A[:,2]-A[:,2].min(),0); lowz=.05; put_(A); V_=A
# the nails
def nail(i):
    C0,u,v,nn,hw,hl,hf=PL[i]; rows=[]; M=44; rr=[0,.25,.5,.7,.85,.94,.99,1.0,1.0]; dz=[.030,.030,.029,.027,.022,.013,.002,-.03,-.07]
    for r,dh in zip(rr,dz):
        row=[]
        for j in range(M):
            t=2*math.pi*j/M; ct,st=math.cos(t),math.sin(t); ex=2/(3.4 if st>0 else 2.5); a1=math.copysign(abs(ct)**ex,ct)*r; a2=math.copysign(abs(st)**(2/(3.0 if st>0 else 2.4)),st)*r*(1.02 if st>0 else 1.0); row.append(V(tuple(C0+u*a1*hw+v*a2*hl+nn*(hf(a1,a2)+dh*(1.2 if i==0 else 1.)))))
        rows.append(row)
    g=grid('nail',rows,True); b_=bmesh.new(); b_.from_mesh(g.data); bmesh.ops.remove_doubles(b_,verts=b_.verts,dist=1e-4); bmesh.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(g.data); b_.free()
    if sum(f.normal.dot(V(tuple(nn)))*f.area for f in g.data.polygons)<0: g.data.flip_normals()
    return smooth(g)
NL=join([nail(i) for i in range(5)],'nail'); N_=nor(); x,y,z=V_.T
# skin
J2=dict(ankle=(0,ay_,3.35),knee=(0,ay_,float(D_['knee'][2]))); Cs=skincol(V_,J2,True,True); red=np.array(lin((214,96,84))); blu=np.array(lin((150,150,160))); k=np.zeros(len(x))
for i,T in enumerate(TOE): k+=.30*G(np.hypot(x-T['pip'][0],y-T['pip'][1]),.22)*(z<2.2)+.12*G(np.hypot(x-T['m'][0],y-T['m'][1]),.3)*top; k+=.28*G(np.hypot(x-T['c'][0]+T['d'][0]*.25,y-T['c'][1]+T['d'][1]*.25),.28)*(z<1.6)
k+=.18*E3((xl,ay_-.1,3.75),(.6,.4,.4))+.18*E3((xr,ay_+.3,3.25),(.6,.4,.4)); k=np.clip(k+.35*sst(.45,.0,z)*(z<.6),0,.6)[:,None]; Cs=Cs*(1-k)+red*k; vk=np.clip(vein,0,1)[:,None]*.13; Cs=Cs*(1-vk)+blu*vk; crease=np.clip(-H*9,0,.14)[:,None]*(z<2.4)[:,None]; Cs=Cs*(1-crease)+red*.45*crease
np.savez('/tmp/f1.npz',n=2,P0=V_,F0=np.array([list(p.vertices)+[p.vertices[-1]]*(4-len(p.vertices)) for p in o.data.polygons],object),C0=Cs,P1=np.array([v.co[:] for v in NL.data.vertices]),F1=np.array([list(p.vertices) for p in NL.data.polygons],object),C1=np.tile(lin((178,52,66)),(len(NL.data.vertices),1)))
if 'look' in sys.argv: print('verts',len(V_)); sys.exit()
# ---- the game's own copy: fewer corners, one picture with the skin's light in it
W_='/home/claude/work/legs/'; me=o.data; a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[Cs,np.ones(len(Cs))].astype(np.float32).ravel())
lo=o.copy(); lo.data=o.data.copy(); bpy.context.scene.collection.objects.link(lo)
bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active=lo; md=lo.modifiers.new('d','DECIMATE'); md.ratio=15000/sum(len(p.vertices)-2 for p in lo.data.polygons); md.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
real=np.array([v.co[:] for v in lo.data.vertices]); zz=real[:,2]; w=real.copy(); k=sst(4.5,6.5,zz); w[:,2]=np.where(zz>5,5+(zz-5)*.38,zz); w[:,0]*=1-.45*k; w[:,1]=w[:,1]*(1-.45*k); toe=1+.7*sst(3.4,1.8,w[:,1])*sst(3,2,zz); w*=toe[:,None]; lo.data.vertices.foreach_set('co',w.ravel()); lo.data.update()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(48),island_margin=.004,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); lo.data.vertices.foreach_set('co',real.ravel()); lo.data.update(); smooth(lo)
# the shin and calf: rolled out as one plain sheet with its join down the back; the foot's own pieces keep the rest of the picture
uvl=lo.data.uv_layers.active.data; UV=np.zeros(len(lo.data.loops)*2); uvl.foreach_get('uv',UV); UV=UV.reshape(-1,2); lg=np.zeros(len(UV),bool); ztop=real[:,2].max()
cy_=np.array([[(real[np.abs(real[:,2]-h)<.8][:,k_].min()+real[np.abs(real[:,2]-h)<.8][:,k_].max())/2 for k_ in (0,1)] for h in np.arange(4.5,ztop,.5)]); hs_=np.arange(4.5,ztop,.5); cx=np.interp(real[:,2],hs_,cy_[:,0]); cyy=np.interp(real[:,2],hs_,cy_[:,1]); th=np.arctan2(real[:,0]-cx,-(real[:,1]-cyy))
for p in lo.data.polygons:
    vs=list(p.vertices)
    if min(real[v][2] for v in vs)<4.7: continue
    t=np.array([th[v] for v in vs]); 
    if t.max()-t.min()>math.pi: t=np.where(t<0,t+2*math.pi,t)
    for li,v,tt in zip(p.loop_indices,vs,t): UV[li]=(.765+.20*(tt+math.pi)/(2*math.pi)*.97,.01+.98*(real[v][2]-4.6)/(ztop-4.6)); lg[li]=True
q_=UV[~lg]; UV[~lg]=(q_-q_.min(0))/(q_.max(0)-q_.min(0)).max()*.745+.004; uvl.foreach_set('uv',UV.ravel())
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'
m=bpy.data.materials.new('sk'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=.12; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Radius'].default_value=(.30,.11,.06); b.inputs['Subsurface Scale'].default_value=.8; vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='c'; nt.links.new(vc.outputs[0],b.inputs['Base Color']); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=16; nz.inputs['Detail'].default_value=4; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.05; nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); o.data.materials.clear(); o.data.materials.append(m)
for q in [q for q in bpy.context.scene.objects if q.type=='MESH' and q not in (o,lo)]: q.hide_render=q is not NL
fl=box('fl',(0,5,-.15),(40,40,.1),0); fm=bpy.data.materials.new('fl'); fm.use_nodes=True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.12,.30,1); fl.data.materials.append(fm)
for (e,s,l) in ((3000,14,(-9,-13,17)),(1500,14,(11,-9,13)),(900,16,(0,22,16))): L=bpy.data.lights.new('a','AREA'); L.size=s; L.energy=e; ao=link(L,'a'); ao.location=l; ao.rotation_euler=(V((0,4,2))-ao.location).to_track_quat('-Z','Y').to_euler()
sc.world=sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,1,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=.55
im=bpy.data.images.new('bk',1536,1536); lm=bpy.data.materials.new('lm'); lm.use_nodes=True; t=lm.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; lm.node_tree.nodes.active=t; lo.data.materials.clear(); lo.data.materials.append(lm)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; bpy.ops.object.bake(type='COMBINED',use_selected_to_active=True,cage_extrusion=.06,max_ray_distance=.14,margin=12)
im.filepath_raw=W_+'t_bare_raw.png'; im.file_format='PNG'; im.save(); import cv2; T=cv2.imread(W_+'t_bare_raw.png'); T=cv2.bilateralFilter(T,5,14,2.0); k=cv2.GaussianBlur(np.clip((118-T[:,:,1].astype(np.float32))/62,0,1)*(T.max(2)>3),(0,0),2)[:,:,None]*.88; T=np.clip(T*(1-k)+np.array([128,146,206.])*k,0,255).astype(np.uint8);      # the sole lay on a dark floor in the bake and came out blood red: skin again
 cv2.imwrite(W_+'t_bare.png',T); print('skin mean',T.mean((0,1)))
def pack(ob,name,mat,col):
    me=ob.data; me.calc_loop_triangles(); nl=len(me.loops); vi=np.zeros(nl,int); me.loops.foreach_get('vertex_index',vi); N=np.zeros(nl*3); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); P_=np.array([v.co[:] for v in me.vertices])[vi]; uv=np.zeros(nl*2)
    if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv',uv)
    uv=uv.reshape(-1,2); tr=np.array([t.loops[:] for t in me.loop_triangles]); key=np.round(np.c_[P_,N,uv],4); K_,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); g=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]].astype(np.float32); print(name,len(f),'corners',len(tr),'faces')
    return dict(name=name,mat=mat,pos=g(P_[f]),nrm=g(N[f]),col=np.tile(np.r_[col,1.],(len(f),1)).astype(np.float32),idx=iv[tr],uv=uv[f].astype(np.float32),double=False)
np.save(W_+'bare2.npy',np.array([pack(lo,'bare-leg','bare-leg',(1,1,1)),pack(NL,'bare-nail','bare-nail',lin((186,50,66)))],object),allow_pickle=True)
