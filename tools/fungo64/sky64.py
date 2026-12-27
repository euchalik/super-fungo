# Fungo 64's sky from Eric's picture: a 256x256 half (mirrored in the game, so it wraps with no seam) and the sun as its own 64x64 sprite
import numpy as np, cv2, json, base64, io
from PIL import Image
im=np.array(Image.open('/mnt/user-data/uploads/4f0f44bb-image.jpg').convert('RGB')).astype(np.float32); B=np.array([22,24,233],np.float32); Q=np.array([25,25,230],np.float32)
sun=im[44:172,190:318].copy(); a=np.clip((sun[...,0]-24)/231,0,1); y,x=np.mgrid[0:128,0:128]; cx,cy=(252-190),(106-44); r=np.hypot(x-cx,y-cy); a*=1-np.clip((r-30)/28,0,1)**1.5*1.0; a[r>58]=0
a=cv2.GaussianBlur(a.astype(np.float32),(0,0),0.8); a=cv2.resize(np.roll(np.roll(a,64-cx,1),64-cy,0),(64,64),interpolation=cv2.INTER_AREA); s=np.zeros((64,64,4),np.uint8); s[...,:3]=[238,252,255]; s[...,3]=np.round(np.clip(a*1.05,0,1)*255)
sky=im[:478].copy(); sky[40:175,195:312]=B                                          # the sun lifted out
d=np.abs(sky-B).max(-1); k=np.clip((d-14)/22,0,1)[...,None]; sky=Q*(1-k)+sky*k       # the blue made one clean blue
sm=cv2.resize(sky,(256,256),interpolation=cv2.INTER_AREA); P=Image.fromarray(np.clip(sm,0,255).astype(np.uint8)).quantize(96,dither=0)
def b(i): o=io.BytesIO(); i.save(o,'PNG'); return base64.b64encode(o.getvalue()).decode()
J={'sky':b(P),'sun':b(Image.fromarray(s))}; json.dump(J,open('n64/sky.json','w')); print({k:len(v) for k,v in J.items()},'cloud mean',im[430:478].reshape(-1,3).mean(0).round())
T=json.load(open('n64/terr.json')); nx,nz=T['nx'],T['nz']; H=np.array(T['H']).reshape(nz,nx); S=np.array(T['S8'],float).reshape(nz,nx); gz,gx=np.gradient(H,.75); N=np.stack([-gx,np.ones_like(H),-gz],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); m=(np.hypot(gx,gz)>.3); w=np.linalg.lstsq(np.c_[N[m],np.ones(m.sum())],S[m],rcond=None)[0]; print('light toward',(w[:3]/np.linalg.norm(w[:3])).round(2),'azimuth deg',np.degrees(np.arctan2(w[2],w[0])).round())
