"""the leaves' and stems' own pictures: blade tissue, vein network, relief (numpy) -> /home/claude/work/fe/lf_c.jpg, lf_n.jpg, stem.jpg
lf_*: 2048 x 2048: sunflower leaf (0,0 1024), zinnia/vine leaf (1024,0 1024), corn blade (0,1024 2048x512); x runs base to tip, y edge to edge"""
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as G
R=np.random.default_rng(5)
def ns(h,w,sx,sy,seed): r=np.random.default_rng(seed); n=G(r.standard_normal((h,w)),(sy,sx),mode='wrap'); return n/n.std()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def net(S,nv,bend,asp,cells,seed,palm=0):
    """distance to the veins of each order, in leaf widths"""
    y,x=np.mgrid[0:S,0:S]; u=(x+.5)/S; v=((y+.5)/S-.5)*2; sg=np.where(v<0,0,.5); a=np.abs(v)
    wob=.0045*ns(S,S,40,40,seed); f=bend*(a**.80)*(1-.35*u)+wob
    ph=(u-f)*nv/(1-.0*u)+sg; k=np.round(ph); d2=np.abs(ph-k)/nv*asp                       # side veins, alternating
    if palm:   # the two big ones that leave from the foot of the blade
        f2=u*1.05/(1+.9*u); d3=np.abs(a-1.55*u*(1-.55*u)-.02)*.75; d2=np.where(u<.62,np.minimum(d2,d3*1.0),d2)
    d1=np.abs(v)*.5
    p=np.random.default_rng(seed+1).random((cells,2)); q=np.c_[p[:,0]*1.0,p[:,1]*1.0]; t=cKDTree(np.concatenate([q+[i,j] for i in(-1,0,1) for j in(-1,0,1)])); wp=np.stack([u+.006*ns(S,S,14,14,seed+2),(v*.5+.5)+.006*ns(S,S,14,14,seed+3)],-1); D,_=t.query(wp.reshape(-1,2),3); D=D.reshape(S,S,3)
    d3=(D[...,1]-D[...,0])*.5; return u,v,d1,d2,d3
def leaf(S,nv,bend,asp,cells,seed,palm,cA,cB,cV):
    u,v,d1,d2,d3=net(S,nv,bend,asp,cells,seed,palm); a=np.abs(v)
    w1=.019*(1-u)**.8+.0035; w2=.0065*(1-a*.75)*(1-.45*u)+.0012; m1=np.exp(-(d1/w1)**2); m2=np.exp(-(d2/w2)**2)*ss(1.0,.90,a); m3=np.exp(-(d3/.0021)**2)*.8
    puff=np.clip(d2/.035,0,1)**.6; cell=np.clip(d3/.010,0,1)**.7
    h=.62*puff+.13*cell-.9*m1-.5*m2-.12*m3+.05*ns(S,S,6,6,seed+9)+.03*ns(S,S,1.6,1.6,seed+8)
    t=np.clip(.5+.20*ns(S,S,70,70,seed+4)+.10*ns(S,S,14,14,seed+5)+.05*ns(S,S,2,2,seed+6)-.18*(1-puff),0,1)[...,None]
    C=np.array(cA)*(1-t)+np.array(cB)*t; vm=np.clip(m1*.95+m2*.62+m3*.12,0,1)[...,None]; C=C*(1-vm)+np.array(cV)*vm
    C*=(1-.30*(np.exp(-(d1/(w1*2.6))**2)-m1).clip(0)-.20*(np.exp(-(d2/(w2*3))**2)-m2).clip(0))[...,None]     # the groove beside a vein
    e=ss(.93,1.0,a+.02*ns(S,S,20,20,seed+7))*.55; e=np.maximum(e,ss(.95,1.0,u)*.7)[...,None]; C=C*(1-e)+np.array((.50,.47,.17))*e
    s=np.zeros((S,S)); r=np.random.default_rng(seed+11)
    for _ in range(26): x,y=r.random(2)*S; s=np.maximum(s,np.exp(-((np.hypot(np.arange(S)[None]-x,np.arange(S)[:,None]-y))/(r.uniform(2,6)*S/1024))**4))
    s=(s*.7)[...,None]; C=C*(1-s)+np.array((.42,.34,.14))*s; return C,h,np.clip(1-m1*.8-m2*.45-.05*(1-cell),0,1)
