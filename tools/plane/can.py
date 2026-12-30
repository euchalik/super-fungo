# can.py : (v1255) what Monica kicks across the floor: a dented can of Fungo Fizz, and a pretzel crumb that jumps when she stamps. -> work/legs/can.npy, can.png
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); fresh()
import cv2; from PIL import Image,ImageDraw,ImageFont
L='/home/claude/work/legs/'; R=.82; PF=[(0,.16),(.40,.13),(.58,.02),(.63,0),(.68,.03),(.76,.14),(R,.30)]+[(R,z) for z in np.linspace(.42,2.62,22)]+[(.80,2.70),(.70,2.88),(.685,2.93),(.71,2.97),(.70,3.0),(.665,2.99),(.65,2.90),(.60,2.88),(.30,2.885),(0,2.885)]
N=72; rng=np.random.default_rng(3); vs=[];fs=[];uv=[]
def dent(a,z): return .20*math.exp(-(((a-2.2+.35*(z-1.6))/.42)**2+((z-1.65)/.62)**2))+.11*math.exp(-(((a-4.7)/.30)**2+((z-1.05)/.35)**2))-.035*math.exp(-(((a-2.2)/.75)**2+((z-1.65)/.85)**2))+.012*math.sin(a*9+z*3)*math.exp(-((z-1.6)/.8)**2)
for r,z in PF:
    for j in range(N+1):
        a=2*math.pi*j/N; q=r-(dent(a%(2*math.pi),z) if r>.79 else 0); vs.append((math.cos(a)*q,math.sin(a)*q,z)); uv.append((j/N, .02+.96*(z-.30)/2.32*.72+.13 if r>.79 else None))
M=len(PF); fs=[[i*(N+1)+j,i*(N+1)+j+1,(i+1)*(N+1)+j+1,(i+1)*(N+1)+j] for i in range(M-1) for j in range(N)]
o=mesh('can',vs,fs); smooth(o); T=1024
im=Image.new('RGB',(T,T),(196,200,206)); d=ImageDraw.Draw(im); y=lambda v:int(T*(1-v)); d.rectangle((0,y(.86),T,y(.14)),fill=(236,96,24)); 
for i in range(T): w=.50+.055*math.sin(i/T*4*math.pi); d.line((i,y(w+.17),i,y(w-.17)),fill=(255,246,226)); d.line((i,y(w+.195),i,y(w+.18)),fill=(20,132,150)); d.line((i,y(w-.18),i,y(w-.195)),fill=(20,132,150))
fo=ImageFont.truetype('/home/claude/work/tat/p.ttf',10) if 0 else None
def word(t,cx,cy,h,col):
    m=np.zeros((400,1400),np.uint8); cv2.putText(m,t,(40,280),cv2.FONT_HERSHEY_DUPLEX,8,255,44,cv2.LINE_AA); ys,xs=np.where(m>0); m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]; m=cv2.resize(m,(int(m.shape[1]*h/m.shape[0]*.8),h),interpolation=cv2.INTER_AREA); q=Image.new('RGB',(m.shape[1],h),col); im.paste(q,(int(cx-m.shape[1]/2),int(cy-h/2)),Image.fromarray(m))
for cx in (T*.25,T*.75): word('FIZZ',cx,y(.52),150,(196,52,18)); word('FUNGO',cx,y(.615),46,(20,112,130)); word('ORANGE',cx,y(.245),40,(255,240,214))
a=np.array(im)[:,:,::-1].astype(np.float32); s=cv2.GaussianBlur(rng.normal(0,1,(T,T)).astype(np.float32),(0,0),1); a*=1+.02*(s/s.std())[:,:,None]
for _ in range(26): p=rng.integers(0,T,2); q=p+rng.integers(-90,90,2); b=np.zeros((T,T),np.uint8); cv2.line(b,tuple(map(int,p)),tuple(map(int,q)),255,1,cv2.LINE_AA); a+=(np.array([210,206,200])-a)*(b/255.*.6)[:,:,None]
cv2.imwrite(L+'can.png',a.clip(0,255).astype(np.uint8))
tab=tube('tab',[(math.cos(t)*.17,.10+math.sin(t)*.26,2.95) for t in np.linspace(0,2*math.pi,25)],lambda t:.045,6); smooth(tab)
P=[]; NV=[]; C=[]; U=[]; I=[]
def add(o,uvs=None):
    b=len(P); m=o.data; m.calc_loop_triangles()
    for k,v in enumerate(m.vertices):
        P.append(tuple(v.co)); NV.append(tuple(v.normal)); q=uvs[k] if uvs else (.5,.04); q=(.5,.04) if q[1] is None else q; U.append(q); z=v.co.z; r=math.hypot(v.co.x,v.co.y); c=1. if r>.72 else (.62 if z>2.86 and r<.66 else .85); C.append((c,c,c,1))
    I.extend([[b+i for i in t.vertices] for t in m.loop_triangles])
add(o,uv); add(tab)
# in the game its axis points at us: top toward the camera. x across, y up, z toward us
Q=np.array(P); n=np.array(NV); conv=lambda v:np.c_[v[:,0],v[:,1],v[:,2]]; Q[:,2]-=1.5; can=dict(name='can-can',mat='can-can',pos=conv(Q).astype(np.float32),nrm=conv(n).astype(np.float32),col=np.array(C,np.float32),idx=np.array(I,int),uv=np.array(U,np.float32),double=False)
fresh(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.16); o=bpy.context.object
for v in o.data.vertices: k=1+.28*math.sin(v.co.x*31+1)*math.sin(v.co.y*27)+.2*math.sin(v.co.z*37+2); v.co=v.co*k; v.co.z*=.72
smooth(o); m=o.data; m.calc_loop_triangles(); p=np.array([v.co[:] for v in m.vertices]); nn=np.array([v.normal[:] for v in m.vertices]); br=(p[:,2]>.02)&(np.sin(p[:,0]*40)>-.4); col=np.where(br[:,None],(.52,.26,.09),(.86,.68,.42)); cr=dict(name='can-crumb',mat='can-crumb',pos=p.astype(np.float32),nrm=nn.astype(np.float32),col=np.c_[col,np.ones(len(p))].astype(np.float32),idx=np.array([t.vertices[:] for t in m.loop_triangles],int),uv=np.zeros((len(p),2),np.float32),double=False)
np.save(L+'can.npy',np.array([can,cr],object),allow_pickle=True); print('can tris',len(I),'crumb',len(cr['idx']))
if 'look' in sys.argv:
    fresh(); o=mesh('c',[(x,-z,y) for x,y,z in can['pos'].tolist()],can['idx'].tolist()); l=o.data.uv_layers.new(name='uv'); l.data.foreach_set('uv',can['uv'][can['idx'].ravel()].ravel()); smooth(o); m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(L+'can.png'); bs=m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(t.outputs[0],bs.inputs[0]); bs.inputs['Roughness'].default_value=.3; bs.inputs['Metallic'].default_value=.4; o.data.materials.append(m)
    a=bpy.data.lights.new('s','AREA'); a.energy=700; a.size=5; ao=bpy.data.objects.new('s',a); bpy.context.scene.collection.objects.link(ao); ao.location=(-4,-5,6); ao.rotation_euler=(-ao.location).to_track_quat('-Z','Y').to_euler(); preview('/tmp/can.jpg',(3.2,-6,3.5),(0,0,0),(520,420),24,55,0)
