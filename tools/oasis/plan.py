"""PALM OASIS, the plan (Dec 31, Eric: "New level. Palm oasis. Desert dusty Rocky Mountain cactus to large palm grove around a beautiful clear to the bottom stream water. Rocks to jump between, water, etc. add all the normal crew").
Tiles: x along, u up (u=0 is the lower stream's surface, row GR), d away from us. Everything else (rows, land, models, water, swimming) reads its numbers from here. python3 plan.py -> po/level.json"""
import numpy as np, json
W,H,GR=190,60,52
# ---- what he stands on: (first column, last column, top)
LAND=[(1,23,7),(24,43,7),(44,57,6),(58,61,4),(62,65,2),(66,83,1),(84,85,0),(152,W-1,5)]
BED=[(86,89,-1),(90,91,-3),(92,117,-4),(118,120,-3),(121,129,3),(130,131,2),(132,142,2),(143,149,3),(150,151,4)]
BOULD=[(14,17,9),(94,96,2),(100,101,1),(105,109,2),(114,115,1),(118,120,3),(121,123,5),(126,127,5),(132,134,5),(139,140,6),(145,146,5),(160,163,7)]      # round stones
SLAB=[(24,27,9),(28,32,11),(33,39,13),(40,43,10),(44,48,8),(58,61,4),(62,65,2)]      # the split, tilted red rock

BOULD.insert(1,(88,90,1))
LOG=[(71,77,3),(170,176,7)]      # a palm lying where it fell
LEAF=dict(a1=(110,114,5,1),a2=(103,107,8,-1),a3=(96,100,10,-1),b1=(138,142,15,-1),b2=(131,135,17,-1),b3=(124,128,15,-1),b4=(116,120,13,-1),c1=(149,153,14,1),c2=(156,160,12,1))      # fan leaves he can stand on: columns, top, which way they point
VINE=(146,7,16)      # the climb up the shaggy palm: column, from, to
FALL=121.; UP=4.
LET={'1':(36,15.),'2':(112,-3),'3':(97,12),'4':(118,15),'5':(173,9)}
ORB=[(6,8),(8,8),(15.5,11),(21,8),(26,11),(30,13),(35,14),(37.5,14),(46,10),(51,7),(54,7),(63.5,4),(69,2),(74,5),(80,2),(89,3),(92,3),(95,4),(98,4),(98.5,-2),(103,-3),(107,4),(112,7),(105,10),(114.5,3),(119,6),(122,7),(130,6),(136,3),(137,3),(133,7),(139.5,8),(147,9),(147,12),(133,19),(126,17),(151,16),(158,14),(157,6),(161.5,9),(167,6),(179,6)]
P0=(4,7); GATE=(183,5)
def tops():
    T=np.full(W,-6.)
    for L in (LAND,BED):
        for a,b,u in L: T[a:b+1]=u
    for a,b,u in BOULD+SLAB+LOG: T[a:b+1]=np.maximum(T[a:b+1],u)
    T[0]=T[W-1]=99; return T
def wl(x): return np.where(np.asarray(x,float)<FALL,0.,UP)
def rows():
    T=tops(); g=[['.']*W for _ in range(H)]
    for c in range(W):
        for r in range(H):
            u=GR-r      # this tile's top
            if u<=T[c]: g[r][c]='#'
            elif u<=(0 if c<FALL else UP) and (86<=c<=151 or 84<=c<=85): g[r][c]='~'
    for a,b,u,_ in LEAF.values():
        for c in range(a,b+1): g[GR-u][c]='='
    c,a,b=VINE
    for u in range(a+1,b+1): g[GR-u][c]='|'
    def put(ch,x,u): r,c=int(round(GR-u)),int(x); assert g[r][c] in '.~',(ch,x,u,g[r][c]); g[r][c]=ch
    # (a thing "at u" stands in the tile whose foot is u)
    for x,u in ORB: put('o',x,u+1)
    for k,(x,u) in LET.items(): put(k,x,int(u)+1)
    put('P',P0[0],P0[1]+1); put('F',GATE[0],GATE[1]+1); return [''.join(q) for q in g]
