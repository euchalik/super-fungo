# the six volumes of cloudvol.c -> one picture (3 x 2) for the game, inside models/pl_land.json
import numpy as np,cv2,base64,json,os
W='/home/claude/work/cld/'; T=[]
for i in range(6):
    a=np.fromfile(W+f'k{i}.raw',np.float32).reshape(384,640,4); A=a[:,:,3]; h,w=A.shape; e=np.minimum(1,np.minimum(np.arange(w),w-1-np.arange(w))/26)[None,:]*np.minimum(1,np.minimum(np.arange(h),h-1-np.arange(h))/20)[:,None]; A=np.clip(A*e*1.02,0,1); c=np.clip(a[:,:,:3],0,1); k=(A>.02).astype(np.float32)[:,:,None]; bl=cv2.GaussianBlur(c*k,(0,0),10)/(cv2.GaussianBlur(k,(0,0),10)[:,:,None]+1e-3); c=c*k+bl*(1-k); c=cv2.bilateralFilter(c.astype(np.float32),5,.08,2); T.append(np.dstack([c,A]))
S=np.vstack([np.hstack(T[:3]),np.hstack(T[3:])]); S=cv2.resize(S,(1536,614),interpolation=cv2.INTER_AREA); o=(S*255).clip(0,255).astype(np.uint8)[:,:,[2,1,0,3]]; cv2.imwrite(W+'clouds.webp',o,[cv2.IMWRITE_WEBP_QUALITY,80]); print('KB',os.path.getsize(W+'clouds.webp')//1024)
f='/home/claude/super-fungo/models/pl_land.json'; j=json.load(open(f)); j['extras']['clouds']='data:image/webp;base64,'+base64.b64encode(open(W+'clouds.webp','rb').read()).decode(); json.dump(j,open(f,'w'))
sky=np.array([190,100,30.]); R=[]
for w_ in ((1,0,.25),(0,1,.25),(.1,.1,1)): l=np.clip((S[:,:,:3]*np.array(w_)).sum(2,keepdims=True),0,1.1); q=np.array([150,112,88.])*(1-l)+np.array([222,244,255.])*l; R.append(sky*(1-S[:,:,3:])+q*S[:,:,3:])
cv2.imwrite(W+'c.jpg',np.vstack(R[:2]).clip(0,255).astype(np.uint8))
