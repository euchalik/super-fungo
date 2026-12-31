"""surface close-ups, one tile of each stuff (numpy, wraps round): r,g = relief, b = tone -> /home/claude/work/fe/dt_<name>.webp"""
import numpy as np, cv2; from scipy.ndimage import gaussian_filter as G; from scipy.spatial import cKDTree
S=512; Y,X=np.mgrid[0:S,0:S]; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ns(sx,sy,sd): r=np.random.default_rng(sd); n=G(r.standard_normal((S,S)),(sy,sx),mode='wrap'); return n/n.std()
def cells(n,sd,jx=0.,sx=1.,sy=1.,k=2): r=np.random.default_rng(sd); p=r.random((n,2)); t=cKDTree(np.concatenate([(p+[i,j])*[sx,sy] for i in(-1,0,1) for j in(-1,0,1)])); q=np.stack([(X/S+jx*ns(20,20,sd+1))*sx,(Y/S+jx*ns(20,20,sd+2))*sy],-1); D,I=t.query(q.reshape(-1,2),k); return D.reshape(S,S,k)*np.sqrt(n),(I[:,0]%n).reshape(S,S)
def out(nm,h,tone,k): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5; cv2.imwrite('/home/claude/work/fe/dt_%s.png'%nm,(np.clip(np.stack([tone,.5-gy*k,.5-gx*k],-1),0,1)*255+.5).astype('uint8'))
# timber: rings pulled long, pores as short dark dashes (grain runs up the picture)
w=X/S*9+.55*ns(60,220,1)+.18*ns(18,160,2); rg=(w%1); rg=rg**2.2; f=ns(1.0,42,3); po=(ns(.9,9,4)>1.75).astype(float); po=G(po,(1.2,.5),mode='wrap'); out('wood',.35*G(rg,1,mode='wrap')+.10*f-1.2*po,np.clip(.66-.34*rg+.07*f-.55*po+.07*ns(90,200,5),0,1),1.5)
# crust: blistered bake, fine cracks, a dusting
D,I=cells(900,10,.012); b=np.clip(1-D[...,0]*1.0,0,1)**1.5; c2,_=cells(60,11,.03); cr=np.exp(-((c2[...,1]-c2[...,0])/.05)**2)*(ns(30,30,12)>.4); cr=G(cr,.7,mode='wrap'); n=ns(3,3,13); out('crust',.8*b*(ns(14,14,14)>0)*.5+.30*n+.16*ns(1.2,1.2,15)-1.3*cr,np.clip(.55+.13*ns(26,26,16)+.09*n+.06*ns(1.1,1.1,17)-.35*cr,0,1),1.1)
# skin: tight pores, puckers, blisters
D,I=cells(1500,20,.008); pore=np.exp(-(D[...,0]/.26)**2); wr=np.abs(ns(7,3,21)); bl,_=cells(110,22,.02); bb=ss(.36,.10,bl[...,0])*(ns(40,40,23)>.3); out('skin',-.9*pore-.45*np.exp(-(wr/.16)**2)+1.6*bb+.25*ns(5,5,24),np.clip(.56-.16*pore+.10*ns(16,16,25)-.12*np.exp(-(wr/.16)**2)-.20*bb+.05*ns(2,2,26),0,1),.9)
# peel: oil cells
D,I=cells(1300,30,.004); d=np.exp(-(D[...,0]/.34)**2); out('peel',-1.5*G(d,1,mode='wrap')+.4*ns(30,30,31),np.clip(.58-.13*d+.06*ns(40,40,32),0,1),1.1)
# pumpkin: rubbed skin, small scars, lengthwise streaks
sc,_=cells(70,40,.03); s1=ss(.16,.05,sc[...,0])*(ns(30,30,41)>.7); out('rind',.35*ns(2.5,5,42)+.30*ns(14,40,43)+1.2*s1,np.clip(.55+.09*ns(5,38,44)+.07*ns(2,3,45)+.20*s1+.05*ns(30,60,46),0,1),.8)
# glaze: pooled, pinholed, iron specks
sp,_=cells(260,50,0); r=np.random.default_rng(51).random(260); D,I=cells(260,50,0); iron=ss(.13,.05,D[...,0])*(r[I]>.55); out('glaze',.9*ns(26,26,52)+.12*ns(5,5,53)-.6*iron,np.clip(.60-.42*iron+.05*ns(34,34,54),0,1),.35)
# linen: over and under, thick and thin
u,v=X/S*64*np.pi,Y/S*64*np.pi; a=np.sin(u/1)*np.sin(v/1); th=.5+.12*ns(1.2,60,60)+.12*ns(60,1.2,61); wv=np.where(np.sin(u)*np.sin(v)>0,np.abs(np.sin(u)),np.abs(np.sin(v)))**.6; out('weave',1.1*G(wv,.6,mode='wrap')+.2*ns(40,40,62),np.clip(.30+.36*wv+(th-.5)*.8,0,1),1.1)
# crumb: torn open, holes in holes
D,I=cells(420,70,.01); D2,_=cells(2400,71,.006); h=-1.3*ss(.40,.16,D[...,0])-.7*ss(.42,.2,D2[...,0]); out('crumb',h*2+.4*ns(4,4,72),np.clip(.66+.24*h+.07*ns(10,10,73),0,1),.9)
# mash: soft lumps, fork drags
out('mash',1.2*ns(9,9,80)+.5*ns(3.2,3.2,81)+.5*np.abs(ns(20,5,82)),np.clip(.56+.10*ns(9,9,80)+.05*ns(3,3,83),0,1),.75)
# brushed: hairlines level across
out('brush',.35*ns(80,.8,90)+.15*ns(30,.6,91),np.clip(.55+.10*ns(110,.8,92)+.05*ns(40,1.4,93),0,1),.8)
# leaf tissue
D,_=cells(500,95,.01); e=np.exp(-((D[...,1]-D[...,0])/.10)**2); out('tissue',-.9*G(e,.8,mode='wrap')+.4*ns(8,8,96),np.clip(.52+.14*e+.08*ns(14,14,97),0,1),1.)
# meat: long fibers
out('fiber',.5*ns(1.6,30,100)+.35*ns(4,60,101),np.clip(.56+.11*ns(1.8,34,102)+.08*ns(10,40,103),0,1),.9)
