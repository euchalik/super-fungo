# tattoo.py : (v1255, Eric sent the design: "Make her tattoo") his MONICA lettering with the skull for its O, taken as it is. -> work/tat/tat.webp (ink, alpha) ; title.webp (white, for the title card)
import numpy as np,cv2
W='/home/claude/work/tat/'; g=cv2.imread('/home/claude/work/tat/monica.png').min(2).astype(np.float32); g=g[1005-12:1301+12,201-14:1528+14]; a=np.clip((205-g)/150,0,1)
def fit(w,h):
    s=min((w-8)/a.shape[1],(h-8)/a.shape[0]); q=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); o=np.zeros((h,w),np.float32); y,x=(h-q.shape[0])//2,(w-q.shape[1])//2; o[y:y+q.shape[0],x:x+q.shape[1]]=q; return o
def out(n,m,c,q=92): o=np.zeros((*m.shape,4),np.uint8); o[...,:3]=c; o[...,3]=(m*255).clip(0,255); cv2.imwrite(W+n+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,q])
m=fit(1024,232); rng=np.random.default_rng(4); n=cv2.GaussianBlur(rng.normal(0,1,m.shape).astype(np.float32),(0,0),9); n/=n.std(); out('tat',cv2.GaussianBlur(m,(0,0),.7)*(.95+.03*n).clip(.86,1),(52,36,30)); out('title',fit(1000,228),(255,255,255))
# her footprint, for the count of hits: what of the sole lies on the floor
B=[p for p in np.load('/home/claude/work/legs/feet2.npy',allow_pickle=True) if p['name']=='bare-leg'][0]; p=np.array(B['pos'],float); F=np.array(B['idx']); im=np.zeros((400,220),np.uint8); s=44
for f in F:
    c=p[f]
    if c[:,1].max()<.42: cv2.fillPoly(im,[np.round(np.c_[(c[:,0]+2.0)*s,(-c[:,2]+.5)*s]*16).astype(np.int32)],255,cv2.LINE_8,4)
im=cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((5,5))); im=cv2.GaussianBlur(im,(0,0),1.5); ys,xs=np.where(im>90); im=im[ys.min()-4:ys.max()+5,max(0,xs.min()-4):xs.max()+5]; im=cv2.resize(im,(int(im.shape[1]*160/im.shape[0]),160),interpolation=cv2.INTER_AREA); out('print',im/255.,(255,255,255)); print('print',im.shape)
cv2.imwrite('/tmp/fp.png',im)
