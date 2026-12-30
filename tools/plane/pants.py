# pants.py [sim|make] [kinds] : (v1253, Eric: "Improve quality of all pantlegs. They look shit") every trouser leg from scratch. A cut leg of real length hangs from the knee and is let down
# on its own shoe in Blender's cloth simulation, so it stacks, breaks and folds by itself; then a real hem or cuff is built on its edge (thickness, turned-in inside), and the light is
# baked into a fine picture together with the weave, the seams and the stitches. -> work/legs/pants_<k>.npz + c_<k>.png ; legs3.py takes them in place of its old cuffs
import sys; ARG=sys.argv[1:]; sys.argv=['legs.py']; __name__='x'
exec(open('/home/claude/super-fungo/tools/plane/legs.py').read())
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, zoom
W=WL_; ZT=11.4; N=84
S_=dict(   # r: radii at hem, calf, top; L: length of cloth; (mass,bend); cuff
 boot  =dict(r=(1.98,1.92,1.98),L=8.7,m=.40,b=7,cx=.10,cy=6.05,fab='denim',cuff='roll'),
 chukka=dict(r=(1.66,1.80,1.95),L=10.0,m=.32,b=6,cx=.05,cy=6.10,fab='olive',cuff='hem'),
 canvas=dict(r=(1.12,1.80,1.88),L=9.3,m=.36,b=5,cx=.0,cy=6.28,fab='jersey',cuff='rib'),
 combat=dict(r=(1.66,1.70,1.80),L=8.3,m=.36,b=7,cx=.05,cy=6.05,fab='cord',cuff='hem'),
 oxford=dict(r=(1.74,1.84,1.98),L=10.6,m=.30,b=4.5,cx=.08,cy=6.05,fab='wool',cuff='hem'))
D={q['name']:q for q in np.load(W+'feet2.npy',allow_pickle=True)}; TAU=2*np.pi
B3=lambda Z:np.c_[Z[:,0],-Z[:,2],Z[:,1]]
def topring(k):        # the outline the knee's old piece has where the new leg meets it
    q=[p for p in np.load(W+'feet.npy',allow_pickle=True) if p['name']==k+'-cloth'][0]; p=B3(np.array(q['pos'],float)); p=p[np.abs(p[:,2]-ZT+.3)<.5]; c=(p[:,:2].min(0)+p[:,:2].max(0))/2; a=np.arctan2(p[:,1]-c[1],p[:,0]-c[0]); r=np.hypot(*(p[:,:2]-c).T); X=lambda t:np.stack([np.ones(len(t))]+[g(j*t) for j in (1,2) for g in (np.cos,np.sin)],1); cf=np.linalg.lstsq(X(a),r,rcond=None)[0]; t=TAU*np.arange(N)/N; return c,X(t)@cf
