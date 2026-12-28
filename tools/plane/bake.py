# bake.py cabin|wing : light and color of every reference thing baked to its corners, grouped by what moves together and by material
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); import time
wh=sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=W+wh+'.blend'); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; EXP=1.15 if wh=='cabin' else 1.0
J=json.load(open(W+'goff.json')); G={}
for o in [o for o in sc.objects if o.type=='MESH' and o.data.materials and o.get('ref',1) and not o.get('hi')]:
    m=o.data.materials[0].name
    if m.startswith('x_'): continue
    g=o.get('grp',''); g=g if g else 'cab'; G.setdefault((g,m),[]).append(o)
parts=[]; b=sc.render.bake; b.use_pass_direct=True; b.use_pass_indirect=True; b.target='VERTEX_COLORS'; b.use_pass_color=True
def smoothc(o,C):
    e=np.zeros(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); n=len(C); S_=C.copy()*2; c=np.full(n,2.); np.add.at(S_,e[:,0],C[e[:,1]]); np.add.at(S_,e[:,1],C[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1); return S_/c[:,None]
ON=sys.argv[2:]
for (g,m),os_ in G.items():
    if ON and g+'-'+m not in ON: continue
    t0=time.time(); o=join(os_,g+'_'+m) if len(os_)>1 else os_[0]; act(o); bs=o.data.materials[0].node_tree.nodes['Principled BSDF']; bs.inputs['Metallic'].default_value=0
    o.data.color_attributes.new('lit','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=o.data.color_attributes['lit']; sc.cycles.samples=160
    N=len(o.data.vertices); al=np.zeros(N*4,np.float32); o.data.color_attributes['alb'].data.foreach_get('color',al); al=al.reshape(-1,4)[:,:3]
    if m.endswith('_e'): D=tm(al*3)
    else:
        b.use_pass_color=False; bpy.ops.object.bake(type='DIFFUSE'); C=np.zeros(N*4,np.float32); o.data.color_attributes['lit'].data.foreach_get('color',C); C=smoothc(o,smoothc(o,C.reshape(-1,4)[:,:3])); al=np.zeros(N*4,np.float32); o.data.color_attributes['alb'].data.foreach_get('color',al); al=al.reshape(-1,4)[:,:3]; D=tm(C*al*EXP)
    mw=np.array(o.matrix_world); P=np.zeros(N*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; n=np.zeros(N*3); o.data.vertices.foreach_get('normal',n); n=n.reshape(-1,3)
    if g in J['goff']: P=P-np.array(J['goff'][g])
    o.data.calc_loop_triangles(); T=np.zeros(len(o.data.loop_triangles)*3,int); o.data.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3)
    f=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]]; parts.append(dict(name=g+'-'+m,mat=g+'-'+m,pos=f(P),nrm=f(n),col=np.c_[D,np.ones(N)],idx=T,uv=None,double=False)); print(g,m,N,len(T),'mean',D.mean(0).round(2),round(time.time()-t0,1),flush=True)
if ON: Q={p['name']:p for p in np.load(W+'parts_'+wh+'.npy',allow_pickle=True)}; Q.update({p['name']:p for p in parts}); parts=list(Q.values())
np.save(W+'parts_'+wh+'.npy',np.array(parts,dtype=object),allow_pickle=True)
