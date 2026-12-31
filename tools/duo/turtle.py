# turtle.py [look] : Eric's turtle on Fungo's 60-bone skeleton, in Blender -> turtle_zb.json (playable), work/duo/turtle_rig.blend, turtle_skin.npz (for the one who stands in the tutorial, npc.py)
# Legs, hips and spine keep the family's joints and moves exactly; neck and arms have his own joints, so every move is chained again through them. Shell, belly plate and collar are one hard piece. Roll: he pulls into his shell.
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/duo'); import gait,rollshell
import bpy,numpy as np,sys,json,gzip,base64,math,cv2,os; from mathutils import Matrix,Vector as V,Quaternion
look='look' in sys.argv; G='/home/claude/super-fungo/'; W='/home/claude/work/duo/'; Z=np.load(W+'turtle_low.npz')
load=lambda n:json.load(open(G+n+'.json')) if os.path.exists(G+n+'.json') else json.loads(gzip.open(G+n+'.gz.wasm').read())
SRC=load('jawa3_zb'); HD=load('hood_zb'); BN=[b['n'] for b in SRC['bones']]; BI={n:i for i,n in enumerate(BN)}; M0={b['n']:np.array(b['m'],float).reshape(4,4) for b in SRC['bones']}
DY=-.05; P,N,UV,T=gait.refine(Z['P']+[0,DY,0],Z['N'],Z['UV'],Z['T'],lambda p:(p[:,2]<.33)&(np.abs(p[:,0])<.16)&(p[:,2]>.10)&(p[:,1]<.07),rounds=2); print('verts',len(Z['P']),'->',len(P))
# ---- joints
M1={k:v.copy() for k,v in M0.items()}; J=dict(head=(0,-.045,.705))
for s,S in ((1,'L'),(-1,'R')): J.update({'upper_arm.'+S:(.135*s,-.015,.640),'forearm.'+S:(.290*s,-.022,.638),'hand.'+S:(.405*s,-.045,.636),'thumb.'+S:(.455*s,-.10,.615)})
# (v1262) his own hips, knees, ankles and the ball of the foot: the family's ankle sits on the floor inside his foot
for s,S in ((1,'L'),(-1,'R')): J.update({'thigh.'+S:(.095*s,-.012,.360),'shin.'+S:(.097*s,-.015,.250),'foot.'+S:(.100*s,-.004,.157),'toe.'+S:((.100+.125*math.sin(math.radians(33)))*s,-.004-.125*math.cos(math.radians(33)),.012)})
J={k:np.array(v,float) for k,v in J.items()}
for k,v in J.items(): M1[k][:3,3]=v
inv=np.linalg.inv
def trs(r):
    q=Quaternion(r[:4]).normalized(); m=np.eye(4); m[:3,:3]=np.array(q.to_matrix())*np.array(r[7:10] if len(r)>7 else (1,1,1)); m[:3,3]=r[4:7]; return m
def orot(m):      # the pure turn in m
    u,_,v=np.linalg.svd(m[:3,:3]); return u@v
