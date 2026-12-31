"""Eric's Dino Nuggets box, a heavier carton: soft corners, board you can see the thickness of, a torn seam round the top."""
import numpy as np
from meshlib import *
import packs as K, produce as PR
def box(W,H,D):
    hw,hd=W/2,D/2; f,s=K.ART['dino']; top=K.rc('D',1024,1024,1024,1024); c=K.carton(W,H,D,f,s,s,1,.16)['D_paint']; keep=c.V[c.F].mean(1)[:,2]<H-.17; body=Part(c.V,c.F[keep],c.C,c.A,c.UV); ins=[]
    kr=lambda p,t=1.: (lambda q:(q.C.__setitem__(slice(None),t),q)[1])(PR.put(p,'kraft',np.clip((p.V[:,0]+hw)/W,0,1),np.clip(p.V[:,2]/H,0,1)))
    n=9
    for (a,b,flip) in (((-hw+.13,-hd+.13),(hw-.13,-hd+.13),1),((-hw+.13,hd-.13),(hw-.13,hd-.13),0),((-hw+.13,-hd+.13),(-hw+.13,hd-.13),0),((hw-.13,-hd+.13),(hw-.13,hd-.13),1)):
        p=sheet(lambda u,v,a=a,b=b:np.stack([a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,.1+(H-.12)*v],-1),n,n,double=True); q=kr(p,.95); q.C*=(.25+.75*np.clip(q.V[:,2]/H,0,1)**1.5)[:,None]; ins.append(q)
    fl=sheet(lambda u,v:np.stack([-hw+W*u,-hd+D*v,.12+0*u],-1),5,4); ins.append(kr(fl,.25))
    r=rng(5)
    for (a,b) in (((-hw,-hd),(hw,-hd)),((-hw,hd),(hw,hd)),((-hw,-hd),(-hw,hd)),((hw,-hd),(hw,hd))):      # the raw edge
        L=np.hypot(b[0]-a[0],b[1]-a[1]); m=int(L/.22); t=np.linspace(0,1,m); z=H-.10+.05*smooth_noise(np.c_[t*L*3,t*0,t*0],3)+.03*r.normal(size=m); ins.append(kr(tube(np.c_[a[0]*.985+(b[0]-a[0])*.985*t,a[1]*.97+(b[1]-a[1])*.97*t,z],.085,6),1.25))
    o={'body':{'D_paint':body},'inside':{'F_matte':join(ins)}}; th=.13
    def flap(x0,x1,d0,d1,u,c):
        nx,ny=11,5; bow=lambda a,b:.05*np.sin(a*np.pi)*np.sin(b*np.pi); T=sheet(lambda a,b:np.stack([x0+(x1-x0)*a,d0+(d1-d0)*b,u+th+bow(a,b)],-1),nx,ny); T.UV=K.uv(top,c[0]+(c[2]-c[0])*T.u,c[1]+(c[3]-c[1])*T.v)
        B=sheet(lambda a,b:np.stack([x0+(x1-x0)*a,d0+(d1-d0)*b,u+bow(a,b)*.8],-1),nx,ny); B.F=B.F[:,::-1]; e=[kr(B,1.1)]
        for (p,q) in (((x0,d0),(x1,d0)),((x1,d0),(x1,d1)),((x1,d1),(x0,d1)),((x0,d1),(x0,d0))): e.append(kr(sheet(lambda a,b,p=p,q=q:np.stack([p[0]+(q[0]-p[0])*a,p[1]+(q[1]-p[1])*a,u+th*b],-1),6,2,double=True),1.25))
        return {'D_paint':T,'F_matte':join(e)}
    o['flapL']=flap(-hw+.04,-hw+hd*.9,-hd+.08,hd-.08,H-.02,(0,0,.18,1)); o['flapR']=flap(hw-hd*.9,hw-.04,-hd+.08,hd-.08,H-.02,(.82,0,1,1)); o['flapF']=flap(-hw,hw,-hd,-.02,H+th-.01,(0,0,1,.5)); o['flapB']=flap(-hw,hw,.02,hd,H+th-.01,(0,.5,1,1)); return o