def sim(k):
    s=S_[k]; fresh(); sh=D[k+'-shoe']; so=mesh('shoe',B3(np.array(sh['pos'],float)).tolist(),np.array(sh['idx']).tolist()); act(so); mod(so,'REMESH',mode='VOXEL',voxel_size=.13); mod(so,'SMOOTH',factor=.5,iterations=5); mod(so,'DECIMATE',ratio=min(1,9000/len(so.data.polygons)))
    z=np.load(W+f'sim_{k}.npz'); P=z['P']; an,kn=z['ankle'],z['knee']; ok=(P[:,2]>an[2]-.4)&(P[:,2]<kn[2]-.6); mp=-np.ones(len(P),int); mp[ok]=np.arange(ok.sum()); F=mp[z['F']]; lg=mesh('leg',P[ok].tolist(),F[(F>=0).all(1)].tolist()); vl=D[k+'-leg']; vs=mesh('vis',B3(np.array(vl['pos'],float)).tolist(),np.array(vl['idx']).tolist()); act(vs); mod(vs,'DECIMATE',ratio=.35)
    c,rt=topring(k); st=.165; M=int(s['L']/st)+1; v=np.linspace(0,1,M); th=TAU*np.arange(N)/N; rg=np.random.default_rng(dict(boot=2,chukka=5,canvas=8,combat=11,oxford=14)[k]); wob=gf(rg.normal(size=(M,N)),(7,9),mode=('nearest','wrap')); wob/=wob.std()
    # it starts drawn up, gathered over the shoe's mouth, and is let down with the knee
    mouth=dict(boot=5.9,chukka=3.6,canvas=3.75,combat=4.9,oxford=3.7)[k]; rib=k in('canvas','combat'); z1=ZT; hz_=dict(canvas=3.75,combat=4.35).get(k,0); z0=mouth+s['L'] if not rib else hz_+s['L']; X=np.zeros((M,N,3)); 
    for i in range(M):
        r=np.interp(v[i],[0,.35,1],s['r']); w=v[i]**1.5; rr=r*(1-w)+rt*w; cc=np.array([s['cx'],s['cy']])*(1-w)+c*w; rr=rr*(1+.012*wob[i]); X[i,:,0]=cc[0]+np.cos(th)*rr*(.96+.04*w); X[i,:,1]=cc[1]+np.sin(th)*rr*(1.08-.08*w); X[i,:,2]=(mouth if not rib else hz_)+s['L']*v[i]
    o=mesh('tr',X.reshape(-1,3).tolist(),[[i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j] for i in range(M-1) for j in range(N)]); g=o.vertex_groups.new(name='pin'); g.add(list(range((M-3)*N,M*N)),1,'REPLACE'); hg=o.vertex_groups.new(name='hem'); hr=9 if s['cuff']=='roll' else 6
    [hg.add(list(range(i*N,i*N+N)),1. if i<hr*.7 else max(0,1-(i-hr+1)/4),'REPLACE') for i in range(hr+4)]
    if rib: g.add(list(range(0,6*N)),1,'REPLACE')
    Y=X.copy(); Y[:,:,2]-=(z0-z1)*(np.ones(M) if not rib else np.clip((v-.08)/.92,0,1)*1.0)[:,None]; Y[-4:,:,1]+=0; o.shape_key_add(name='b'); q=o.shape_key_add(name='d'); q.data.foreach_set('co',Y.astype(np.float32).ravel()); E=124
    for f,a in ((0,0),(6,0),(84,1),(200,1)): q.value=a; q.keyframe_insert('value',frame=f)
    for x,fr in ((so,9),(lg,4),(vs,4)): act(x); x.modifiers.new('c','COLLISION'); x.collision.thickness_outer=.075; x.collision.thickness_inner=.25; x.collision.cloth_friction=fr; x.collision.damping=.7
    act(o); m=o.modifiers.new('cl','CLOTH'); t=m.settings; t.quality=6; t.vertex_group_bending='hem'; t.bending_stiffness_max=s['b']*5; t.mass=s['m']; t.tension_stiffness=30; t.compression_stiffness=30; t.shear_stiffness=8; t.bending_stiffness=s['b']; t.tension_damping=9; t.compression_damping=9; t.shear_damping=9; t.bending_damping=.9; t.air_damping=3; t.vertex_group_mass='pin'; t.pin_stiffness=8
    c_=m.collision_settings; c_.collision_quality=4; c_.distance_min=.05; c_.use_self_collision=True; c_.self_distance_min=.07; c_.self_friction=6; sc=bpy.context.scene; sc.gravity=(0,0,-20); sc.frame_start=0; sc.frame_end=E; m.point_cache.frame_start=0; m.point_cache.frame_end=E; t0=__import__('time').time()
    for f in range(E+1): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q=np.array([v_.co[:] for v_ in e.vertices]).reshape(M,N,3); print(k,'cloth',M,'x',N,round(__import__('time').time()-t0),'s; hem',Q[0,:,2].min().round(2),Q[0,:,2].max().round(2),'x',Q[:,:,0].min().round(2),Q[:,:,0].max().round(2),'y',Q[:,:,1].min().round(2),Q[:,:,1].max().round(2),flush=True); np.savez(W+f'psim_{k}.npz',Q=Q)
def fine(Q,up=3):      # the solver's jitter off, then a cubic surface through it
    Q=np.stack([gf(Q[:,:,i],(.9,.9),mode=('nearest','wrap')) for i in range(3)],-1); M,N_=Q.shape[:2]
    if up==1: return Q
    a=np.linspace(0,M-1,(M-1)*up+1)[:,None].repeat(N_*up,1); b=(np.arange(N_*up)/up)[None].repeat(len(a),0)+4; P=np.concatenate([Q[:,-4:],Q,Q[:,:5]],1); return np.stack([mc(P[:,:,i],[a,b],order=3,mode='nearest') for i in range(3)],-1)
