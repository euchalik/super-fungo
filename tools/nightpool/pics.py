"""the printed vinyl and fabrics, painted here (RGB 0..1 arrays), shared by the preview and the game"""
import numpy as np
def fruit(kind,n=512):
    y,x=np.mgrid[0:n,0:n]/(n-1)*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); c=dict(orange=((1.,.42,.05),(1.,.94,.80),(1.,.52,.08),(1.,.72,.26)),lime=((.30,.68,.14),(.95,1.,.82),(.52,.84,.20),(.78,.96,.44)))[kind]; c=[np.array(v) for v in c]; k=10; s=(a*k/(2*np.pi))%1; e=np.abs(s-.5)*2; gap=(1-e)*0+np.minimum(s,1-s)*r*2*np.pi/k; seg=np.clip((np.minimum(gap-.020,np.minimum(.74-r-.05*e**4,r-.10)))/.012,0,1)
    rg=np.random.default_rng(1); f=np.zeros_like(r)
    for i in range(7): f+=np.sin(a*(60+i*17)+i*2+np.sin(r*(14+i*5)+i)*2.2)*(1/(i+1))
    juice=c[2]+(c[3]-c[2])*np.clip(.45+.28*f+.35*(r-.4),0,1)[...,None]; im=c[1]*(1-seg[...,None])+juice*seg[...,None]; w=np.clip((r-.825)/.012,0,1)[...,None]; im=im*(1-w)+c[0]*w; return np.clip(im,0,1)
def stripe(n=512):      # his bolster: navy, white, mint
    u=np.arange(n)/n; im=np.ones((8,n,3)); seq=[((.95,.97,.97),.030),((.36,.80,.76),.050),((.95,.97,.97),.022),((.36,.80,.76),.050),((.95,.97,.97),.028),((.10,.17,.55),.056),((.95,.97,.97),.022),((.10,.17,.55),.064)]; t=0; L=sum(w for _,w in seq); i=0; x=0
    for p in range(4):
        for c,w in seq: w=w/L/4; im[:,int(x*n):int((x+w)*n)+1]=c; x+=w
    return np.transpose(im,(1,0,2))[::-1]
def matp(n=512):
    im=np.zeros((n,n,3)); v=np.arange(n)/n; k=np.floor(v*7).astype(int); col=np.array([(.10,.72,.74),(.97,.97,.94)]); im[:]=col[k%2][:,None]; x=np.arange(n)/n; im[:,x<.155]=(1.,.42,.36); return im
def ballp(n=512):
    u=np.arange(n)/n; c=np.array([(.98,.97,.93),(.95,.22,.22),(.98,.97,.93),(.12,.45,.92),(.98,.97,.93),(1.,.78,.12)]); im=np.repeat(c[(u*6).astype(int)][None],n,0); im[:22]=(.98,.97,.93); im[-22:]=(.98,.97,.93); return im
def boardp(n=256):
    im=np.zeros((n,n,3)); im[:]=(.07,.30,.92); im[:,int(.60*n):int(.66*n)]=(.97,.97,.95); im[:,int(.70*n):int(.73*n)]=(.97,.97,.95); return im
def atlas():      # 3 x 2 cells of 512, a little bleed by clamping when read
    Z=lambda q:np.stack([np.asarray(np.clip(q,0,1)[np.linspace(0,q.shape[0]-1,512).astype(int)][:,np.linspace(0,q.shape[1]-1,512).astype(int)])],0)[0]
    s=stripe(); s=np.repeat(s[:,:1],512,1) if s.shape[1]!=512 else s
    return np.vstack([np.hstack([Z(fruit('orange')),Z(fruit('lime')),Z(s)]),np.hstack([Z(matp()),Z(ballp()),Z(boardp())])])
CELL=dict(orange=(0,0),lime=(1,0),stripe=(2,0),mat=(0,1),ball=(1,1),board=(2,1))
