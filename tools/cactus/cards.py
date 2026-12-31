"""the bushes out in the field, photographed in Blender in the level's sun: ct/cards.png (4 x 2 cells, clear behind). python3.13 cards.py"""
import sys; from see import *; import tracer; Z=512; CELL=[(14.5,14.5),(13.,13.),(15.,15.),(8.5,8.5),(7.,7.),(8.5,8.5),(14.,14.),(4.6,4.6)]
MKS=[lambda:creosote(13,901,1.,2.6),lambda:creosote(11.5,902,.8,2.6),lambda:creosote(13.5,903,1.,2.6),lambda:drybrush(6.3,904),lambda:drybrush(5.4,905),lambda:cholla(7.4,906),lambda:ocotillo(12.,907)[0],lambda:brittle(3.1,908)]
import lit as LT; LT.EMIT['glow']=1.; LT.KIND['glow']=(1,1,1,1,0)
for i,mk in enumerate(MKS):
    fresh(); o=mk(); 
    gp=np.array([[-60,-60,0],[60,-60,0],[60,60,0],[-60,60,0]],float); V=[gp]; F=[np.array([[0,1,2],[0,2,3]])]; b=4
    for l in o.values():
        for q in l: V.append(q['P']); F.append(q['F']+b); b+=len(q['P'])
    tracer.setup(np.vstack(V),np.vstack(F)); bpy.context.scene.world=None
    for m,l in o.items():
        P,N,C=[np.vstack([q[k] for q in l]) for k in 'PNC']; F=np.vstack([q['F']+z for q,z in zip(l,np.r_[0,np.cumsum([len(q['P']) for q in l])][:-1].astype(int))]); L=tracer.lit(P,nrm(N),m in tracer.THIN,6,20); lu=L.mean(1,keepdims=True); L=L/np.maximum(lu,1e-4)*(lu*1.18/(1+.52*lu)); E=np.clip(np.clip(C,0,1.6)**2.2*L*.80,0,4)**(1/2.2); ob('p'+m,Part(P,F,E),'glow',N)
    w=CELL[i][0]; sc=bpy.context.scene; c=bpy.data.cameras.new('C'); c.type='ORTHO'; c.ortho_scale=w; c.clip_end=500; k=bpy.data.objects.new('C',c); k.location=(0,-90,w*.5-w*.04); k.rotation_euler=(math.radians(90),0,0); sc.collection.objects.link(k); sc.camera=k; sc.render.resolution_x=sc.render.resolution_y=Z; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.file_format='PNG'; shot('/tmp/card%d.png'%i,24)
import cv2
A=np.zeros((2*Z,4*Z,4),np.uint8)
for i in range(8):
    q=cv2.imread('/tmp/card%d.png'%i,-1).astype(np.float32); a=q[...,3:]/255; rgb=q[...,:3]; b=rgb*a; f=a.copy()
    for s in (1,2,4,8,16,40): bb=cv2.GaussianBlur(b,(0,0),s); ff=cv2.GaussianBlur(f,(0,0),s)[...,None] if f.ndim==2 or f.shape[2]==1 else ff; m=(f<.02); fill=bb/np.maximum(ff,1e-4); rgb=np.where(a<.5,np.where(ff>1e-3,fill,rgb),rgb) if s==1 else np.where((a<.5)&(cv2.GaussianBlur(a[...,0],(0,0),s/2+.5)[...,None]<.02),fill,rgb)
    al=np.clip(a[...,0]*1.7,0,1); y,x=divmod(i,4); A[y*Z:(y+1)*Z,x*Z:(x+1)*Z]=np.dstack([np.clip(rgb,0,255),al*255]).astype(np.uint8)
cv2.imwrite('/home/claude/work/ct/cards.png',A); bg=np.full(A.shape[:2]+(3,),(150,170,185),np.float32); a=A[...,3:]/255.; cv2.imwrite('/tmp/cards.jpg',A[...,:3]*a+bg*(1-a))
