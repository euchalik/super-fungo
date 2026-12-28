# hi.py : detailed parts for the cabin (v1241). A stuffed panel is a sheet draped over a rounded slab; its seams, puckers and grain are one height
# field, coarse part moves the mesh, fine part becomes bump; its color picture (stitches, wear) is painted at the same resolution. Then everything is
# baked, light and gloss as the game's camera sees it, into one picture per group.
import cv2
from numpy.random import default_rng
D=100                                    # source texels per tile
def rn(h,w,sy,sx,seed):                  # smooth random field, blobs about sy by sx texels, spread 1
    r=default_rng(seed).normal(size=(max(4,int(h/sy)+4),max(4,int(w/sx)+4))).astype(np.float32); a=cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC); return a/(a.std()+1e-6)
def grain(h,w,cell,seed):                # leather: little pebbles with creases between
    g=default_rng(seed); n=int(h*w/cell**2); m=np.full((h,w),255,np.uint8); m[g.integers(0,h,n),g.integers(0,w,n)]=0; d=cv2.distanceTransform(m,cv2.DIST_L2,5); d=cv2.GaussianBlur(d,(0,0),.8); return 1-np.clip(d/(cell*.75),0,1.2)
IM={}
def image(n,a,data=False):               # a: rgb 0..255 (sRGB) or a height field
    h,w=a.shape[:2]; im=bpy.data.images.new(n,w,h,float_buffer=data,is_data=data); q=np.ones((h,w,4),np.float32); q[:,:,:3]=(a if a.ndim==3 else a[:,:,None]) if data else a/255.; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); IM[n]=im; return im      # row 0 is v=0
