# the twelve pictures -> one sheet (4 x 3) + each one's relief -> models/pl_heads.json
import cv2,numpy as np,json,base64,gzip,io,os; from PIL import Image; from scipy.ndimage import gaussian_filter
W='/home/claude/work/heads/'; N=['long','bun','crop','curls','granny','cap','hoodie','beanie','bald','pigtails','phones','bob']; C=700; S=np.zeros((3*C,4*C,4),np.uint8); DD=[]
for k,n in enumerate(N):
    f=W+f'h_{n}.png'; f=f if os.path.exists(f) else W+f'draft/h_{n}.png'; im=cv2.imread(f,cv2.IMREAD_UNCHANGED).astype(np.float32); a=im[:,:,3:]/255; p=np.concatenate([im[:,:,:3]*a,a],2); p=cv2.resize(p,(C,C),interpolation=cv2.INTER_AREA); al=p[:,:,3]; bl=p.copy(); out=np.where(al[...,None]>.02,p[:,:,:3]/np.maximum(al[...,None],.02),0)
    for s in (2,6,18,50): g=cv2.GaussianBlur(p,(0,0),s); fill=g[:,:,:3]/np.maximum(g[:,:,3:],1e-4); m=(al<.02)&(out.sum(2)==0)&(g[:,:,3]>1e-3); out[m]=fill[m]
    g=out/255; g=np.clip(g*{'granny':.74,'hoodie':.86,'bob':.98,'bald':.9}.get(n,1.02),0,None); g=np.where(g<.8,g,.8+.2*(1-np.exp(-(g-.8)/.2))); al=al.copy(); al[:4]=0; al[:,:3]*=1
    S[(k//4)*C:(k//4+1)*C,(k%4)*C:(k%4+1)*C]=np.dstack([g*255,al*255]).clip(0,255).astype(np.uint8)
    d=np.load(W+f'd_{n}.npy'); ok=d<8; w=gaussian_filter(ok.astype(float),1.2); f_=gaussian_filter(np.where(ok,d,0),1.2)/np.maximum(w,.02); d=np.where(w>.05,f_,0.); d=np.clip(gaussian_filter(d,.8),-3.2,1.6)*.8; DD.append([round(float(v),2) for v in d.ravel()])
b=io.BytesIO(); Image.fromarray(S[:,:,[2,1,0,3]]).save(b,'WEBP',quality=88,exact=True,method=6); j=dict(mesh={},names=N,n=25,cell=12.0,depth=DD,tex='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(),credit='Heads: MakeHuman base mesh (CC0); Infinite, 3D Head Scan by Lee Perry-Smith (CC-BY 3.0). Hair grown in Blender.'); f='/home/claude/super-fungo/models/pl_heads.json'; json.dump(j,open(f,'w'),separators=(',',':')); print('KB',os.path.getsize(f)//1024)