COL=dict(denim=(54,68,100),olive=(110,104,72),jersey=(108,110,118),cord=(100,34,40),wool=(62,64,74))
def look(k):
    s=S_[k]; Q=fine(np.load(W+f'psim_{k}.npz')['Q'],1); M,N=Q.shape[:2]; fresh(); sc=bpy.context.scene; light(sc); o=mesh('tr',Q.reshape(-1,3).tolist(),[[i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j] for i in range(M-1) for j in range(N)]); smooth(o); sm(o,'c',COL[s['fab']],.9); mod(o,'SOLIDIFY',thickness=.09,offset=-1)
    so,_=shoe(k); m=bpy.data.materials.new('shoe'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(W+f't_{k}.png'); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); so.data.materials.clear(); so.data.materials.append(m)
    q=D[k+'-leg']; l=mesh('l',B3(np.array(q['pos'],float)).tolist(),np.array(q['idx']).tolist()); smooth(l); sm(l,'l',(190,140,115) if k=='canvas' else (40,44,60),.8); preview(W+f'pl_{k}.jpg',(1,-40,7),(.3,4,5),(420,600),24,75,0)
if 'sim' in ARG:
    for k in [a for a in ARG if a in S_] or list(S_): sim(k); look(k)

def dense(q,n=5):
    p=B3(np.array(q['pos'],float)); T=p[np.array(q['idx'])]; w=np.random.default_rng(1).dirichlet((1,1,1),n); return np.vstack([p]+[(T*a[None,:,None]).sum(1) for a in w])
def clear(k,Q):        # nothing of the shoe, the sock or the skin stands out through the cloth
    M,N_=Q.shape[:2]; H=dense(D[k+'-leg'],8); H=np.vstack([H,dense(D[k+'-shoe'],8)])
    for it in range(3):
        c=Q[:,:,:2].mean(1); c=gf(c,(4,0),mode='nearest'); d=Q[:,:,:2]-c[:,None]; r=np.hypot(d[:,:,0],d[:,:,1]); th=np.arctan2(d[:,:,1],d[:,:,0]); zr=Q[:,:,2]; zm=zr.mean(1); B=96; Sx=np.zeros((M,B))
        for i in range(0,M,2):
            m=np.abs(H[:,2]-zm[i])<.20; h=H[m]; e=h[:,:2]-c[i]; hr=np.hypot(e[:,0],e[:,1]); a=np.arctan2(e[:,1],e[:,0]); lim=np.interp(a,np.sort(th[i]),r[i][np.argsort(th[i])],period=TAU); o=hr<lim+.55; np.maximum.at(Sx[i],((a[o]/TAU*B)%B).astype(int),hr[o])
            if i+1<M: Sx[i+1]=Sx[i]
        from scipy.ndimage import maximum_filter as mxf
        Sx=gf(mxf(Sx,(7,5),mode=('nearest','wrap')),(2,1.2),mode=('nearest','wrap')); need=mc(np.c_[Sx,Sx[:,:1]],[np.arange(M)[:,None].repeat(N_,1),(th/TAU*B)%B],order=1)+.11; f=np.maximum(0,need-r); f=np.maximum(f,gf(f,(3,3),mode=('nearest','wrap'))); print('  pushed out up to',f.max().round(2),'on',(f>.01).mean().round(3)); Q=Q.copy(); Q[:,:,:2]+=d/np.maximum(r,1e-3)[:,:,None]*f[:,:,None]
    return Q
