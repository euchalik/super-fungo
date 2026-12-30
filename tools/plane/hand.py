# hand.py [look] : (v1255, Eric: "her hand swipes players when they approach the window if not defeated") Monica's left forearm and hand. MakeHuman's body (CC0), the one her legs come from: palm creases, knuckles, long red nails, a red knitted cuff. Skin lit and baked in Cycles as the foot was.
# -> work/legs/arm.npy + t_arm.png + arm.json (where it bends). In the game: +z out of the seat toward us, +y the back of the hand, +x her little finger's side; elbow at 0
import sys; _look='look' in sys.argv; sys.argv=['legs.py']; __name__='x'
exec(open('/home/claude/super-fungo/tools/plane/legs.py').read().split("if __name__")[0]); fresh(); import json,cv2; from scipy.spatial import cKDTree
A,fs=body('female',.2); JG={}; g=''
for l in open(MH+'3dobjs/base.obj'):
    t=l.split()
    if t and t[0]=='g': g=t[1]
    elif t and t[0]=='f' and g.startswith('joint-l-'): JG.setdefault(g[8:],set()).update(int(q.split('/')[0])-1 for q in t[1:])
J={k:A[list(v)].mean(0) for k,v in JG.items()}; un=lambda v:v/np.linalg.norm(v)
E_,W_1=J['elbow'],J['hand']; f=un(W_1-E_); acr=J['finger-5-1']-J['finger-2-1']; hf=un(J['finger-3-1']-W_1); dn=un(np.cross(acr,hf))
if dn[2]<0: dn=-dn                                     # the back of the hand looks up and out
d=un(dn-f*dn.dot(f)); x=np.cross(d,f); R=np.array([x,d,f]); S=HK*1.06; T=lambda P:(P-E_)@R.T*S
P=T(A); J={k:T(v) for k,v in J.items()}; print('little finger side',(J['finger-5-1']-J['finger-2-1']).round(2)); print({k:J[k].round(2).tolist() for k in ('hand','finger-1-2','finger-1-4','finger-2-1','finger-3-1','finger-3-2','finger-3-4','finger-5-1','finger-5-4')})
F=[q for q in fs if all(A[i,0]>1.55 for i in q) and all(P[i,2]>-2.4 for i in q)]; par={i:i for q in F for i in q}
def fd(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for q in F:
    for w in q[1:]: par[fd(w)]=fd(q[0])
r=fd(int(np.argmin([np.linalg.norm(P[i]-J['finger-3-4']) if i in par else 9e9 for i in range(len(P))]))); F=[q for q in F if fd(q[0])==r]
# straight at the wrist: the hand turned in line with the forearm, eased over the joint
wz=J['hand'][2]; hv=J['finger-3-1']-J['hand']; ay=math.atan2(hv[0],hv[2]); ax=math.atan2(hv[1],math.hypot(hv[0],hv[2])); print('wrist turn',round(math.degrees(ay)),round(math.degrees(ax)))
def straight(Q):
    Q=np.atleast_2d(np.array(Q,float)).copy(); k=np.clip((Q[:,2]-wz+.7)/1.4,0,1); k=k*k*(3-2*k); q=Q-J['hand']; a=-ay*k; q=np.c_[q[:,0]*np.cos(a)+q[:,2]*np.sin(a),q[:,1],-q[:,0]*np.sin(a)+q[:,2]*np.cos(a)]; b=ax*k; q=np.c_[q[:,0],q[:,1]*np.cos(b)-q[:,2]*np.sin(b),q[:,1]*np.sin(b)+q[:,2]*np.cos(b)]; return q+J['hand']
P=straight(P); J0=J; J={k:straight(v)[0] for k,v in J.items()}
u=np.unique(sum(F,[])); m={a:i for i,a in enumerate(u)}; o=mesh('arm',P[u].tolist(),[[m[i] for i in q] for q in F]); mod(o,'SUBSURF',levels=3); smooth(o); Q=np.array([v.co[:] for v in o.data.vertices]); N=np.array([v.normal[:] for v in o.data.vertices])
# creases: the lines of the palm, the folds of each finger, wrinkles over the knuckles
rng=np.random.default_rng(2); fing=[[J['finger-%d-%d'%(a,b)] for b in (1,2,3,4)] for a in (1,2,3,4,5)]
def seg(a,b,k=14): return [a+(b-a)*t for t in np.linspace(0,1,k)]
K1,K2,K3,K4,K5=[q[0] for q in fing]; Wj=J['hand']; palm=N[:,1]<-.15; dep=np.zeros(len(Q)); red=np.zeros(len(Q))
def line(pts,wd,amt):          # a crease on the palm's side
    p=np.array(pts); t=cKDTree(p[:,[0,2]]); di,_=t.query(Q[:,[0,2]]); k=np.exp(-(di/wd)**2)*palm*(Q[:,2]>wz-.5); return k*amt
def bz(a,b,c): t=np.linspace(0,1,40)[:,None]; return a*(1-t)**2+2*b*t*(1-t)+c*t*t
sd=K5-K2; fw=np.array([0,0,1.]); 
for L in (bz(K5+fw*-.55+sd*.12,(K3+K4)/2+fw*-.75,K2+(K3-K2)*.6+fw*.05), bz(K2+fw*-.45-sd*.18,(K3+Wj)/2+fw*.35,K5*.55+Wj*.45+sd*.10), bz(K2+fw*-.5-sd*.18,(K3+Wj)/2-sd*.02,Wj+fw*.45-sd*.05)): dep+=line(L,.055,.055)
for i,q in enumerate(fing):
    for j,p in enumerate(q[:3]):
        if j==0 and i==0: continue
        dr=un(q[min(j+1,3)]-q[max(j-1,0)]); c=p+(dr*.62 if j==0 else 0); ds=np.linalg.norm(Q-c,axis=1); s=(Q-c)@dr; rad=.62 if j<2 else .5; near=np.exp(-(ds/rad)**4)
        for off in ((-.05,.07) if j else (0,)): dep+=near*np.exp(-((s-off)/.035)**2)*np.clip(-N[:,1]*1.4,0,1)*.045
        if j: 
            for off in (-.16,-.06,.05,.15): dep+=near*np.exp(-((s-off)/.028)**2)*np.clip(N[:,1]*1.3-.2,0,1)*.030
            red+=near*np.clip(N[:,1],0,1)*.5
        else: red+=near*np.clip(N[:,1],0,1)*.35
    tip=q[3]; red+=np.exp(-(np.linalg.norm(Q-tip,axis=1)/.45)**2)*.8
for w0 in (-.10,.09): dep+=np.exp(-((Q[:,2]-wz-w0+.05*np.sin(Q[:,0]*2))/.035)**2)*np.clip(-N[:,1]*1.3,0,1)*.04
dep=np.clip(dep,0,.075); red+=palm*np.exp(-(np.linalg.norm(Q-(K1+K2+Wj)/3,axis=1)/.9)**2)*.6+palm*np.exp(-(np.linalg.norm(Q-(K5*.6+Wj*.4),axis=1)/.8)**2)*.5
# four tendons fanning over the back of the hand
for q in fing[1:]:
    a=Wj+(q[0]-Wj)*.25; b=q[0]; t=np.clip(((Q-a)@(b-a))/((b-a)@(b-a)),0,1); di=np.linalg.norm((Q-(a+(b-a)*t[:,None]))[:,[0,2]],axis=1); Q[:]+=N*(np.exp(-(di/.10)**2)*np.clip(N[:,1],0,1)*np.sin(np.pi*np.clip(t,0.02,.98))*.035)[:,None]
Q-=N*dep[:,None]; o.data.vertices.foreach_set('co',Q.ravel()); o.data.update()
base=np.array(lin((232,186,158))); rosy=np.array(lin((222,136,116))); dark=np.array(lin((186,118,96))); k=np.clip(red,0,1)[:,None]*.55; c=base*(1-k)+rosy*k; k=np.clip(dep/.06,0,1)[:,None]*.6; c=c*(1-k)+dark*k; at=o.data.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel())
# nails: long, almond shaped, bowed across and along, laid on the back of each fingertip
nv=[];nf=[]; tr=cKDTree(Q)
for i,q in enumerate(fing):
    dr=un(q[3]-q[2]); tip=q[3]; c0=tip-dr*.10; nb=Q[np.linalg.norm(Q-c0,axis=1)<.42]; Nb=N[np.linalg.norm(Q-c0,axis=1)<.42]; end=nb[np.argmax((nb-tip)@dr)]
    up=np.array([0,1.,0]) if i else un(-J['finger-1-1']*0+np.array([-.55,.8,0])); up=un(up-dr*up.dot(dr)); si=np.cross(dr,up); e=(end-tip)@dr; w=np.ptp(nb@si)*.40; mid=((nb@si).max()+(nb@si).min())/2; L0=e-.52; L1=e+.42*(1 if i else .8); b0=len(nv); U,Vn=9,12
    for a in range(Vn):
        t=a/(Vn-1); s=L0+(L1-L0)*t; hw=w*(math.sin(min(1,t/.16)*math.pi/2)**.7*(1 if t<.55 else math.sqrt(max(0.004,1-((t-.55)/.46)**2.2))))
        for b in range(U):
            v=(b/(U-1)*2-1); p=tip+dr*s+si*(mid-tip@si+v*hw); th=nb[(np.abs((nb-tip)@dr-min(s,e-.16))<.14)]; top_=(th@up).max() if len(th) else tip@up; h=top_+.022-.55*w*(1-math.sqrt(1-(.88*v*hw/w)**2))-.16*max(0,t-.5)**2*2; p=p+up*(h-p@up); nv.append(tuple(p))
    nf+=[[b0+a*U+b,b0+a*U+b+1,b0+(a+1)*U+b+1,b0+(a+1)*U+b] for a in range(Vn-1) for b in range(U-1)]
