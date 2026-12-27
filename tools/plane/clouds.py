# puffy clouds lit by a low warm sun, rendered in Blender as pictures with clear edges (for the sky, the cloud floor and the ones that fly into him)
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read())
for q in range(4):
    sc=fresh(); r=random.Random(11+q*7); bm=bmesh.new(); W_=(4.2,3.2,5.0,3.6)[q]
    S0=[]
    for k in range(26):
        x=max(-W_,min(W_,r.gauss(0,W_*.45))); top=2.3*math.exp(-(x/(W_*.55))**2)*(1+.4*math.sin(x*1.9+q)); S0.append((V((x,r.uniform(-.6,.6),r.random()*max(.2,top))),(.42+.42*r.random())*(1-.4*abs(x)/W_)))
    def grow(L,n,k0,k1):          # smaller billows budding out of each billow, mostly up and toward us
        out=[]
        for (c,R_) in L:
            for _ in range(n):
                d=V((r.gauss(0,1),r.gauss(-.5,.9),r.gauss(.45,.9))).normalized(); q_=c+d*R_*.86
                if q_.z>-.45: out.append((q_,R_*r.uniform(k0,k1)))
        return out
    S1=grow(S0,13,.34,.56); S2=grow(S1,9,.32,.52); S3=grow([a for a in S2 if a[0].y<.5],4,.34,.5)
    bm.free(); VS=[]; FS=[]; n0=0
    for L,sd in ((S0,4),(S1,3),(S2,2),(S3,2)):
        t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=sd,radius=1); tv=np.array([v.co[:] for v in t.verts]); tf=np.array([[v.index for v in f.verts] for f in t.faces]); t.free()
        for (c,R_) in L: VS.append(tv*R_+np.array(c)); FS.append(tf+n0); n0+=len(tv)
    VS=np.concatenate(VS); FS=np.concatenate(FS); me=bpy.data.meshes.new('c'); me.vertices.add(len(VS)); me.vertices.foreach_set('co',VS.ravel()); me.loops.add(FS.size); me.loops.foreach_set('vertex_index',FS.ravel()); me.polygons.add(len(FS)); me.polygons.foreach_set('loop_start',np.arange(0,FS.size,3)); me.update(calc_edges=True); o=link(me,'c'); mod(o,'REMESH',mode='VOXEL',voxel_size=.04); mod(o,'SMOOTH',factor=.5,iterations=3)
    smooth(o); m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.97,.97,.98,1); b.inputs['Roughness'].default_value=1; b.inputs['Subsurface Weight'].default_value=1; b.inputs['Subsurface Radius'].default_value=(1,1,1); b.inputs['Subsurface Scale'].default_value=.16; b.inputs['Specular IOR Level'].default_value=0; me=o.data; me.materials.clear(); me.materials.append(m)
    l=bpy.data.lights.new('s','SUN'); l.energy=4.3; l.angle=.12; l.color=(1,.88,.70); lo=link(l,'s'); lo.rotation_euler=V((-.62,.42,-.52)).to_track_quat('-Z','Y').to_euler()
    sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.42,.58,.92,1); bg.inputs[1].default_value=.55
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=2*W_+2.4; co=link(cd,'cam'); co.location=(0,-30,.95); co.rotation_euler=(math.pi/2,0,0); sc.camera=co; sc.render.film_transparent=True; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=768; sc.render.resolution_y=448; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=W+f'cloud{q}.png'; bpy.ops.render.render(write_still=True)
import cv2
A=[cv2.imread(W+f'cloud{q}.png',cv2.IMREAD_UNCHANGED) for q in range(4)]
for a in A:      # feather the rim and the flat foot away
    al=a[:,:,3].astype(np.float32)/255; s=cv2.GaussianBlur(al,(0,0),9); al=np.clip((s-.10)/.50,0,1)*np.clip(cv2.GaussianBlur(al,(0,0),1.6)*1.4-.1,0,1); h=al.shape[0]; g=np.clip((h*.93-np.arange(h))/(h*.30),0,1)[:,None]; al=al*g; c=a[:,:,:3].astype(np.float32); w=(a[:,:,3:4]>200).astype(np.float32); bl=cv2.GaussianBlur(c*w,(0,0),12)/(cv2.GaussianBlur(w,(0,0),12)[:,:,None]+1e-3); a[:,:,:3]=np.where(w>0,c,bl).clip(0,255); a[:,:,3]=(al*255).astype(np.uint8)
S_=np.vstack([np.hstack(A[:2]),np.hstack(A[2:])]); cv2.imwrite(W+'clouds.png',S_); cv2.imwrite(W+'clouds.webp',cv2.resize(S_,(1024,598)),[cv2.IMWRITE_WEBP_QUALITY,82])
b=np.full((*S_.shape[:2],3),(205,140,70),np.float32); k=S_[:,:,3:4]/255.; cv2.imwrite(W+'clouds_on_sky.jpg',b*(1-k)+S_[:,:,:3]*k)
