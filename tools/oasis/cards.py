"""the far palms, photographed in Blender from the same models: po/cards.png (4 cells). python3.13 cards.py"""
import sys; sys.argv=['x']; import look; from look import *
mk=[lambda:palm(25,2.9,0,31,1),lambda:palm(19,2.5,6,32,1,(.6,0)),lambda:palm(22,2.7,3,33,1,(-.5,0)),lambda:palm(26,3.1,0,34,1)]; A=[]
for i,f in enumerate(mk):
    o=f(); sc=None; draw(o,'/tmp/_c.png',0,0,(0,-90,15),(0,0,15),20,(512,1024)); sc=bpy.context.scene; bpy.data.objects.remove([x for x in bpy.data.objects if x.name.startswith('pgnd')][0]); c=sc.camera; c.data.type='ORTHO'; c.data.ortho_scale=30; c.location=(0,-90,15); c.rotation_euler=(math.radians(90),0,0); sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath='/tmp/pc%d.png'%i; bpy.ops.render.render(write_still=True)
    q=cv2.imread('/tmp/pc%d.png'%i,-1).astype(np.float32); a=q[...,3]/255; rgb=q[...,:3]; b=rgb*a[...,None]; 
    for s in(2,6,18): bb=cv2.GaussianBlur(b,(0,0),s); ff=cv2.GaussianBlur(a,(0,0),s)[...,None]; rgb=np.where((a[...,None]<.5)&(ff>.02),bb/np.maximum(ff,1e-3),rgb) if s==2 else np.where((a[...,None]<.02)&(cv2.GaussianBlur(a,(0,0),s/3)[...,None]<=.02),bb/np.maximum(ff,1e-3),rgb)
    A.append(np.dstack([np.clip(rgb,0,255),np.clip(a*1.6,0,1)*255]))
A=np.hstack(A).astype(np.uint8); cv2.imwrite('/home/claude/work/po/cards.png',A); a=A[...,3:]/255.; cv2.imwrite('/tmp/cards.jpg',A[...,:3]*a+190*(1-a))