# ---------------------------------------------------------------- the land's shape, everywhere
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
KX=[(-60,9),(0,7),(23.5,7),(30,6.4),(43,6.2),(57.4,6),(58.6,3.7),(61.4,3.3),(62.6,1.7),(65.4,1.25),(67,1),(118,1),(124,5),(190,5),(260,5.5)]
def bank(x): return np.interp(x,[k[0] for k in KX],[k[1] for k in KX])
BX=[(84,.05),(85.6,-.15),(86.8,-1.),(89.5,-1.1),(91.8,-3.1),(94,-4),(117,-4),(119.6,-3.2),(121.6,3.),(129.4,3.),(131.4,2.4),(132.6,1.9),(142.,1.9),(143.6,3.),(149,3.05),(151.4,3.9),(153,4.6)]
def bed(x): return np.interp(x,[k[0] for k in BX],[k[1] for k in BX])
shelf_=lambda x:ss(109.6,111.4,x)*(1-ss(120.8,122.6,x))      # where the upper water comes round behind and falls toward us
def level(x,d): x=np.asarray(x,float); return np.where((x>=FALL)|((x>110)&(np.asarray(d)>6.3)),UP,0.)
def inside(x,d):      # how far in from the shore (tiles; below 0 on land)
    x=np.asarray(x,float); d=np.asarray(d,float); wob=.55*np.sin(d*.9+x*.23)+.35*np.sin(d*1.9-x*.4)
    xl=np.where(d>0,84+.9*d+.035*d*d,84+1.25*d*ss(.3,3.,-d))+wob*ss(.8,3,abs(d)); xr=np.where(d>0,152.+1.5*np.maximum(0,d-1.5),152+.75*d*ss(.3,3.,-d))+wob*ss(.8,3,abs(d))
    db=8.2+1.3*np.sin(x*.13)+.8*np.sin(x*.37+1)+np.clip((x-140)*.55,0,9); db=db*(1-shelf_(x))+5.6*shelf_(x); up_=np.minimum(np.minimum(d-6.2,11.2-d),np.minimum(x-110.6,124-x)*.9); back_=lambda s:np.where(x<124,np.maximum(s,up_),s); near=np.where(x>121.4,d+4.9+.6*np.sin(x*.31)+.4*np.sin(x*.83),99); return back_(np.minimum(np.minimum(np.minimum((x-xl)*.86,(xr-x)*.86),db-d),near))
def land(x,d):
    x=np.asarray(x,float); d=np.asarray(d,float); a=np.abs(d); q=ss(1.4,5.5,a); b0=np.interp(x,[-60,0,30,50,70,118,124,190,260],[9,7,6.5,6.0,1.1,1,5,5,5.5]); w0=ss(1.8,4.5,a); b=bank(x)*(1-w0)+b0*w0; bump=(.30+.28*np.sin(x*.13+d*.21)+.18*np.sin(x*.31-d*.17)+.09*np.sin(x*.7+d*.5)); g=ss(60,74,x)      # g: 1 in the grove
    back=np.clip(d-5,0,60); hill=(1-ss(38,66,x))*(back*.20+2.2*ss(8,30,d)*(1+np.sin(x*.11+d*.06)))      # the mountain's foot behind the trail
    front=np.where(d<0,-(1-g)*np.clip(-d-3,0,20)*.10-ss(116,122,x)*np.clip(-d-5.2,0,20)*.40,0)
    t=b+q*bump*np.where(d<0,.55,1)*(1-.35*g)+hill*np.clip(1-(d-60)/60,0,1)+front; s=inside(x,d); z=bed(np.clip(x+np.where(d<-1.5,0,0),84.2,152)); z=z+np.where(a>1.5,(.30*np.sin(x*.9+d*.7)+.22*np.sin(x*.41-d*1.3))*ss(1.5,3,a),0); lv=level(x,d); z=np.where(d>4,np.minimum(z+ss(4,8,d)*(lv-1.-z),np.maximum(z,lv-.7)),z); z=np.where((x<86)&(d<-1.5),np.minimum(-1.1,z),z)
    k=ss(-.5,2.6,s); edge=np.minimum(t,lv+.55+(t-lv)*ss(.0,2.6,-s)*1.) if False else t; h=edge+(z-edge)*k; n=shelf_(x)*(d>3.6); prof=np.interp(d,[3.6,4.6,5.7,6.5,10.2,11.6,14],[-3.,-2.8,-1.2,3.05,3.0,4.7,5.2]); h=h*(1-n)+n*np.where(d<4.6,np.minimum(h,prof+.4),prof+.18*np.sin(x*1.3+d)); f=ss(150,196,d); return h*(1-f)+f*np.minimum(h,1)
def meta():
    T=tops(); return dict(W=W,H=H,GR=GR,fall=FALL,up=UP,leaves={k:dict(c0=v[0],c1=v[1],row=GR-v[2],dir=v[3]) for k,v in LEAF.items()},vine=[VINE[0],GR-VINE[2],GR-VINE[1]],tops=[int(t) if t<90 else 60 for t in T],pools=[[86,120,0],[121,151,4]])
if __name__=='__main__':
    R=rows(); json.dump(dict(rows=R,par=meta()),open('/home/claude/work/po/level.json','w')); print('\n'.join(r for r in R[30:]))