# ---- weights
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); tex=cv2.imread(W+'turtle_tex.png')[:,:,::-1].astype(float); px=tex[np.clip(((1-UV[:,1])*1024).astype(int),0,1023),np.clip((UV[:,0]*1024).astype(int),0,1023)]
hsv=lambda c:(c[:,1]-np.maximum(c[:,0],c[:,2]))/np.maximum(1,c.max(1)); green=(hsv(px)>.20)&(px[:,1]>62)      # skin; shell is a dark gray-green, the plate yellow, the collar pink
x,y,z=P.T; ax=np.abs(x); WT={}
def add(b,w): WT[b]=WT.get(b,0)+w
arm=ss(.125,.185,ax)*ss(.52,.57,z)*(1-ss(.715,.74,z))*green; arm=np.where((ax>.200)&(z>.5),1.,arm)
headw=ss(.690,.735,z)*(y<.12); headw=np.where((ax<.15)&green&(z>.72)&(y<.10),np.maximum(headw,ss(.70,.74,z)),headw*green); headw*=1-arm; headw=np.where((z<.82)&(y>.028),0,headw); headw=np.where((z>.80)&(y<.075),1.,headw)
leg=(1-ss(.275,.360,z))*np.where(green,1,0.); leg=np.where(z<.20,1.,leg); leg*=1-arm
body=np.clip(1-arm-headw-leg,0,1); add('spine',body); add('head',headw)
for s,S in ((1,'L'),(-1,'R')):
    m=(x*s>0); a=arm*m; fe=ss(.255,.325,ax); ha=ss(.375,.435,ax); add('upper_arm.'+S,a*(1-fe)); add('forearm.'+S,a*fe*(1-ha)); add('hand.'+S,a*fe*ha)
    l=leg*m; sh=1-ss(.215,.285,z); ft=1-ss(.148,.180,z); fwd=-(y*math.cos(math.radians(33))-(x*s-.095)*math.sin(math.radians(33))); ft=np.maximum(ft,ss(.045,.075,fwd)*(z<.19)); to=ft*ss(.085,.165,fwd); hp=0*z
    add('hips',l*hp*.6); l2=l*(1-hp*.6); add('thigh.'+S,l2*(1-sh)); add('shin.'+S,l2*sh*(1-ft)); add('foot.'+S,l2*sh*(ft-to)); add('toe.'+S,l2*sh*to)
B=list(WT); WM=np.array([WT[b]*np.ones(len(P)) for b in B]).T
# smooth over the welded surface, but never across onto the hard shell
from scipy.spatial import cKDTree; import scipy.sparse as sp
_,f,iv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); t=iv[T]; e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(f),)*2).tocsr(); A.data[:]=1; w=WM[f]; hard=((~green[f])&(z[f]>.24))|((z[f]>.60)&(z[f]<.82)&(y[f]>.028)&(ax[f]<.20)); w0=w.copy(); D=1/np.asarray(A.sum(1)).ravel()
hard&=~((z[f]>.72)&(y[f]<.075)); hard&=ax[f]<.205; hard&=~((ax[f]>.12)&(y[f]<.06)&(z[f]>.59)&(z[f]<.69)&(green[f])); w0[hard]=0; w0[hard,B.index('spine')]=1
# (v1267) where a leg comes out of the shell its skin holds on to the shell and lets go over a hand's breadth: no fringe of spikes when he leans far back
lg=[B.index(b+S) for b in ('thigh.','shin.') for S in 'LR']; pf=P[f]; hz=hard&(z[f]<.42); dh,_=cKDTree(pf[hz]).query(pf); kf=ss(.0,.060,dh); kf=np.where(z[f]>.215,kf,1.); cut=w0[:,lg]*(1-kf)[:,None]; w0[:,lg]-=cut; w0[:,B.index('spine')]+=cut.sum(1); w=w0.copy(); w[hard]=w0[hard]
for _ in range(16): w=.5*w+.5*(D[:,None]*(A@w)); w[hard]=w0[hard]
WM=w[iv]; WM/=WM.sum(1,keepdims=True)
# ---- the moves: world turn of every bone, chained through his joints
def world(src,name):
    rb=src['bones']; m={b['n']:np.array(b['m'],float).reshape(4,4) for b in rb}; F=[]
    for fr in src['clips'][name]['f']: F.append({b['n']:m[b['n']]@trs(fr[i])@inv(m[b['n']]) for i,b in enumerate(rb)})
    return F