def pmat(n,col,hgt=None,rough=.45,metal=0,bump=1.,rgh=None,sheen=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.2; b.inputs['Sheen Weight'].default_value=sheen
    uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='uv'
    if isinstance(col,tuple): b.inputs['Base Color'].default_value=(*lin(col),1)
    else: t=nt.nodes.new('ShaderNodeTexImage'); t.image=image(n+'_c',col); nt.links.new(uv.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if hgt is not None:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=image(n+'_h',hgt.astype(np.float32),True); t.interpolation='Cubic'; nt.links.new(uv.outputs[0],t.inputs[0]); k=nt.nodes.new('ShaderNodeBump'); k.inputs['Distance'].default_value=bump; k.inputs['Strength'].default_value=1; nt.links.new(t.outputs[0],k.inputs['Height']); nt.links.new(k.outputs[0],b.inputs['Normal'])
    return m
def metal(n,col,rough,met=1.,noise_=.004,scale=30):       # brushed or cast metal, painted plastic: a little uneven
    m=pmat(n,col,None,rough,met); nt=m.node_tree; b=nt.nodes['Principled BSDF']; x=nt.nodes.new('ShaderNodeTexCoord'); z=nt.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=scale; z.inputs['Detail'].default_value=3; nt.links.new(x.outputs['Object'],z.inputs['Vector']); k=nt.nodes.new('ShaderNodeBump'); k.inputs['Distance'].default_value=noise_; nt.links.new(z.outputs[0],k.inputs['Height']); nt.links.new(k.outputs[0],b.inputs['Normal'])
    r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough*.8; r.inputs['To Max'].default_value=min(1,rough*1.25); nt.links.new(z.outputs[0],r.inputs['Value']); nt.links.new(r.outputs[0],b.inputs['Roughness']); return m
def giv(o,m): o.data.materials.clear(); o.data.materials.append(m); return o
def slab(hx,hy,r,R,wall):                # the sheet: a over x (-..+), b over y; returns texel grids
    ex=max(0,R*(math.pi/2-1))+wall; w=int(2*(hx+ex)*D); h=int(2*(hy+ex)*D); b,a=np.mgrid[:h,:w].astype(np.float32); a=(a+.5)/D-(hx+ex); b=(b+.5)/D-(hy+ex)
    qx=np.abs(a)-(hx-R-max(0,r-R)); qy=np.abs(b)-(hy-R-max(0,r-R)); rr=max(0,r-R); ox=np.maximum(qx,0); oy=np.maximum(qy,0); l=np.hypot(ox,oy); sd=l+np.minimum(np.maximum(qx,qy),0)-rr
    gx=np.where(l>1e-5,ox/np.maximum(l,1e-5),(qx>=qy)*1.)*np.sign(a); gy=np.where(l>1e-5,oy/np.maximum(l,1e-5),(qy>qx)*1.)*np.sign(b)
    th=np.clip(sd/R,0,math.pi/2); lat=np.where(sd>0,R*np.sin(th),sd); dep=np.where(sd>0,R*(1-np.cos(th)),0)+np.maximum(0,sd-R*math.pi/2)
    return dict(a=a,b=b,x=a-gx*(sd-lat),y=b-gy*(sd-lat),dep=dep,sd=sd-R*math.pi/2*0,e=-(sd-R*.6),h=h,w=w,wall=wall,R=R)       # e: how far inside the edge (tiles)
def sheet(n,g,H,emb,mt,step=5,fine=None):   # emb(x,y,depth)->V arrays; H moves it along its normal
    Hs=cv2.GaussianBlur(H.astype(np.float32),(0,0),step*.6); iy=np.unique(np.r_[np.arange(0,g['h']-1,step),g['h']-1]); ix=np.unique(np.r_[np.arange(0,g['w']-1,step),g['w']-1]); S_=np.ix_(iy,ix); P=np.stack(emb(g['x'][S_],g['y'][S_],g['dep'][S_]),-1).astype(np.float64)
    du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; P=P+N*Hs[S_][:,:,None]; r,c=len(iy),len(ix)
    uv=np.stack(np.meshgrid((ix+.5)/g['w'],(iy+.5)/g['h']),-1).reshape(-1,2); i,k=np.mgrid[:r-1,:c-1]; q=(i*c+k).ravel(); F=np.c_[q,q+1,q+c+1,q+c].tolist(); o=giv(mesh(n,P.reshape(-1,3),F,uv),mt); o['sheet']=1; o['sw']=g['w']/D; o['sh']=g['h']/D; o['gr']=r; o['gc']=c; return o
def seam(d,al,seed,pull=1,h=None):       # d: distance to the seam (tiles); al: place along it; the leather dives into it, swells beside it and puckers across it
    hh,ww=d.shape; ph=default_rng(seed).uniform(0,99); n=np.interp((al*7+ph)%200,np.arange(201),cv2.GaussianBlur(default_rng(seed).normal(size=(1,201)),(0,0),1.1).ravel()*2.2).astype(np.float32)
    return -.13*np.exp(-(d/.075)**2)-.06*np.exp(-d/.22)+pull*.030*n*np.exp(-d/.42)*(1-np.exp(-(d/.10)**2))
def stitch(C,d,al,col,off=.0,w=.020,ln=.16,gap=.24,H=None):     # a row of thread at distance off from the seam
    t=np.abs(d-off); f=(al/gap)%1; m=np.clip((w+.006-t)/.010,0,1)*np.clip((ln/gap-f)/.06,0,1)*np.clip(f/.06,0,1); C[:]=C*(1-m[:,:,None])+np.array(col,np.float32)*m[:,:,None]
    if H is not None: H+=.012*m-.010*np.exp(-(t/.05)**2)*(1-m)
    return C
def leather(g,col,seed,wear=.10):
    h,w=g['h'],g['w']; gr=cv2.GaussianBlur(grain(h,w,4.4,seed),(0,0),.7); C=np.ones((h,w,3),np.float32)*np.array(col,np.float32); C*=(1+.028*rn(h,w,150,150,seed+1)+.010*rn(h,w,14,14,seed+2)+wear*.6*(gr-.55))[:,:,None]; return C,.0036*(gr-.5)
def web_tex(L,seed,col=(56,62,82),edge=(38,43,60)):              # seat-belt webbing: ribs along it, a fine twill, thicker edges
    w=128; h=int(L*w/1.1); y,x=np.mgrid[:h,:w].astype(np.float32); u=x/w; rib=.5+.5*np.cos(u*2*math.pi*7); tw=((x+y*1.0)%8<4)*1.; tw2=((x-y)%8<4)*1.; k=(np.floor(u*7)%2); t=tw*k+tw2*(1-k); t=cv2.GaussianBlur(t.astype(np.float32),(0,0),.9)
    ed=np.clip((np.abs(u-.5)-.44)/.03,0,1); C=np.array(col,np.float32)*(1-ed[:,:,None])+np.array(edge,np.float32)*ed[:,:,None]; C=C*(.72+.34*t+.12*rib+.05*rn(h,w,30,30,seed))[:,:,None]; H=.016*t+.03*rib+.03*ed; return C,H
def ribbon(n,P,Wd,wid,th,mt,vlen=None,boxx=(),K=9):   # webbing: P points, Wd the way its width runs at each; both sides and edges
    P=[V(p) for p in P]; Wd=[V(q).normalized() for q in Wd]; N=len(P); s=[0]
    for i in range(1,N): s.append(s[-1]+(P[i]-P[i-1]).length)
    rows=[]; uv=[]; L=s[-1]
    for i in range(N):
        t=(P[min(N-1,i+1)]-P[max(0,i-1)]).normalized(); w=(Wd[i]-t*Wd[i].dot(t)).normalized(); nn=t.cross(w); r=[]
        for k in range(K): r.append(P[i]+w*wid*(k/(K-1)-.5)+nn*th/2*(1 if 0<k<K-1 else .4)); uv.append((k/(K-1),s[i]/L))
        for k in range(K)[::-1]: r.append(P[i]+w*wid*(k/(K-1)-.5)-nn*th/2*(1 if 0<k<K-1 else .4)); uv.append((k/(K-1),s[i]/L))
        rows.append(r)
    o=grid(n,rows,True,uv,True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return giv(smooth(o),mt)
def suv(o):                              # parts with a plain material still need the first map
    if not o.data.uv_layers: o.data.uv_layers.new(name='uv')
    elif 'uv' not in o.data.uv_layers: o.data.uv_layers[0].name='uv'
    return o
