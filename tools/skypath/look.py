import pickle,sys,cv2,numpy as np
A=pickle.load(open('/home/claude/work/sky/banks.pkl','rb')); k=sys.argv[1]; f,b=A[k+'0'],A[k+'1']; px=36; x0=min(f['x0'],b['x0']);x1=max(f['x1'],b['x1']);u0=f['u0'];u1=max(b['u1'],f['u1'])+1; W,H=int((x1-x0)*px)+2,int((u1-u0)*px)+2; y=np.linspace(0,1,H)[:,None,None]; C=np.array([.56,.55,.60])*(1-y)+np.array([.98,.80,.50])*y; C=np.repeat(C,W,1)
def col(c): R,G,B=c[...,0:1],c[...,1:2],c[...,2:3]; return np.array([.33,.30,.36])*(.35+.9*G)+np.array([1.0,.66,.40])*R*.80+np.array([1.,.74,.36])*B*.75
for a in(b,f): im=a['im']; h,w=im.shape[:2]; X=int((a['x0']-x0)*px); Y=int((u1-a['u1'])*px); q=C[Y:Y+h,X:X+w]; im=im[:q.shape[0],:q.shape[1]]; q[:]=q*(1-im[...,3:])+col(im)*im[...,3:]
cv2.imwrite('/tmp/bk.png',(np.clip(C,0,1)[...,::-1]*255).astype(np.uint8)); print(C.shape)