def chain(D):
    O={k:D[k].copy() for k in BN if k in D}; 
    for k in BN: O.setdefault(k,np.eye(4))
    ap=lambda m,p:(m@np.r_[p,1])[:3]
    def put(b,par,keep=0.):
        jn=M1[b][:3,3]; jo=M0[b][:3,3]; tgt=ap(O[par],jn); 
        if keep: tgt=tgt+(ap(D[b],jo)-ap(D[par],jo))*keep
        r=np.eye(4); r[:3,:3]=D[b][:3,:3]; r[:3,3]=tgt-r[:3,:3]@jn; O[b]=r
    put('head','spine',1.)
    for s,S in ((1,'L'),(-1,'R')):      # legs from his own hips to his own ankles; the knee goes the way it went, or forward
        O['foot.'+S]=O['toe.'+S]=D['foot.'+S].copy(); H,K,A=[ap(D[b+S],M0[b+S][:3,3]) for b in ('thigh.','shin.','foot.')]; u=(A-H)/max(1e-6,np.linalg.norm(A-H)); n=K-H; n=n-u*(n@u); fw=orot(D['hips'])@np.array([0,-1.,0]); w=min(1,np.linalg.norm(n)/.03); gait.leg(O,J,S,D['hips'],D['foot.'+S],(n/max(1e-6,np.linalg.norm(n))*w if n@fw>-.01 else 0)+fw*.6)
    for s,S in ((1,'L'),(-1,'R')):
        put('upper_arm.'+S,'spine',.6)
        # he is broad: the arm never hangs through the shell's edge or the plate
        u=O['upper_arm.'+S]; so=ap(u,M1['upper_arm.'+S][:3,3]); d=ap(u,M1['forearm.'+S][:3,3])-so; sr=orot(O['spine']); dl=sr.T@d; need=.105; L_=np.linalg.norm(d); D_=dict(D)
        if dl[0]*s<need and dl[2]<.06 and abs(dl[1])<.12:
            hv=np.hypot(dl[1],dl[2]); k=math.sqrt(max(0,L_**2-need**2))/max(hv,1e-6); nl=np.array([need*s,dl[1]*k,dl[2]*k]); a_=sr@dl; b_=sr@nl; qr=np.array(V(a_).rotation_difference(V(b_)).to_matrix()); 
            for b in ('upper_arm.','forearm.','hand.','thumb.'): q=D[b+S].copy(); q[:3,:3]=qr@q[:3,:3]; D_[b+S]=q
        Ds=D; 
        for b,p in (('upper_arm.','spine'),('forearm.','upper_arm.'),('hand.','forearm.'),('thumb.','hand.')):
            jn=M1[b+S][:3,3]; pr=p+S if p!='spine' else p; tgt=so if p=='spine' else ap(O[pr],jn); r=np.eye(4); r[:3,:3]=D_[b+S][:3,:3]; r[:3,3]=tgt-r[:3,:3]@jn; O[b+S]=r
    return O
CL={}
for k,c in SRC['clips'].items(): CL[k]=dict({q:v for q,v in c.items() if q!='f'},w=[chain(d) for d in world(SRC,k)])
same=all(np.abs(np.array(b['m']).reshape(4,4)[:3,3]-M0[b['n']][:3,3]).max()<.12 for b in HD['bones'] if b['n'] in ('hips','spine','thigh.L','shin.L','foot.L')); print('hood joints near',same)
for k in ('Float','Sit','Sleep','DanceGroove','DanceShake','DanceRunning','DanceArmsUp','DanceDisco','DanceStrut'):
    if k in HD['clips']: c=HD['clips'][k]; CL[k]=dict({q:v for q,v in c.items() if q!='f'},w=[chain(d) for d in world(HD,k)])
# into the shell: head, arms and legs slide in and shrink, the shell turns on its back edge. The game spins him about rollC
def tuck(D,k):
    O={b:m.copy() for b,m in D.items()}; Sx=np.eye(4); Sx[:3,:3]=O['spine'][:3,:3]; O['spine']=np.eye(4); O['hips']=np.eye(4)
    def sq(b,to,sc,pv): m=np.eye(4); m[:3,:3]*=sc; m[:3,3]=np.array(to)-sc*np.array(pv); O[b]=m
    sq('head',(0,.02,.545),.56,(0,-.06,.72)); 
    for s,S in ((1,'L'),(-1,'R')):
        for b in ('upper_arm.','forearm.','hand.','thumb.'): sq(b+S,(.09*s,-.0,.60),.22,(.16*s,-.02,.64))
        for b in ('thigh.','shin.','foot.','toe.','leg.'): 
            for q in ([b+S] if b!='leg.' else [f'leg.{S}.{i}' for i in (1,2,3,4)]): sq(q,(.07*s,.02,.345),.26,(.095*s,-.01,.28))
    return O