NL=mesh('nail',nv,nf); sm=NL.modifiers.new('s','SOLIDIFY'); sm.thickness=.035; sm.offset=-1; act(NL); bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); smooth(NL)
# the light mesh, unwrapped: the forearm as a sheet, the hand by its sides
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.duplicate(); lo=bpy.context.object; md=lo.modifiers.new('d','DECIMATE'); md.ratio=11000/sum(len(p.vertices)-2 for p in lo.data.polygons); md.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.004,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); smooth(lo)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'
m=bpy.data.materials.new('sk'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=.12; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Radius'].default_value=(.30,.11,.06); b.inputs['Subsurface Scale'].default_value=.6; vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='c'; nt.links.new(vc.outputs[0],b.inputs['Base Color']); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=16; nz.inputs['Detail'].default_value=4; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.05; nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); o.data.materials.clear(); o.data.materials.append(m)
nm=bpy.data.materials.new('n'); nm.use_nodes=True; q=nm.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(*lin((186,30,50)),1); q.inputs['Roughness'].default_value=.15; NL.data.materials.append(nm)
ct=V((0,0,6)); 
for (e,s_,l) in ((2600,14,(-9,14,12)),(1700,14,(9,-13,12)),(1500,14,(0,6,22)),(700,14,(12,8,0))): L=bpy.data.lights.new('a','AREA'); L.size=s_; L.energy=e; q=link(L,'a'); q.location=l; q.rotation_euler=(ct-q.location).to_track_quat('-Z','Y').to_euler()
sc.world=sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.85,.88,1,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=.6
if _look:
    lo.hide_render=True
    for n,cam in (('palm',(3,-13,13)),('back',(-4,14,12)),('side',(-15,2,8))): preview('/tmp/arm_%s.jpg'%n,cam,(0,0,8.0),(620,620),40,40,0)
    sys.exit()
im=bpy.data.images.new('bk',1024,1024); lm=bpy.data.materials.new('lm'); lm.use_nodes=True; t=lm.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; lm.node_tree.nodes.active=t; lo.data.materials.clear(); lo.data.materials.append(lm)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; bpy.ops.object.bake(type='COMBINED',use_selected_to_active=True,cage_extrusion=.05,max_ray_distance=.12,margin=10)
WL='/home/claude/work/legs/'; im.filepath_raw=WL+'t_arm_raw.png'; im.file_format='PNG'; im.save(); T_=cv2.bilateralFilter(cv2.imread(WL+'t_arm_raw.png')[:,:,:3],5,12,2.0); cv2.imwrite(WL+'t_arm.png',T_); print('skin mean',T_[T_.max(2)>3].mean(0))
# the cuff: a red ribbed sleeve, pushed up in folds, that runs back and down behind the seat
def pack(ob,name,col,uvs=True):
    me=ob.data; me.calc_loop_triangles(); nl=len(me.loops); vi=np.zeros(nl,int); me.loops.foreach_get('vertex_index',vi); Nn=np.zeros(nl*3); me.corner_normals.foreach_get('vector',Nn); Nn=Nn.reshape(-1,3); P_=np.array([v.co[:] for v in me.vertices])[vi]; uv=np.zeros(nl*2)
    if uvs and me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv',uv)
    uv=uv.reshape(-1,2); cc=np.tile(np.r_[col,1.],(nl,1)) if np.ndim(col)==1 else np.c_[np.array(col)[vi],np.ones(nl)]; tr=np.array([t.loops[:] for t in me.loop_triangles]); key=np.round(np.c_[P_,Nn,uv],4); K_,f_,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); print(name,len(tr),'faces'); return dict(name=name,mat=name,pos=P_[f_].astype(np.float32),nrm=Nn[f_].astype(np.float32),col=cc[f_].astype(np.float32),idx=iv[tr],uv=uv[f_].astype(np.float32),double=False)
