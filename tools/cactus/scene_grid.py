import numpy as np
W=132
def hg(x,d): x=np.asarray(x,float); d=np.asarray(d,float); a=np.clip((np.abs(d)-1.5)/4.5,0,1); return a*a*(3-2*a)*(.34+.30*np.sin(x*.13+d*.21)+.20*np.sin(x*.31-d*.17)+.10*np.sin(x*.7+d*.5))*np.where(d<0,.55,1)
def ground():
    xs=np.r_[np.arange(-420,-60,18.),np.arange(-60,-8,2.),np.arange(-8,W+8,.33),np.arange(W+8,W+60,2.),np.arange(W+60,W+440,18.)]; ds=np.r_[np.arange(-34,-9,1.4),np.arange(-9,4,.30),np.arange(4,16,.42),np.arange(16,40,1.),np.arange(40,90,4.),np.arange(90,186,12.)]
    X,D=np.meshgrid(xs,ds,indexing='ij'); fade=np.clip(1-(D-40)/60,0,1); Z=hg(X,D)*fade-.02-np.clip(D-60,0,None)*.004; n=len(ds); P=np.stack([X,D,Z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]])
    gx,gd=np.gradient(Z,xs,ds); N=np.stack([-gx,-gd,np.ones_like(Z)],-1).reshape(-1,3); return dict(P=P,F=F,N=N/np.linalg.norm(N,axis=1,keepdims=True),C=np.ones((len(P),3)),UV=np.zeros((len(P),2)))