UP=[b for b in BN if b!='root' and not b.startswith(('thigh','shin','foot','toe','leg.','knee_pole','hips'))]
for k in ('Walk','Run','Sprint'):
    g=gait.G[k]; W_=gait.frames(k,J,CL[k]['w'],UP,M1['hips'][:3,3]); 
    for f in W_:
        for b in BN: f.setdefault(b,np.eye(4))
    CL[k]=dict(CL[k],n=g['n'],speed=g['D']*24/g['n'],w=W_)
q_=np.eye(4); q_[:3,:3]*=.55; q_[:3,3]=np.array([0,0,.235])-.55*np.array([0,.02,.53])      # drawn down to where the shell rolls
CL['Roll']['w']=[{b:q_@m for b,m in tuck(CL['Roll']['w'][0],1).items()}]; CL['Roll']['w'][0]['root']=np.eye(4)      # (the family's roll lifted him off the ground)
# ---- into Blender: armature, skin, actions
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; ar=bpy.data.armatures.new('turtle_rig'); ao=bpy.data.objects.new('turtle_rig',ar); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; ao.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for b in BN: eb=ar.edit_bones.new(b); eb.head=(0,0,0); eb.tail=(0,.06,0); eb.matrix=Matrix(M1[b].tolist()); eb.length=.06
bpy.ops.object.mode_set(mode='OBJECT'); M1={b:np.array(ar.bones[b].matrix_local) for b in BN}
def ob(nm,p,q,t,uv=None,col=None,ro=.6,w=None):
    me=bpy.data.meshes.new(nm); me.from_pydata(p.tolist(),[],t.tolist()); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.normals_split_custom_set_from_vertices(q.tolist()); m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=ro
    if col: b.inputs[0].default_value=(*[((c/255+.055)/1.055)**2.4 for c in col],1)
    else: ul=me.uv_layers.new(name='uv'); lv=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',lv); ul.data.foreach_set('uv',uv[lv].ravel()); ti=m.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(W+'turtle_tex.png'); m.node_tree.links.new(ti.outputs[0],b.inputs[0])
    me.materials.append(m); o.parent=ao; md=o.modifiers.new('a','ARMATURE'); md.object=ao
    for i,bn in enumerate(B if w is not None else ['head']):
        g=o.vertex_groups.new(name=bn); ww=w[:,i] if w is not None else np.ones(len(p))
        for v in np.flatnonzero(ww>.003): g.add([int(v)],float(ww[v]),'REPLACE')
    return o
ob('body',P,N,T,uv=UV,w=WM); ey=lambda k:(np.r_[Z[k+'L_P'],Z[k+'R_P']]+[0,DY,0],np.r_[Z[k+'L_N'],Z[k+'R_N']],np.r_[Z[k+'L_T'],Z[k+'R_T']+len(Z[k+'L_P'])])
ob('eyes',*ey('ball'),col=(14,14,17),ro=.06); ob('rims',*ey('ring'),col=(52,112,48)); ob('gleamA',*ey('glA'),col=(250,250,250)); ob('gleamB',*ey('glB'),col=(250,250,250))
def key(nm,frames):
    a=bpy.data.actions.new(nm); ao.animation_data_create(); ao.animation_data.action=a
    for fi,O in enumerate(frames):
        for b in BN:
            pb=ao.pose.bones[b]; pb.rotation_mode='QUATERNION'; m=Matrix((inv(M1[b])@O[b]@M1[b]).tolist()); pb.matrix_basis=m
            for p_ in ('location','rotation_quaternion','scale'): pb.keyframe_insert(p_,frame=fi)
    a.use_fake_user=True; return a