out=[pack(lo,'arm-skin',(.60,.56,.54)),pack(NL,'arm-nail',lin((158,18,38)))]
zs=np.r_[3.55,3.42,3.45,np.linspace(3.55,-9,76)]; M_=64; q3=Q[(Q[:,2]>3)&(Q[:,2]<4)]; r0=max(np.ptp(q3[:,0]),np.ptp(q3[:,1]))/2; cx,cy=(q3[:,0].max()+q3[:,0].min())/2,(q3[:,1].max()+q3[:,1].min())/2; sv=[];sf=[];sc_=[]
for a,z in enumerate(zs):
    for b in range(M_):
        th=2*math.pi*b/M_; s=max(0,3.55-z); cuff=1-np.clip((s-.95)/.25,0,1); fold=(1-cuff)*(.075*math.sin(s*3.6+1.1*math.sin(th+.6)+.5*math.sin(2*th))+.055*math.sin(s*6.3+1.7*math.sin(th*2+2)))*math.exp(-max(0,s-6)*.12); r=r0*1.07+.10*cuff+.24*(1-cuff)*min(1,s/2.2)+.035*s*(1-cuff)*.8+fold+(.018*math.cos(th*16) if cuff>.5 else 0)
        if a==0: r=r0*1.0
        if a==1: r=r0*1.10+.04
        sv.append((cx*(1-min(1,s/5))+math.cos(th)*r,cy*(1-min(1,s/5))+math.sin(th)*r,z)); sc_.append((.80+1.5*fold-(.10 if abs(s-1.05)<.10 else 0)+(.07*math.cos(th*16) if cuff>.5 else 0))*(.5 if a==0 else 1))
SL=mesh('sleeve',sv,[[a*M_+b,(a+1)*M_+b,(a+1)*M_+(b+1)%M_,a*M_+(b+1)%M_] for a in range(len(zs)-1) for b in range(M_)]); bpy.context.view_layer.objects.active=SL
if np.dot(np.array(SL.data.polygons[M_*60].normal),np.array(SL.data.polygons[M_*60].center)*np.array([1,1,0]))<0: SL.data.flip_normals()
smooth(SL); out.append(pack(SL,'arm-sleeve',np.clip(np.array(sc_),.35,1.15)[:,None]*np.array(lin((150,28,42))),False)); np.save(WL+'arm.npy',np.array(out,object),allow_pickle=True)
json.dump(dict(w=[float(J['hand'][1]),float(wz)],k=[float(J['finger-3-1'][1]),float(np.mean([J['finger-%d-1'%i][2] for i in (2,3,4,5)]))],p=[float(J['finger-3-2'][1]),float(np.mean([J['finger-%d-2'%i][2] for i in (2,3,4,5)]))],tip=float(J['finger-3-4'][2])),open(WL+'arm.json','w')); print(open(WL+'arm.json').read())
