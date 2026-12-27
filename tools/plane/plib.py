# helpers for the Airplane level's models (on top of tools/bath2/lib.py). Tile units (1 tile = 4 cm): x toward the nose, y away from the aisle, z up from the cabin floor
exec(open('/home/claude/super-fungo/tools/bath2/lib.py').read())
sys.path.insert(0,'/home/claude/super-fungo/tools/plane'); import spec as S
W='/home/claude/work/pl/'
def lin(c): return tuple(((v/255)**2.2) for v in c)          # screen color 0..255 -> linear
def rrect(cx,cz,hx,hz,r,n=6):      # rounded rectangle loop in (x,z), counter-clockwise
    out=[]
    for (sx,sz,a0) in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(n+1): a=math.radians(a0+90*k/n); out.append((cx+sx*(hx-r)+r*math.cos(a), cz+sz*(hz-r)+r*math.sin(a)))
    return out
def loft(n,loops,caps=True):       # closed loops of 3D points, one after another -> a skin
    o=grid(n,loops,True,None,caps); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return smooth(o)
def pillow(n,prof,y0,y1,r,K=5,M=0,bulge=0):   # a profile in (x,z) carried across y, its two ends rounded in by r; M extra stations between; bulge: fatter in the middle
    cx=sum(p[0] for p in prof)/len(prof); cz=sum(p[1] for p in prof)/len(prof); ys=[]
    for k in range(K+1): a=math.pi/2*k/K; ys.append((y0+r*(1-math.sin(a)), r*(1-math.cos(a))))
    ys=ys[::-1]; mid=[(y0+r+(y1-y0-2*r)*(k+1)/(M+1),0) for k in range(M)]; ys2=[(y1-(y-y0),d) for (y,d) in ys][::-1]
    loops=[]
    for (y,d) in ys+mid+ys2:
        t=(y-y0)/(y1-y0); bf=1+bulge*math.sin(math.pi*t); L=[]
        for (x,z) in prof:
            dx=x-cx; dz=z-cz; l=math.hypot(dx,dz) or 1; s=max(0,(l-d)/l)
            L.append(V((cx+dx*s*bf, y, cz+dz*s*bf)))
        loops.append(L)
    return loft(n,loops)
def prism(n,prof,y0,y1,bev=.12,seg=3):     # a flat-ended profile in (x,z) from y0 to y1, its edges eased
    K=len(prof); vs=[(x,y0,z) for (x,z) in prof]+[(x,y1,z) for (x,z) in prof]; fs=[tuple(range(K))[::-1],tuple(range(K,2*K))]+[(i,(i+1)%K,K+(i+1)%K,K+i) for i in range(K)]
    o=mesh(n,vs,fs,smooth=False); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if bev: mod(o,'BEVEL',width=bev,segments=seg,limit_method='ANGLE',angle_limit=math.radians(40))
    return smooth(o,35)
def dice(o,s=1.0,axes='xyz'):      # cut along a lattice so the baked light has corners to sit on
    bm=bmesh.new(); bm.from_mesh(o.data); bb=[min(v.co[i] for v in bm.verts) for i in range(3)]+[max(v.co[i] for v in bm.verts) for i in range(3)]
    for ai,a in enumerate('xyz'):
        if a not in axes: continue
        k=math.floor(bb[ai]/s)+1
        while k*s<bb[ai+3]:
            no=[0,0,0]; no[ai]=1; co=[0,0,0]; co[ai]=k*s
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,dist=1e-4); k+=1
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(o.data); bm.free(); return o
def xf(o,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
    M=Matrix.Translation(loc)@Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X')@Matrix.Diagonal((*sc,1)); o.data.transform(M); o.data.update(); return o
def sm(o,name,col,rough=.6,metal=0): return setm(o,name,lin(col),rough,metal)
def tag(os_,grp,ref=True):
    for o in (os_ if isinstance(os_,(list,tuple)) else [os_]): o['grp']=grp; o['ref']=1 if ref else 0
    return os_
def copyto(os_,dx,grp):            # stand-ins of a repeated thing: they throw shadows and bounce light, and are not baked
    out=[]
    for o in os_:
        c=o.copy(); c.data=o.data; bpy.context.scene.collection.objects.link(c); c.location=(dx,0,0); c['grp']=grp; c['ref']=0; out.append(c)
    return out
def cyl(n,a,b,r,K=12,r2=None):
    return tube(n,[V(a)+(V(b)-V(a))*t for t in (0,.5,1)],(lambda t:r+((r2 if r2 is not None else r)-r)*t),K)
def sphere(n,c,r,sc=(1,1,1),seg=20):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2+2,radius=1); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(c)@Matrix.Diagonal((r*sc[0],r*sc[1],r*sc[2],1))); return smooth(link(me,n))
def preview(path,cam,look,res=(720,960),samples=48,lens=50,ev=0):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=ev
    cd=bpy.data.cameras.new('pc'); cd.lens=lens; cd.clip_end=5000; co=link(cd,'pc'); co.location=cam; d=V(look)-V(cam); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=co
    sc.render.image_settings.file_format='JPEG'; sc.render.filepath=path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(co)