AC={}
for k in CL: AC[k]=key(k,CL[k]['w'])
def setf(k,f):
    ao.animation_data.action=AC[k]
    if AC[k].slots: ao.animation_data.action_slot=AC[k].slots[0]
    sc.frame_set(f); bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=W+'turtle_rig.blend')
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.render.resolution_x=sc.render.resolution_y=300; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.78,.82,.88,1); l=bpy.data.lights.new('l','SUN'); l.energy=2.2; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.8,.25,-.5); sc.collection.objects.link(lo); bpy.ops.mesh.primitive_plane_add(size=8); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=1.45; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co
S_=[('Walk',i,-90) for i in range(0,28,4)]+[('Walk',i,-55) for i in range(0,28,4)]+[('Run',i,-90) for i in range(0,20,3)]+[('Run',i,-55) for i in range(0,20,3)]+[('Idle',0,-35),('Idle',0,-90),('Idle',0,150),('Walk',0,-80),('Walk',6,-80),('Walk',13,-80),('Run',2,-80),('Run',9,-80),('Wave',18,-25),('Air',2,-70),('Crouch',0,-70),('Climb',4,-90),('LHang',5,-60),('Roll',0,-60),('Dive',0,-80),('Sit',10,-40),('DanceArmsUp',8,-20),('FallA',0,-60),('LSwingF',0,-80),('ChargeA',0,-70),('Teeter',6,-60)]; im=[]
for i,(k,f,a) in enumerate(S_):
    if k not in AC: continue
    setf(k,min(f,len(CL[k]['w'])-1)); a=math.radians(a); c=V((0,0,.5)); co.location=c+V((math.sin(a)*4,-math.cos(a)*4,.9)); co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/tmp/tp.png'; bpy.ops.render.render(write_still=True); q=cv2.imread('/tmp/tp.png'); cv2.putText(q,k,(6,20),0,.55,(0,0,0),1,cv2.LINE_AA); im.append(q)
while len(im)%7: im.append(im[0]*0+255)
cv2.imwrite('/tmp/turtle_poses.jpg',np.vstack([np.hstack(im[i:i+7]) for i in range(0,len(im),7)]))
# ---- out: the game's file, read back from the rig
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); top=np.argsort(-WM,1)[:,:4]; w4=np.take_along_axis(WM,top,1); w4/=w4.sum(1,keepdims=True); jid=np.array([BI[b] for b in B],np.uint8)[top]
MS=[dict(name='tt_body',mat='tt_tex',nv=len(P),P=b64(P.astype(np.float32)),N=b64(N.astype(np.float32)),UV=b64(np.c_[UV[:,0],1-UV[:,1]].astype(np.float32)),J=b64(jid),W=b64(w4.astype(np.float32)),I=b64(T.astype(np.uint16)),tex=1,col=[1,1,1,.93])]
for nm,k,mt_,col in (('sf_eye_rings','ring','tt_ring',[.13,.36,.11,.5]),('sf_eye_dome','ball','eye_dome',None)):
    p,q,t=ey(k); uv=np.r_[Z['ballL_UV'],Z['ballR_UV']] if k=='ball' else np.zeros((len(p),2)); d=dict(name=nm,mat=mt_,nv=len(p),P=b64(p.astype(np.float32)),N=b64(q.astype(np.float32)),UV=b64(uv.astype(np.float32)),J=b64(np.tile(np.array([BI['head'],0,0,0],np.uint8),(len(p),1))),W=b64(np.tile(np.array([1,0,0,0],np.float32),(len(p),1))),I=b64(t.astype(np.uint16)))
    if col: d['col']=col
    MS.append(d)
rP,rN,rU,rT,rC,rS=rollshell.build(P,N,UV,T,WM,B,tex.astype(np.uint8))      # (v1264) his shell, shut, on the root bone
ROLLP=(dict(name='tt_roll',mat='tt_tex',nv=len(rP),P=b64(rP.astype(np.float32)),N=b64(rN.astype(np.float32)),UV=b64(np.c_[rU[:,0],1-rU[:,1]].astype(np.float32)),J=b64(np.tile(np.array([BI['root'],0,0,0],np.uint8),(len(rP),1))),W=b64(np.tile(np.array([1,0,0,0],np.float32),(len(rP),1))),I=b64(rT.astype(np.uint16)),tex=1,col=[1,1,1,.93]))
clips={}; r5=lambda v:round(float(v),5)
for k,c in CL.items():
    fr=[]
    for fi in range(len(c['w'])):
        setf(k,fi); fr.append([[r5(v) for v in (*pb.matrix_basis.to_quaternion(),*pb.matrix_basis.to_translation(),*pb.matrix_basis.to_scale())] for pb in (ao.pose.bones[b] for b in BN)])
    clips[k]=dict({q:v for q,v in c.items() if q!='w'},f=fr)