def corn(H,W,seed):
    y,x=np.mgrid[0:H,0:W]; u=(x+.5)/W; v=((y+.5)/H-.5)*2; a=np.abs(v); vv=v+.004*ns(H,W,200,6,seed); p1=np.abs(((vv*17)%1)-.5)*2; p2=np.abs(((vv*85)%1)-.5)*2; m=np.exp(-(a/(.075*(1-u*.7)+.012))**4); g1=np.exp(-((1-p1)/.13)**2); g2=np.exp(-((1-p2)/.45)**2)
    cr=(np.abs(ns(H,W,1.2,9,seed+1))>2.4)*.5; h=-.5*g1-.22*g2+.8*np.exp(-(a/.09)**2)+.05*ns(H,W,60,2,seed+2)
    t=np.clip(.5+.20*ns(H,W,180,50,seed+3)+.12*ns(H,W,120,3,seed+4)+.04*ns(H,W,3,2,seed+5),0,1)[...,None]; C=np.array((.17,.33,.11))*(1-t)+np.array((.36,.53,.19))*t; C*=(1-.20*g1-.10*g2+.10*G(cr.astype(float),(1,1)))[...,None]; mm=(m*.80)[...,None]; C=C*(1-mm)+np.array((.68,.76,.46))*mm
    e=(ss(.94,1,a+.02*ns(H,W,90,8,seed+6))*.6)[...,None]; C=C*(1-e)+np.array((.62,.56,.24))*e; return C,h,np.clip(1-m*.8-.2*g1,0,1)
def pack(cells,W,H):
    C=np.zeros((H,W,3)); N=np.zeros((H,W,3)); N[...]=(.5,.5,.8)
    for (c,h,tr),(x,y),k in cells: s=c.shape; C[y:y+s[0],x:x+s[1]]=c; hh=G(h,1.0); gy,gx=np.gradient(hh); N[y:y+s[0],x:x+s[1]]=np.stack([np.clip(.5-gx*k,0,1),np.clip(.5-gy*k,0,1),tr],-1)
    return C,N
if __name__=='__main__':
    A=leaf(1024,7.5,.26,.55,2600,1,0,(.10,.24,.055),(.24,.43,.12),(.56,.66,.34)); B=leaf(1024,9,.30,.45,1700,2,0,(.12,.28,.075),(.29,.50,.15),(.60,.72,.38)); K=corn(512,2048,3)
    Z=np.zeros((512,2048,3))+.3; C,N=pack([(A,(0,0),3.),(B,(1024,0),4.),(K,(0,1024),3.),((Z,Z[...,0],Z[...,0]),(0,1536),1.)],2048,2048)
    sv=lambda f,I,q:cv2.imwrite('/home/claude/work/fe/'+f,(np.clip(I,0,1)[...,::-1]*255+.5).astype('uint8'),[1,q]); sv('lf_c.jpg',C[:1536],84); sv('lf_n.jpg',N[:1536],86)
    H,W=512,1024   # a stem: x along it (6 tiles), y round it; r tone, g relief, b little marks
    fib=ns(H,W,130,1.5,20)*.5+ns(H,W,260,4,21)*.6; tone=np.clip(.5+.13*fib+.10*ns(H,W,90,40,22)+.04*ns(H,W,1.2,1.2,23),0,1); mk=np.zeros((H,W)); r=np.random.default_rng(4)
    for _ in range(240): x,y,l=r.random()*W,r.random()*H,r.uniform(4,11); dx=(np.arange(W)[None]-x+W/2)%W-W/2; dy=(np.arange(H)[:,None]-y+H/2)%H-H/2; mk=np.maximum(mk,np.exp(-((dx/l)**2+(dy/1.6)**2)**2)*r.uniform(.4,1))
    sv('stem.jpg',np.stack([tone,np.clip(.5+.16*fib+.25*mk,0,1),mk],-1),88)
