"""Butterfly wings as light needs them, not as pictures: three kinds, fore and hind wing apart (so they hinge and lag on their own).
-> work/pr/wings.png, 2 x 3 cells (fore | hind) of 448 x 256. R how much pigment shows (scales, powder, the pale heart), G dark: veins, frayed margin, B pale windows, A wing. Cell covers body x ahead (v) 0..0.58 fore, .42..1 hind; out from the body u 0..1"""
import numpy as np,cv2; from scipy.interpolate import CubicSpline as CS
S=3; W,H=448*S,256*S; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); r=np.random.default_rng(5)
def poly(p): t=np.linspace(0,1,len(p)+1); return CS(t,np.array(p+p[:1]),bc_type='periodic')(np.linspace(0,1,500))
def nz(sx,sy,sd): q=cv2.GaussianBlur(np.random.default_rng(sd).normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy); return q/q.std()
FORE=[[(.005,.44),(.07,.27),(.30,.115),(.66,.03),(.90,.045),(.955,.13),(.90,.27),(.78,.40),(.60,.50),(.34,.545),(.10,.51)],[(.005,.44),(.06,.25),(.26,.085),(.60,.012),(.88,.03),(.975,.12),(.965,.25),(.86,.38),(.64,.50),(.34,.555),(.10,.51)],[(.005,.44),(.07,.28),(.32,.13),(.70,.045),(.945,.02),(.965,.07),(.86,.20),(.72,.34),(.56,.47),(.32,.535),(.10,.51)]]
HIND=[[(.005,.47),(.18,.455),(.48,.48),(.73,.56),(.80,.68),(.74,.82),(.58,.93),(.38,.945),(.20,.84),(.07,.64)],[(.005,.47),(.18,.455),(.52,.475),(.80,.55),(.885,.68),(.81,.83),(.62,.95),(.38,.965),(.19,.85),(.07,.64)],[(.005,.47),(.18,.455),(.46,.48),(.69,.55),(.73,.65),(.64,.75),(.585,.83),(.575,.93),(.545,.985),(.515,.94),(.495,.85),(.38,.82),(.20,.77),(.07,.62)]]
out=np.zeros((3*256,2*448,4),np.float32)
for k in range(3):
    for j,(sh,v0,v1) in enumerate(((FORE[k],0,.58),(HIND[k],.42,1.))):
        y,x=np.mgrid[0:H,0:W]; x=x/W; y=v0+(v1-v0)*y/H; p=poly(sh); px=np.c_[p[:,0]*W,(p[:,1]-v0)/(v1-v0)*H]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(px*16).astype(np.int32)],255,cv2.LINE_AA,4); D=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/W
        o=np.array([.015,.455 if j==0 else .49]); dx,dy=x-o[0],(y-o[1]); R=np.hypot(dx,dy); th=np.arctan2(dy,dx)
        # veins: two from the root round a long cell, branches from its end to the margin, each forking once
        V=np.zeros((H,W),np.float32); at=lambda q:np.round(np.c_[q[:,0]*W,(q[:,1]-v0)/(v1-v0)*H]*16).astype(np.int32)
        def line(pts,w): 
            global V; t=np.linspace(0,1,len(pts)); c=CS(t,np.array(pts))(np.linspace(0,1,60)); g=np.zeros((H,W),np.uint8)
            for a in range(0,58,2): cv2.polylines(g,[at(c[a:a+4])],False,255,max(1,int(round(w*S*(1-.55*a/60)))),cv2.LINE_AA,4)
            V=np.maximum(V,g/255.)
        E=p[np.linspace(70,400,11 if j==0 else 10).astype(int)]; ce=o+(E.mean(0)-o)*.52; n_=len(E)
        for i,e in enumerate(E):
            f=i/(n_-1); c0=ce+(E[int(round((n_-1)*(.2+.6*f)))]-ce)*.10+(e-ce)*.06; line([o,o+(c0-o)*.5+np.array([0,(f-.5)*.07]),c0,c0+(e-c0)*.5+np.array([.012,0]),e],2.3 if i in(0,n_-1) else 1.7)

        V=cv2.GaussianBlur(V,(0,0),.55*S)
        fray=nz(2.6*S,2.6*S,k*9+j)*.005+nz(.8*S,.8*S,k*9+j+40)*.0025; bw=[.030,.044,.027][k]*(1.15 if j==0 else 1.)*(1+.55*ss(.55,.95,x)*(j==0)); mar=ss(bw+.020,bw-.012,D+fray)*ss(.16,.42,R); mar=np.maximum(mar,.8*ss(.02,.0,D)*ss(.05,.2,R))
        # scales lie in fine rows across the wing; powder thickens near the body
        row=np.sin(R*900+6*nz(9*S,9*S,70+k)*.3)*.5; sc=nz(.55*S,.9*S,90+k+j)*.55+row*.35+nz(3*S,3*S,99+k)*.35; heart=np.exp(-((R-.30)/.26)**2); pig=.60+.34*heart-.16*ss(.45,.95,R)+.055*sc; pig-=.30*np.exp(-R/.075)
        pig+=.07*np.cos(th*34+R*9)*ss(.2,.5,R)      # a faint swell of light between the veins
        # pale windows in the margin, soft and uneven, one in each cell, and a few by the tip
        B=np.zeros((H,W),np.float32); q=np.random.default_rng(k*5+j)
        for i in range(n_-1):
            e=(E[i]+E[i+1])/2; d=(o-e)/np.linalg.norm(o-e); s_=e+d*(.62*[.034,.050,.030][k]*1.15); sz=q.uniform(.007,.012)*(1.3 if k==0 else .9); a=np.arctan2(d[1],d[0]); u=(x-s_[0])*np.cos(a)+(y-s_[1])*np.sin(a); w=-(x-s_[0])*np.sin(a)+(y-s_[1])*np.cos(a); B=np.maximum(B,ss(1.25,.55,np.hypot(u/(sz*.75),w/(sz*1.5))+.15*nz(1.2*S,1.2*S,7))*q.uniform(.45,.95))
        if k==1: B=np.maximum(B,.30*ss(.030,.0,np.abs(R-.60-.03*np.sin(th*9)))*(1-mar))
        dark=np.clip(np.maximum(mar*(.93+.05*sc),V*(.62+.3*mar)),0,1)*(1-.85*B); im=np.dstack([np.clip(pig,0,1),dark,B,m/255.]); im=cv2.resize(im,(448,256),interpolation=cv2.INTER_AREA); out[k*256:k*256+256,j*448:j*448+448]=im
u=np.clip(out*255,0,255).astype(np.uint8); cv2.imwrite('/home/claude/work/pr/wings.png',u[...,[2,1,0,3]])