cv2.imwrite(W+'turtle_tex.webp',cv2.imread(W+'turtle_tex.png'),[cv2.IMWRITE_WEBP_QUALITY,90]); bones=[dict(n=b,p=-1,m=[round(float(v),6) for v in M1[b].ravel()]) for b in BN]
tune={k:v for k,v in SRC['tune'].items() if not k.startswith('ck')}; tune.update(ckOn=0,ckBall=0,rollSize=1.0,size=1.10)
# the clips are his own now: none of the family's stretching of steps, hops and heels on top
for q in ('','r_','s_'): tune.update({q+'stride':1,q+'lift':1,q+'bounce':1,q+'hop':0,q+'heel':0})
tune.update(squash=1.0,r_squash=1.6,s_squash=1.6,r_lean=14,s_lean=14,nod=5)
tune.update({"r_bounce": 1.6, "r_lean": 24, "r_rock": 13.25, "r_elbK": 1.25, "r_arms": 81})   # Eric's run, Dec 30 (v1263)
tune.update({"s_bounce": 1.6, "s_lean": 24, "s_rock": 13.25, "s_arms": 81})   # the sprint follows his run
tune.update({"ZP3D.Apex.body.lean": -31, "ZP3D.Apex.armN.swing": -54, "ZP3D.Apex.armN.out": 45, "ZP3D.Apex.armN.elbow": -36, "ZP3D.Apex.armN.turn": -122, "ZP3D.Apex.armF.swing": -39, "ZP3D.Apex.armF.out": 17, "ZP3D.Apex.armF.elbow": -43, "ZP3D.Apex.armF.turn": -88, "ZP3D.Apex.armF.hand": 14, "ZP3D.Apex.legN.fwd": -0.06, "ZP3D.Apex.legN.up": 0.26, "ZP3D.Apex.legN.point": -139, "ZP3D.Apex.legF.turn": 1})   # Eric's jump, Dec 30 (v1267)
tune.update({"ZP3D.Land.body.lean": 37, "ZP3D.Land.body.twist": -26, "ZP3D.Land.body.height": -0.095, "ZP3D.Land.body.squash": -0.26, "ZP3D.Land.armN.swing": -18, "ZP3D.Land.armN.elbow": 18, "ZP3D.Land.legN.turn": 16, "ZP3D.Land.legF.turn": 96})   # Eric's landing, Dec 30 (v1268)
tune.update({"ZP3D.Idle.legN.turn": -71, "ZP3D.Idle.legF.fwd": -0.04, "ZP3D.Idle.legF.turn": -37})   # Eric's tune, Dec 30 (v1259): how his feet stand
out=dict(v=8,flat=1,baked=1,alt=1,plain=1,face=1,sideEyes=.78,hatFit=[.95,.018,-.008,.967,0,-.105,.945,1,1,1],faceZ=[.70,.79],lidCol=[.27,.52,.20,.6],tune=tune,rollC=[float(v) for v in rC],rollMesh='tt_roll',rollPart=ROLLP,rollSup=rS,bones=bones,clips=clips,normalMap=SRC['normalMap'],tex='data:image/webp;base64,'+base64.b64encode(open(W+'turtle_tex.webp','rb').read()).decode(),meshes=MS)
json.dump(out,open(G+'turtle_zb.json','w'),separators=(',',':')); print('KB',os.path.getsize(G+'turtle_zb.json')//1024,'gz',len(gzip.compress(open(G+'turtle_zb.json','rb').read()))//1024); np.savez(W+'turtle_skin.npz',W=WM,B=np.array(B),DY=DY)

import bdout; F0=lambda k:[{b:O[b] for b in B} for O in CL[k]['w']]
bdout.write('turtle',1.62,P,N,UV,T,WM,B,{'idle':(16,F0('Idle')),'walk':(24,F0('Walk')),'wave':(20,F0('Wave')),'sit':(12,F0('Sit')),'sleep':(12,F0('Sleep')),'dance':(20,F0('DanceGroove')),'cheer':(20,F0('DanceArmsUp')),'run':(24,F0('Run'))},Z,[0,DY,0],dict(lid=(72,142,60),ring=(56,118,50)))
