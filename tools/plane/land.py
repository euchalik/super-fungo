# land.py : the land under the wing, from a real USGS Landsat 7 picture of the San Francisco Bay (public domain; 30 m a pixel; opengeos/data raster/landsat7.tif).
# Its colors are infrared, red, green: put back into what the eye sees; water gets its own blue. -> work/land/land.webp ; alpha is not kept: blue tells the water
import tifffile,numpy as np,cv2
W='/home/claude/work/land/'; a=tifffile.imread(W+'opengeos_data/raster/landsat7.tif').astype(np.float32)/255; N,R,G=a[:,:,0],a[:,:,1],a[:,:,2]; ok=a.max(2)>0
st=lambda x:np.clip((x-np.percentile(x[ok],1))/(np.percentile(x[ok],99.3)-np.percentile(x[ok],1)),0,1.15); n,r,g=st(N),st(R),st(G)
wat=1/(1+np.exp((n-.16-.10*(g-.3))*38)); wat=np.where(ok,wat,1); wat=cv2.GaussianBlur(cv2.morphologyEx(wat,cv2.MORPH_CLOSE,np.ones((3,3))),(0,0),.7)
veg=np.clip((n-r)*1.5,0,1); city=np.clip((r+g)*.75-veg*.9,0,1)
land=np.stack([.10+.86*r+.10*city,.115+.70*g+.17*n*veg+.10*city,.075+.62*g+.17*city-.06*veg],2); land=land*(1-veg[:,:,None]*np.array([.34,.26,.44]))
gray=land.mean(2,keepdims=True); land=np.clip(gray+(land-gray)*1.02,0,1.3)
sed=np.clip((r*1.6+g*.8)*1.1,0,1)[:,:,None]; sea=np.array([.018,.085,.165])*(1-sed)+np.array([.16,.36,.40])*sed
c=land*(1-wat[:,:,None])+sea*wat[:,:,None]
L=cv2.GaussianBlur(c,(0,0),1.1); c=np.clip(c+(c-L)*.9,0,1); c=np.clip(c,0,1)**.92
c=cv2.resize(c,(2048,1800),interpolation=cv2.INTER_AREA); o=(np.clip(c,0,1)*255).astype(np.uint8)[:,:,::-1]; cv2.imwrite(W+'land.webp',o,[cv2.IMWRITE_WEBP_QUALITY,80]); cv2.imwrite(W+'land_s.jpg',cv2.resize(o,(900,791),interpolation=cv2.INTER_AREA))
import os; print('KB',os.path.getsize(W+'land.webp')//1024, 'ground km',2181*.0237,1917*.0237)

# ---- a soft tileable noise for the low clouds and the high streaks: R billows, G wisps drawn out one way, B ripples
r=np.random.default_rng(8); n=512; fx,fy=np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n); f=np.hypot(fx,fy); f[0,0]=1e9
def fld(p,lo,hi,ax=1): g=np.hypot(fx*ax,fy/ax); g[0,0]=1e9; q=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*g**-p*(g>lo)*np.exp(-(g/hi)**2)).real; return (q-q.mean())/q.std()
a=fld(1.75,1.5,150); b=np.abs(fld(1.5,5,170)); R_=a*.62-b*.55; R_=(R_-R_.min())/(R_.max()-R_.min()); G_=fld(1.7,1.5,150,2.6); G_=np.clip(.5+G_*.19,0,1); B_=np.clip(.5+fld(.9,10,200)*.2,0,1); R_=np.argsort(np.argsort(R_.ravel())).reshape(n,n)/(n*n)
cv2.imwrite(W+'nz.png',(np.stack([B_,G_,R_],2)*255).astype(np.uint8)); cv2.imwrite(W+'nz.webp',(np.stack([B_,G_,R_],2)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
import json,base64
u=lambda p:'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
json.dump(dict(mesh={},extras=dict(land=u(W+'land.webp'),nz=u(W+'nz.webp'),credit='Landsat 7 picture of the San Francisco Bay: USGS, public domain.')),open('/home/claude/super-fungo/models/pl_land.json','w')); print(os.path.getsize('/home/claude/super-fungo/models/pl_land.json')//1024,'KB',os.path.getsize(W+'nz.webp')//1024)
