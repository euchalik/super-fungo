# hlib.py : heads for the passengers. Head shapes: MakeHuman (CC0) and Lee Perry-Smith's scanned head (CC-BY 3.0, Infinite Realities).
# Hair: grown strand by strand here (roots on the scalp, combed by a flow, kept off the skull, falling), drawn by Cycles' hair shader.
# Head frame (tiles): origin at the middle between the ears, z up, -y toward the face. A head is about 5.7 tall, 4 wide.
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); from scipy.spatial import cKDTree
MHD='/home/claude/work/shoes/ref/makehuman/makehuman/data/'; W='/home/claude/work/heads/'
def mh(race,sex,age):
    vs=[];fs=[];g=''
    for l in open(MHD+'3dobjs/base.obj'):
        t=l.split()
        if not t: continue
        if t[0]=='v': vs.append([float(x) for x in t[1:4]])
        elif t[0]=='g': g=t[1]
        elif t[0]=='f' and g=='body': fs.append([int(q.split('/')[0])-1 for q in t[1:]])
    EYE=[]; g=''
    for l in open(MHD+'3dobjs/base.obj'):
        t=l.split()
        if t and t[0]=='g': g=t[1]
        elif t and t[0]=='f' and g in('helper-l-eye','helper-r-eye'): EYE.append((g,[int(q.split('/')[0])-1 for q in t[1:]]))
    A=np.array(vs)
    for n in (f'{race}-{sex}-{age}',f'universal-{sex}-{age}-averagemuscle-averageweight'):
        for l in open(MHD+f'targets/macrodetails/{n}.target'):
            if l[0]=='#' or not l.strip(): continue
            i,x,y,z=l.split(); A[int(i)]+=(float(x),float(y),float(z))
    used=np.unique(sum(fs,[])); B=A[used]; top=B[:,1].max(); H=B[:,1].max()-B[:,1].min()
    hd=top-(.135 if age!='child' else .165)*H      # the chin line, near enough
    q=B[(B[:,1]>hd)&(np.abs(B[:,0])<1.2)]; s=5.7/(top-hd)*(.93 if age=='child' else 1); yc=(q[:,2].min()+q[:,2].max())/2
    P=np.c_[A[:,0],-(A[:,2]-yc),A[:,1]-(top-.47*(top-hd))]*s; F=[f for f in fs if all(P[i,2]>-6.2 and abs(P[i,0])<4.3 for i in f)]
    F=[f for f in F if all(not(P[i,2]<-3.3 and (abs(P[i,0])>1.75 or abs(P[i,1]-.6)>1.9)) for i in f)]; u=np.unique(sum(F,[])); m={a:i for i,a in enumerate(u)}; o=mesh('head',P[u].tolist(),[[m[i] for i in f] for f in F]); mod(o,'SUBSURF',levels=2); smooth(o); LIDS.clear()
    for g_ in ('helper-l-eye','helper-r-eye'): q=P[np.unique(sum([f for a,f in EYE if a==g_],[]))]; c=(q.min(0)+q.max(0))/2; r=np.ptp(q,0).max()/2; e=sphere('lid',tuple(c+np.array([0,-.03,0])),r*1.05); LIDS.append(e)
    return o
