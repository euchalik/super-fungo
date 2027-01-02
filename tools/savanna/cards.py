"""far pictures, photographed in Blender from the same models: acacias (4 cells) and a strip of grass that repeats. python3.13 cards.py"""
import sys; sys.argv=['x']; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); import look; from look import *; from flora_sv import *
def shoot(o,cx,cz,wd,res,out):
    draw(o,'/tmp/_c.png',0,0,(cx,-90,cz),(cx,0,cz),20,res); sc=bpy.context.scene; bpy.data.objects.remove([x for x in bpy.data.objects if x.name.startswith('pgnd')][0]); c=sc.camera; c.data.type='ORTHO'; c.data.sensor_fit="HORIZONTAL"; c.data.ortho_scale=wd; c.location=(cx,-90,cz); c.rotation_euler=(math.radians(90),0,0); sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
    q=cv2.imread(out,-1).astype(np.float32); a=q[...,3]/255; rgb=q[...,:3]; b=rgb*a[...,None]
    for s in(2,6,18): bb=cv2.GaussianBlur(b,(0,0),s); ff=cv2.GaussianBlur(a,(0,0),s)[...,None]; rgb=np.where((a[...,None]<.5)&(ff>.02),bb/np.maximum(ff,1e-3),rgb) if s==2 else np.where((a[...,None]<.02)&(cv2.GaussianBlur(a,(0,0),s/3)[...,None]<=.02),bb/np.maximum(ff,1e-3),rgb)
    return np.dstack([np.clip(rgb,0,255),np.clip(a*1.6,0,1)*255]).astype(np.uint8)
A=[]
for i,(H,W,s) in enumerate(((24,15,1),(20,17,5),(27,16,9),(21,14,22))): A.append(shoot(acacia(H,W,s,26000),0,13.6,40,(1024,768),'/tmp/ac%d.png'%i))
A=np.vstack([np.hstack(A[:2]),np.hstack(A[2:])]); cv2.imwrite('/home/claude/work/sav/cards.png',A)
S=Dish(); r=rnd(8); PALE=((.40,.36,.15),(1.02,.88,.54)); DRYG=((.36,.33,.12),(.92,.76,.40)); SAGE=((.26,.32,.10),(.74,.70,.34))
for i in range(64):
    x,d=U(r,0,24),U(r,-1.5,2.5); h=U(r,3.2,6.4)*(1.0 if d>0 else .75); t=tuft(h,40,900+i,(PALE,DRYG,SAGE,PALE)[int(r.integers(4))],U(r,.35,.55),.075,.45,4 if r.uniform()<.5 else 0,4)
    for o_ in(-24,0,24): (-6<x+o_<30) and S.add(t,np.eye(3),(x+o_,d,0))
B=shoot(S,12,4.,24,(1536,512),'/tmp/gr.png'); cv2.imwrite('/home/claude/work/sav/strip.png',B)
bg=lambda q:(q[...,:3]*(q[...,3:]/255.)+np.array([200,190,170])*(1-q[...,3:]/255.)); cv2.imwrite('/tmp/cards.jpg',np.vstack([bg(A),bg(cv2.resize(B,(1536,512)))]))
