import pickle,sys,cv2,numpy as np
A=pickle.load(open('/home/claude/work/sky/banks.pkl','rb')); M=pickle.load(open('/home/claude/work/sky/more.pkl','rb')); ims=[]
def col(im,bg): R,G,B,a=[im[...,i:i+1] for i in range(4)]; c=np.array([.43,.475,.65])*(.52+.66*G)+np.array([.96,.80,.66])*R*.62+np.array([1.,.78,.48])*B*.3; m=c.max(-1,keepdims=True); c=np.where(m>.8,c*(.8+.2*(1-np.exp(-(m-.8)*2.2)))/np.maximum(m,.01),c); return np.clip(c*a+np.array(bg)*(1-a),0,1)
for k in sys.argv[1:]: ims+=[col(A[k+'F']['im'],[.30,.36,.52]),col(A[k+'B']['im'],[.3,.36,.52])]
t=M['twist']['im']; ims.append(col(np.vstack([t,t]),[.3,.36,.52])); w=max(i.shape[1] for i in ims); cv2.imwrite('/tmp/bk.png',(np.vstack([np.pad(i,((0,8),(0,w-i.shape[1]),(0,0))) for i in ims])[...,::-1]*255).astype(np.uint8))
for k in A:
    if k[1]=='T': h=A[k]['h']; d=np.linspace(A[k]['d0'],A[k]['d1'],h.shape[0]); m=(abs(d)<.6); q=h[m][:,40:-40]; print(k,'walk',q.min().round(2),q.max().round(2),q.mean().round(2))
