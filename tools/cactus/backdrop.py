"""his Palm Springs panorama -> the level's sky and mountains (python3 backdrop.py): ct_sky.webp (clouds, the ridge filled in behind) and ct_mtn.webp (the range itself, cut along its ridge)"""
import cv2,numpy as np
A=cv2.imread('/mnt/user-data/uploads/981b74ea-image.jpg').astype(np.float32); H,W=A.shape[:2]; K=W/2330; GL=905
# the dead twig and bush tops that stand up over the hills: cloned over from clean hillside beside them
def clone(x0,x1,y0,y1,dx,dy=0,f=14):
    s=A[y0+dy:y1+dy,x0+dx:x1+dx].copy(); m=np.zeros((y1-y0,x1-x0),np.float32); m[f:,f:-f]=1; m=cv2.GaussianBlur(m,(0,0),f/2)[...,None]; t=A[y0:y1,x0:x1]; lo=lambda q:cv2.GaussianBlur(q,(0,0),22); A[y0:y1,x0:x1]=t*(1-m)+(s-lo(s)+lo(t))*m
clone(1700,1812,868,908,0,-46,8); clone(1785,1905,742,935,150)
R=np.array([(0,715),(50,712),(90,724),(130,706),(230,700),(300,690),(400,680),(485,667),(520,672),(560,690),(660,712),(760,690),(840,668),(880,672),(925,662),(955,680),(975,675),(1035,654),(1110,675),(1200,655),(1290,645),(1340,660),(1400,650),(1450,635),(1530,590),(1570,588),(1600,592),(1660,578),(1710,592),(1760,592),(1840,590),(1870,575),(1940,530),(1990,490),(2060,497),(2150,487),(2250,492),(2330,490)],float)*K
xs=np.arange(W); r=np.interp(xs,R[:,0],R[:,1]); g=cv2.cvtColor(A.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.6); gy=g[3:]-g[:-3]     # bright cloud over dark rock: the ridge is the strongest fall
S=16; cost=np.zeros((2*S+1,W),np.float32)
for i in range(W): y=int(round(r[i])); cost[:,i]=gy[np.clip(np.arange(y-S,y+S+1),0,H-5),i]+abs(np.arange(-S,S+1))*.25
D=cost.copy(); P=np.zeros(D.shape,int)
for i in range(1,W):
    c=np.stack([np.roll(D[:,i-1],s)+abs(s)*1.5 for s in(-2,-1,0,1,2)]); c[0,-2:]=c[1,-1]=c[3,0]=c[4,:2]=1e9; j=c.argmin(0); D[:,i]+=c.min(0); P[:,i]=np.arange(2*S+1)-np.array([-2,-1,0,1,2])[j]
j=int(D[:,-1].argmin()); rr=np.zeros(W)
for i in range(W-1,-1,-1): rr[i]=round(r[i])+j-S+1.5; j=int(np.clip(P[j,i],0,2*S))
rr=cv2.GaussianBlur(rr.reshape(1,-1).astype(np.float32),(0,0),1.0)[0]
soft=np.interp(xs/K,[0,640,760,1080,1130,1370,1420,1480,1530,1960,2020,2330],[7,7,2,2,6,6,2,2,14,16,3,3]); Y=np.arange(H)[:,None]; al=np.clip((Y-rr[None]+soft[None]*.3)/(soft[None]*1.3)+.2,0,1); al=al*al*(3-2*al)
# behind the ridge: cloud carried on down, blurred, so the sky can drift
Sk=A.copy(); mk=(Y>rr[None]-soft[None]-5); up=np.zeros_like(A)
for i in range(W): y=int(rr[i]-soft[i]-8); q=np.arange(H); m=np.clip(2*y-q,y-170,H-1); up[:,i]=A[np.where(q<=y,q,m),i]
b=cv2.GaussianBlur(up,(0,0),9); w=cv2.GaussianBlur(mk.astype(np.float32),(0,0),4)[...,None]; Sk=Sk*(1-w)+b*w
OW=4096; s=OW/W; big=lambda q:cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4)
def crisp(q,a): return np.clip(q+a*(q-cv2.GaussianBlur(q,(0,0),1.5))+.5*a*(q-cv2.GaussianBlur(q,(0,0),5)),0,255)
sk=big(Sk); gl=int(GL*s); OH=2048; top=OH-(gl+90); sk=sk[:gl+90]                                # the horizon sits 90 px up from the bottom
rows=np.percentile(sk[:260],8,axis=0,keepdims=True); c0=cv2.GaussianBlur(np.hstack([rows[:,::-1],rows,rows[:,::-1]]).astype(np.float32),(0,0),190)[:,OW:2*OW]; fa=np.clip(np.arange(len(sk))/300.,0,1)[:,None,None]; fa=fa*fa*(3-2*fa); sk=sk*fa+c0*(1-fa)      # his clouds thin out into open blue at the photo's top edge
t=np.linspace(1,0,top)[:,None,None]; ext=c0*(1-t)+(c0*.35+np.array([150,84,44.])*.65)*t; sky=np.vstack([ext,sk]); sky[OH-80:]=np.array([118,146,164.])
f=np.clip(1-abs(np.arange(OH)-top)/60,0,1)[:,None,None]; lu=sky.mean(2,keepdims=True); sky=(lu+(sky-lu)*1.16)*1.05; sky=sky+np.random.default_rng(1).normal(0,.7,sky.shape[:2])[...,None]
cv2.imwrite('/home/claude/work/ct/ct_sky.webp',np.clip(sky,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite('/home/claude/work/ct/sky.png',sky.astype(np.uint8))
mt=crisp(big(A),.55); ma=big(al.astype(np.float32)); y1=gl+120; y0=y1-1024; mt=mt[y0:y1]; ma=np.clip(ma[y0:y1],0,1); q=np.arange(1024); ma=ma*np.clip((gl+70-(q+y0))/80.,0,1)[:,None]
rgn=np.random.default_rng(2); gr=cv2.GaussianBlur(rgn.normal(0,1,(1024,OW)).astype(np.float32),(0,0),.8); mt=mt*(1+.05*gr[...,None]); lu=mt.mean(2,keepdims=True); mt=(lu+(mt-lu)*1.35)*np.array([.99,1.10,1.17])*1.06
cv2.imwrite('/home/claude/work/ct/ct_mtn.webp',np.dstack([np.clip(mt,0,255),ma*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
v=sky[-1024-0:].copy(); yb=OH-90; o=yb-(gl-y0); comp=sky.copy(); comp[o:min(OH,o+1024)]=comp[o:min(OH,o+1024)]*(1-ma[:OH-o,:,None])+mt[:OH-o]*ma[:OH-o,:,None]; cv2.imwrite('/tmp/bk.jpg',cv2.resize(comp,None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA)); cv2.imwrite('/tmp/bk2.jpg',comp[1000:2000,2400:3900]); cv2.imwrite('/tmp/bk3.jpg',cv2.resize(sky,None,fx=.4,fy=.4))
print(top,gl,y0,'gl in mtn',gl-y0)