def build(k):
    s=S_[k]; fab=s['fab']; Q=clear(k,fine(np.load(W+f'psim_{k}.npz')['Q'],3)); M,N_=Q.shape[:2]; th=TAU*np.arange(N_)/N_
    if fab=='wool':        # pressed: a fine edge down the front and the back
        c=Q[:,:,:2].mean(1,keepdims=True); d=Q[:,:,:2]-c; e=np.exp(-((np.angle(np.exp(1j*(th+np.pi/2))))/.10)**2)+np.exp(-((np.angle(np.exp(1j*(th-np.pi/2))))/.10)**2); Q[:,:,:2]+=d*(.055*e*np.clip((np.arange(M)/M-.03)/.1,0,1)[:,None])[:,:,None]
    seg=np.linalg.norm(np.diff(Q,axis=0),axis=2).mean(1); sv=np.r_[0,np.cumsum(seg)]
    gu=np.roll(Q,-1,1)-np.roll(Q,1,1); gv=np.gradient(Q,axis=0); nn=np.cross(gu,gv); nn=np.stack([gf(nn[:,:,i],(4,4),mode=('nearest','wrap')) for i in range(3)],-1); nn/=np.linalg.norm(nn,axis=2,keepdims=True); c=Q.mean(1,keepdims=True); nn*=np.sign((nn*(Q-c)).sum()); at=lambda A,x:np.stack([mc(A[:,:,i],[np.full(N_,np.interp(x,sv,np.arange(M))),np.arange(N_)],order=1) for i in range(3)],-1)
    rows=[]; Y=[]; zone=[]; T_=.10; hc=1.15; dn=(at(Q,.5)-at(Q,.0)); dn/=np.linalg.norm(dn,axis=1,keepdims=True)
    def put(x,off,down,z_): rows.append(at(Q,x)+at(nn,x)*off-dn*down); Y.append(x if z_!='in' else -x); zone.append(z_)
    for x in np.linspace(1.3,0,14): put(x,-T_,0,'in')
    if s['cuff']=='roll':
        for a in np.linspace(0,np.pi,7)[1:-1]: put(0,-T_+(T_+.17)*(.5-.5*math.cos(a)),.12*math.sin(a),'cuff')
        for x in np.linspace(0,hc,16): put(x,.17+.03*math.sin(x/hc*np.pi),0,'cuff')
        for a in np.linspace(0,np.pi/2,5)[1:]: put(hc+.05*math.sin(a)*1.4,.17-.13*(1-math.cos(a)),0,'cuff')
        i0=np.searchsorted(sv,hc-.02); 
    else:
        for a in np.linspace(0,np.pi,6)[1:-1]: put(0,-T_+T_*(.5-.5*math.cos(a)),.055*math.sin(a),'main')
        i0=0
    for i in range(i0,M): rows.append(Q[i]); Y.append(sv[i]); zone.append('main')
    R=np.array(rows); K=len(R); ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=2).mean(1))]; v=ar/ar[-1]; circ=np.linalg.norm(np.diff(Q[M//3],axis=0),axis=1).sum()
    # ---- the picture: weave, seams, stitches, wear on the ridges
    H_=1024; u=(np.arange(H_)+.5)/H_; U=u[None].repeat(H_,0); yy=np.interp(u,v,Y)[:,None].repeat(H_,1); zi=np.interp(u,v,np.arange(K)); zc=np.array(zone)[np.clip(zi.round().astype(int),0,K-1)]; Xp=U*circ; Yp=(u*ar[-1])[:,None].repeat(H_,1); rg=np.random.default_rng(7); n1=nz2(H_,H_,110,rg); n2=nz2(H_,H_,18,rg); n3=rg.normal(size=(H_,H_)).astype(np.float32); hgt=np.zeros((H_,H_),np.float32); f=np.ones((H_,H_),np.float32)
    rad=np.hypot(*(np.moveaxis(R[:,:,:2]-R[:,:,:2].mean(1,keepdims=True),2,0))); rdg=rad-gf(rad,(16,12),mode=('nearest','wrap')); rdg=np.clip(rdg/.07,-1,1); rdg=mc(np.c_[rdg,rdg[:,:1]],[zi[:,None].repeat(H_,1),U*N_],order=1); front=np.exp(-((U-.75)/.12)**2); inn=(zc=='in')[:,None]; cu=(zc=='cuff')[:,None]; base=np.array(lin(COL[fab]),np.float32); C=np.ones((H_,H_,3),np.float32)*base
    seam=np.minimum(np.abs(U-.5),np.minimum(U,1-U))*circ; sq=lambda x,p:np.sin(x*2*np.pi/p); tex={}
    if fab=='denim':
        tw=sq(Xp+Yp*1.0,.075); f*=1+.10*tw+.10*cv2.GaussianBlur(n3,(0,0),sigmaX=.7,sigmaY=7)*2.6+.05*n1+.04*n2; hgt+=.35*tw; f*=1+.85*front*np.exp(-((yy-6.5)/3.2)**2)+.30*np.clip(rdg,0,1)-.10*np.clip(-rdg,0,1); C=np.where((cu|inn)[:,:,None],np.array(lin((116,130,154)),np.float32),C); f=np.where(cu|inn,1+.09*tw+.05*n2+.10*cv2.GaussianBlur(n3,(0,0),sigmaX=.7,sigmaY=5)*2.2,f); st=(214,146,78)
    elif fab=='cord': w=np.cos(Xp*2*np.pi/(circ/round(circ/.15))); f*=(1+.17*w)*(1+.05*n1+.05*n2)*(1+.22*np.clip(rdg,0,1)); hgt+=1.4*w; st=(84,30,36)
    elif fab=='wool': f*=1+.04*n1+.08*cv2.GaussianBlur(n3,(0,0),.9)*2+.05*sq(Xp+Yp,.05); p=circ/round(circ/.62); f*=1+.34*np.exp(-(((Xp+p*.25)%p-p/2)/.020)**2); st=None
    elif fab=='jersey': f*=1+.05*n1+.15*cv2.GaussianBlur(n3,(0,0),1.0)*2.2+.05*n2; hgt+=.25*cv2.GaussianBlur(n3,(0,0),1.1); st=None; rb=(yy<.95)&(yy>-9); p=circ*.62/round(circ*.62/.13); w=np.cos(U*2*np.pi*64); f=np.where(rb,(1+.13*w)*(1+.05*n2),f); hgt=np.where(rb,1.6*w,hgt); f*=1-.35*np.exp(-((yy-.97)/.035)**2)
    else: tw=sq(Xp+Yp*1.3,.07); f*=1+.05*n1+.05*n2+.06*tw+.035*n3; hgt+=.3*tw; f*=1+.16*np.clip(rdg,0,1)+.10*front*np.exp(-((yy-6)/3.5)**2); st=(142,134,96)
    if fab!='jersey': sd=np.exp(-(seam/.028)**2); f*=1-.50*sd; f*=1+.13*np.exp(-((seam-.10)/.05)**2); hgt-=3*sd; hgt+=.9*np.exp(-((seam-.11)/.07)**2)*(1+.5*np.sin(Yp*9))
    C=C*np.clip(f,.15,3)[:,:,None]; lines=[]
    if fab=='denim': lines=[(np.abs(np.where(U<.5,U,9)*circ-.14),Yp),(np.abs(np.where(U<.5,U,9)*circ-.27),Yp)]
    elif st: lines=[(np.abs(yy-.62)+9*inn,Xp),(np.abs(np.where(U<.5,U,9)*circ-.12),Yp)]; stp=np.exp(-((yy-.66)/.03)**2)*(~inn); C*=(1-.28*stp)[:,:,None]; hgt+=1.2*((yy<.66)&~inn)
    for d,al in lines: m=np.exp(-(d/.020)**4)*((al*5.2)%1<.70)*(~cu if fab=='denim' else 1); C=C*(1-m[:,:,None])+np.array(lin(st),np.float32)*m[:,:,None]; hgt+=1.6*m; hgt-=.8*np.exp(-(d/.05)**2)
    cv2.imwrite(W+'hgt.png',np.clip(32768+hgt[::-1]*5200,0,65535).astype(np.uint16))
    # ---- the light on it
    sc=fresh(); light(sc); I=[[i*N_+j,i*N_+(j+1)%N_,(i+1)*N_+(j+1)%N_,(i+1)*N_+j] for i in range(K-1) for j in range(N_)]; uvq=np.array([[(j/N_,v[i]),((j+1)/N_,v[i]),((j+1)/N_,v[i+1]),(j/N_,v[i+1])] for i in range(K-1) for j in range(N_)],np.float32)
    o=mesh('tr',R.reshape(-1,3).tolist(),I); l=o.data.uv_layers.new(name='uv'); l.data.foreach_set('uv',uvq.ravel()); smooth(o)
    if sum(p.normal.dot(p.center-V((R[:,:,0].mean(),R[:,:,1].mean(),p.center.z)))*p.area for p in o.data.polygons[-20*N_:])<0: o.data.flip_normals()
    m=bpy.data.materials.new('c'); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(.45,.45,.45,1); bs.inputs['Roughness'].default_value=.95; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(W+'hgt.png'); t.image.colorspace_settings.name='Non-Color'; t.image.reload(); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.10; nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],bs.inputs['Normal']); im=bpy.data.images.new('out',H_,H_,float_buffer=True); g=nt.nodes.new('ShaderNodeTexImage'); g.image=im; nt.nodes.active=g; o.data.materials.clear(); o.data.materials.append(m)
    for n_,cl in (('-shoe',(110,80,60)),('-leg',(120,95,85))): q=D[k+n_]; z=mesh('z',B3(np.array(q['pos'],float)).tolist(),np.array(q['idx']).tolist()); sm(z,'s'+n_,cl,.8)
    sc.render.engine='CYCLES'; sc.cycles.samples=110; sc.cycles.use_denoising=False; b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=6; act(o); bpy.ops.object.bake(type='DIFFUSE'); A=np.array(im.pixels[:],np.float32).reshape(H_,H_,4)[:,:,:3]; A=np.stack([cv2.bilateralFilter(A[:,:,i],7,.35,2.2) for i in range(3)],-1); a=A.mean(2); a=a/np.percentile(a[H_//3:],78); hue=A/np.maximum(A.mean(2,keepdims=True),1e-4)
    Lt=np.clip(a,0,1.9)[:,:,None]**.78*(.55+.45*hue); T=C*Lt; cv2.imwrite(W+f'c_{k}.png',(np.clip(tm(T),0,1)[::-1,:,::-1]*255).astype(np.uint8))
    # ---- down to the game's size, and the knee it goes on into
    act(o); mod(o,'DECIMATE',ratio=8800/(len(I)*2)); smooth(o); X=uvpart(o,k+'-cloth',np.ones((len(o.data.vertices),3))); q=[p for p in np.load(W+'feet.npy',allow_pickle=True) if p['name']==k+'-cloth'][0]; p=np.array(q['pos'],float); F=np.array(q['idx']); F=F[(p[F][:,:,1]>ZT-1.1).all(1)]; lo_=p[np.abs(p[:,1]-ZT)<.5]; cx_,cz_=(lo_[:,0].min()+lo_[:,0].max())/2,(lo_[:,2].min()+lo_[:,2].max())/2; k_=np.where(p[:,1]<ZT+.15,.93+.07*np.clip((p[:,1]-ZT+.05)/.2,0,1),1); p[:,0]=cx_+(p[:,0]-cx_)*k_; p[:,2]=cz_+(p[:,2]-cz_)*k_; w,iv=np.unique(F,return_inverse=True); n0=len(X['pos']); uv=np.c_[np.array(q['uv'])[w][:,0]%1,np.full(len(w),.93)]
    out=dict(X,pos=np.r_[X['pos'],p[w]].astype(np.float32),nrm=np.r_[X['nrm'],np.array(q['nrm'])[w]].astype(np.float32),col=np.r_[X['col'],np.ones((len(w),4))].astype(np.float32),uv=np.r_[X['uv'],uv].astype(np.float32),idx=np.r_[X['idx'],iv.reshape(-1,3)+n0]); np.save(W+f'pants_{k}.npy',np.array([out],object),allow_pickle=True); hz=float(R[14:20,:,2].min()); print(k,'made: tris',len(out['idx']),'hem',round(hz,2),'circ',round(float(circ),1),flush=True)
    J=json.load(open(W+'joints.json')); J[k]['hem']=round(float(np.median(Q[0,:,2])),2); json.dump(J,open(W+'joints.json','w'))
    o=mesh('lo',B3(out['pos']).tolist(),out['idx'].tolist()); l=o.data.uv_layers.new(name='uv'); l.data.foreach_set('uv',out['uv'][out['idx'].ravel()].astype(np.float32).ravel()); smooth(o); m=bpy.data.materials.new('p'); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(W+f'c_{k}.png'); e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); o.data.materials.append(m); bpy.data.objects['tr'].hide_render=True
    [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name.startswith('z')]; so,_=shoe(k); m=bpy.data.materials.new('shoe'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(W+f't_{k}.png'); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); so.data.materials.clear(); so.data.materials.append(m); q=D[k+'-leg']; l=mesh('l',B3(np.array(q['pos'],float)).tolist(),np.array(q['idx']).tolist()); smooth(l); sm(l,'l',(190,140,115) if k=='canvas' else (40,44,60),.8); preview(W+f'pm_{k}.jpg',(1,-40,7),(.3,4,5.2),(520,640),20,75,0)
if 'make' in ARG:
    for k in [a for a in ARG if a in S_] or list(S_): build(k)