LIDS=[]
def lps():
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=W+'three/examples/models/gltf/LeePerrySmith/LeePerrySmith.glb'); o=[x for x in bpy.data.objects if x not in a and x.type=='MESH'][0]; o.name='head'; act(o); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); act(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    P=np.array([v.co[:] for v in o.data.vertices]); print('lps',P.min(0).round(2),P.max(0).round(2)); return o
def norm(o,chin,top):     # into the head frame: from its own chin and crown heights
    P=np.array([v.co[:] for v in o.data.vertices]); s=5.7/(top-chin); q=P[(P[:,2]>chin+.3*(top-chin))]; c=((q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2); P=(P-np.array([c[0],c[1],top-.47*(top-chin)]))*s; o.data.vertices.foreach_set('co',P.ravel()); o.data.update(); return o
class Skull:              # how far from the skin, and which way is out
    def __init__(s,objs):
        P=[];N=[]
        for o in objs:
            me=o.data; me.calc_loop_triangles(); V_=np.array([v.co[:] for v in me.vertices]); Nn=np.array([v.normal[:] for v in me.vertices]); P.append(V_);N.append(Nn); T=np.array([t.vertices[:] for t in me.loop_triangles]); P.append(V_[T].mean(1)); n=Nn[T].mean(1); N.append(n/np.linalg.norm(n,axis=1,keepdims=True).clip(1e-6))
        s.P=np.concatenate(P); s.N=np.concatenate(N); s.t=cKDTree(s.P)
    def sd(s,p):
        d,i=s.t.query(p,4); w=1/(d+.02)**2; w/=w.sum(1,keepdims=True); q=(s.P[i]*w[...,None]).sum(1); n=(s.N[i]*w[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True).clip(1e-6); return ((p-q)*n).sum(1),n
def unit(v): return v/np.linalg.norm(v,axis=1,keepdims=True).clip(1e-9)
def roots(o,mask,n,rg):   # n roots spread over the scalp, thinned by mask(p)->0..1
    me=o.data; me.calc_loop_triangles(); P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); T=np.array([t.vertices[:] for t in me.loop_triangles]); C=P[T].mean(1); m=mask(C,N[T].mean(1)); a=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)*m; k=rg.choice(len(T),n,p=a/a.sum()); u=rg.random((n,2)); f=u.sum(1)>1; u[f]=1-u[f]; w=np.c_[1-u.sum(1),u]; return (P[T[k]]*w[...,None]).sum(1),unit((N[T[k]]*w[...,None]).sum(1))
def scalp(front=1.55,temple=.55,nape=-1.9,recede=0):   # where hair grows: over the brow line, round the ears, down to the nape
    def f(p,n):
        x,y,z=p.T; ax=np.abs(x); r=np.clip((-y)/2.6,-1,1)      # 1 at the face, -1 behind
        line=np.where(r>.25,front+recede*np.clip(ax-.25,0,1.2)*1.2-.55*np.clip(ax-1.1,0,2)*(recede==0),np.where(r>-.12,temple+(front-temple)*np.clip((r+.12)/.37,0,1)**1.4,nape+(temple-nape)*np.clip((r+.75)/.63,0,1)**1.6)); return 1/(1+np.exp(-(z-line)*14))
    return f
def grow(R,N,sk,flow,length,steps,rg,lay=(.03,.35),grav=.0,stiff=.55,lift=0.):   # strands: flow(p,n,root,t)->direction; kept lay(root) off the skin
    n=len(R); L=length if isinstance(length,np.ndarray) else np.full(n,length); ds=(L/steps)[:,None]; h=lay[0]+(lay[1]-lay[0])*rg.random(n)**1.3; p=R+N*.01; pts=[R.copy(),p+N*np.minimum(.12,h)[:,None]]; p=pts[1].copy(); d=unit(flow(p,N,R,0)+N*(.6+lift))
    for i in range(steps):
        t=i/steps; s_,nn=sk.sd(p); f=flow(p,nn,R,t); near=np.clip(1-(s_-h)/.6,0,1)[:,None]; f=f-nn*(f*nn).sum(1,keepdims=True)*near; w=unit(f)+np.array([0,0,-1])*grav*(1-.6*near); d=unit(d*stiff+unit(w)*(1-stiff)); q=p+d*ds; s_,nn=sk.sd(q); push=np.clip(h*min(1,.35+t*3)-s_,0,.5)[:,None]; q=q+nn*push; d=unit(q-p); p=q; pts.append(p.copy())
    return np.stack(pts,1)
def clump(S,rg,k,amt=.6,tip=1.0,start=.15):    # locks: strands drawn to a neighbour's line toward their tips
    n=len(S); c=rg.choice(n,k,replace=False); t=cKDTree(S[c,0]); i=t.query(S[:,0])[1]; m=S.shape[1]; w=(np.clip((np.linspace(0,1,m)-start)/(1-start),0,1)**.8*amt)[None,:,None]*(.6+.4*rg.random(n))[:,None,None]; return S*(1-w)+S[c[i]]*w
def frizz(S,rg,a,f=5.):
    n,m,_=S.shape; t=np.linspace(0,1,m); ph=rg.random((n,3))*6.28; fr=f*(.7+.6*rg.random((n,3))); return S+(np.sin(t[None,:,None]*fr[:,None,:]*3+ph[:,None,:])*a*t[None,:,None]**.8)
def curl(S,rg,rad,turns,k=None):       # wound into ringlets; k: how many share one curl
    n,m,_=S.shape; T=np.gradient(S,axis=1); T/=np.linalg.norm(T,axis=2,keepdims=True).clip(1e-6); up=np.array([.3,.2,1.]); U=np.cross(T,up); U/=np.linalg.norm(U,axis=2,keepdims=True).clip(1e-6); Vv=np.cross(T,U); ph=rg.random(n)*6.28
    if k: c=rg.choice(n,k,replace=False); i=cKDTree(S[c,0]).query(S[:,0])[1]; ph=ph[c][i]+rg.normal(0,.35,n)
    t=np.linspace(0,1,m)[None]; a=ph[:,None]+t*6.283*turns*(.85+.3*(np.sin(ph*7)[:,None])); r=(rad*np.clip(t*5,0,1)*(.8+.4*rg.random(n))[:,None])[...,None]; return S+(U*np.cos(a)[...,None]+Vv*np.sin(a)[...,None])*r
def hairmat(n,mel,red,rough=.32,gray=0,tint=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); h=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; i=h.inputs; i['Melanin'].default_value=mel; i['Melanin Redness'].default_value=red; i['Roughness'].default_value=rough; i['Radial Roughness'].default_value=.45; i['Random Color'].default_value=.35; i['Random Roughness'].default_value=.2
    inf=nt.nodes.new('ShaderNodeHairInfo'); nt.links.new(inf.outputs['Random'],i['Random'])
    if gray:            # some strands white among the dark
        mr=nt.nodes.new('ShaderNodeMath'); mr.operation='LESS_THAN'; mr.inputs[1].default_value=gray; nt.links.new(inf.outputs['Random'],mr.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=mel; mu.inputs[2].default_value=.035; nt.links.new(mr.outputs[0],mu.inputs[0]); nt.links.new(mu.outputs[0],i['Melanin'])
    if tint: i['Tint'].default_value=(*lin(tint),1)
    nt.links.new(h.outputs[0],o.inputs[0]); return m
def strands(n,S,mat,r0=.020,r1=.006):    # to Blender hair curves
    c=bpy.data.hair_curves.new(n); k,m,_=S.shape; c.add_curves([m]*k); c.attributes['position'].data.foreach_set('vector',S.astype(np.float32).ravel()); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.tile(np.linspace(r0,r1,m),k).astype(np.float32)); c.materials.append(mat); o=bpy.data.objects.new(n,c); bpy.context.scene.collection.objects.link(o); return o
def skinmat(o,col,red=(205,96,80),old=0,tex=None,shine=.42):
    m=bpy.data.materials.new('skin'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(.30,.10,.05); b.inputs['Subsurface Scale'].default_value=.5; b.inputs['Roughness'].default_value=shine; tc=nt.nodes.new('ShaderNodeTexCoord')
    def noise(sc,d=4): n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; nt.links.new(tc.outputs['Object'],n.inputs['Vector']); return n
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); src=t.outputs[0]
        hs=nt.nodes.new('ShaderNodeMix'); hs.data_type='RGBA'; hs.blend_type='MULTIPLY'; hs.inputs[0].default_value=1; nt.links.new(src,hs.inputs[6]); hs.inputs[7].default_value=(*col,1); src=hs.outputs[2]
    else:
        n1=noise(1.3); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.45; mr.inputs[2].default_value=.75; mr.inputs[4].default_value=.35; nt.links.new(n1.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*lin(col),1); mx.inputs[7].default_value=(*lin(red),1); src=mx.outputs[2]
    if old:             # age spots
        n2=noise(2.6,2); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.62; mr.inputs[2].default_value=.68; mr.inputs[4].default_value=.55*old; nt.links.new(n2.outputs[0],mr.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*lin((150,92,62)),1); src=mx.outputs[2]
    nt.links.new(src,b.inputs['Base Color']); n3=noise(26,3); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.05; nt.links.new(n3.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); o.data.materials.clear(); o.data.materials.append(m); return m
def clothmat(n,col,scale=9,kind='weave',rough=.92,bump=.35):   # knit / weave with its own fine relief
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=.35; tc=nt.nodes.new('ShaderNodeTexCoord'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.1; no.inputs['Detail'].default_value=6; nt.links.new(tc.outputs['Object'],no.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.72; mr.inputs[4].default_value=1.2; nt.links.new(no.outputs[0],mr.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[6].default_value=(*lin(col),1); nt.links.new(mr.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    v=nt.nodes.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=scale; v.inputs['Detail'].default_value=2; nt.links.new(tc.outputs['Object'],v.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.06; nt.links.new(v.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return m
def plainmat(n,col,rough=.4,metal=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(col),1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; return m
def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m); return o
def light():      # the cabin: soft glow overhead, sun low from the windows on the right, cool sky from the left
    sc=bpy.context.scene; sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.55,.68,1,1); bg.inputs[1].default_value=.75
    for (loc,sz,e,c) in (((-3,-9,22),16,3000,(1,.96,.9)),((17,5,9),7,2600,(1,.86,.66)),((-16,4,8),9,900,(.62,.78,1)),((0,14,10),8,900,(.8,.9,1))): a=bpy.data.lights.new('a','AREA'); a.size=sz; a.energy=e*1.7; a.color=c; o=link(a,'a'); o.location=loc; o.rotation_euler=(V((0,0,0))-V(loc)).to_track_quat('-Z','Y').to_euler()
CELL=12.0     # a picture is 12 by 12 tiles
def shoot(path,res=640,spp=72,depth=True):
    sc=bpy.context.scene; cd=bpy.data.cameras.new('c'); cd.type='PERSP'; D=64; cd.angle=2*math.atan(CELL/2/D); cd.clip_end=400; co=link(cd,'c'); a=math.radians(5); co.location=(0,-D*math.cos(a),-1.0+D*math.sin(a)); co.rotation_euler=(V((0,0,-1.0))-co.location).to_track_quat('-Z','Y').to_euler(); sc.camera=co
    sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.04; sc.cycles.max_bounces=8; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=res; sc.view_settings.view_transform='Standard'; sc.cycles_curves.shape='RIBBONS'
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
