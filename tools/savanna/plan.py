"""SAVANNA, the plan (Jan 1 2027, Eric: "take the general idea and run with it", "Previous concept was shit so improve the quality", "No ant piles", "Grassy African safari and animals").
The animals are the level: run under the lion, ride the lion, cross the river over the zebras' backs against the herd, climb the elephant's trunk and walk his back to the portal.
Tiles: x along, u up (u=0 is row GR), d away from us. S tiles to a meter of animal. python3 plan.py -> sv/level.json"""
import numpy as np, json
W,H,GR,S=350,52,42,6.2
LAND=[(1,30,4),(31,80,4),(81,182,4),(183,184,4),(266,W-1,4)]
BED=[(185,187,-1),(188,258,-3),(259,260,-3),(261,262,-2),(263,263,0),(264,264,1),(265,265,2)]; WL=2.
BOULD=[(13,16,6),(17,21,8),(84,87,7),(88,92,9),(182,187,5),(270,273,6),(315,320,12),(319,324,15),(323,341,18)]
LOG=[(25,31,6)]
THORN=[(121,125),(136,141),(152,155)]      # cut thorn branches lying on the trail
LIONA=(42,71); LIONB=(101,154); HERD=(198,250); ELE=298.95
TRUNK=(287,4,23)
GATE=(335,18); P0=(4,4)
LET={'1':(19,11),'2':(57,8),'3':(133,15),'4':(224,10),'5':(303,29)}
ORB=[(7,5),(9,5),(11,6.5),(14.5,8),(19,10),(23,9),(28,8),(34,5),(38,5),(44,5),(50,5),(54,5),(61,5),(66,5),(74,5),(79,5),(86,9),(90,11),(96,12.4),(108,13),(114,13),(120,13),(127,13),(139,13),(146,13),(153,13),(160,13),(172,5),(181,7),(190,9),(197,9),(206,10),(215,9),(233,10),(242,9),(252,9),(260,9),(271.5,8),(276,5),(280,5),(287.5,8),(287.5,11),(287.5,14),(287.5,17),(287.5,20),(292,27),(297,28),(309,27),(314,26),(321,18),(329,20)]
def tops():
    T=np.full(W,-6.)
    for L in (LAND,BED):
        for a,b,u in L: T[a:b+1]=u
    for a,b,u in BOULD+LOG: T[a:b+1]=np.maximum(T[a:b+1],u)
    T[0]=T[W-1]=99; return T
def rows():
    T=tops(); g=[['.']*W for _ in range(H)]
    for c in range(W):
        for r in range(H):
            u=GR-r
            if u<=T[c]: g[r][c]='#'
            elif u<=WL and 183<=c<=267: g[r][c]='~'
    c,a,b=TRUNK
    for u in range(a+1,b+1): g[GR-u][c]='|'
    def put(ch,x,u):
        r,c=int(round(GR-u)),int(x)
        if g[r][c]=='|': c-=1
        assert g[r][c] in '.~',(ch,x,u,g[r][c]); g[r][c]=ch
    for x,u in ORB: put('o',x,u+1)
    for k,(x,u) in LET.items(): put(k,x,int(u)+1)
    put('P',P0[0],P0[1]+1); put('F',GATE[0],GATE[1]+1); return [''.join(q) for q in g]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def inside(x,d):      # how far in from the shore (below 0 on land); far off the river swings away to the right
    x=np.asarray(x,float); d=np.asarray(d,float); w=.8*np.sin(d*.31+1)+.5*np.sin(d*.83+x*.1); a=ss(1.,5.,abs(d)); bend=.026*np.maximum(0,d-16)**2; xl=184.2+a*w+.24*d*ss(2,9,abs(d))-3.5*ss(10,40,d)+bend; xr=266.8+a*w+.28*d*ss(2,9,abs(d))-20*ss(10,46,d)+bend; return np.minimum(x-xl,xr-x)
KX_=[(183,0.),(185,-1),(188,-3),(193,-4),(258,-4),(262.6,-3),(265.6,-1),(267,0)]
def bed(s): return np.interp(s,[-2,0,1.,3.6,7.5,40],[3.4,2.2,1.,-1.,-3.,-3.])
BK=[(256,-3.),(258.5,-2.9),(260.5,-1.9),(262.5,-.2),(264,1.6),(265.3,3.3),(266.2,3.98),(268,4.)]      # the bank he wades up: one smooth slope, the same for his feet and for the eye
def bank_u(x): return np.interp(x,[k[0] for k in BK],[k[1] for k in BK])
def land(x,d):
    x=np.asarray(x,float); d=np.asarray(d,float); a=np.abs(d); q=ss(1.6,6.,a); bump=.42*np.sin(x*.11+d*.19)+.25*np.sin(x*.27-d*.16)+.12*np.sin(x*.61+d*.5)
    t=4+q*(bump+.28)*np.where(d<0,.5,1)+np.clip(d-10,0,90)*.022*(1+.5*np.sin(x*.03))-ss(3.5,9,-d)*.9; s=inside(x,d); h=np.where(s>-3,np.minimum(t,bed(s)+(.35*np.sin(x*.5+d*.7)+.2*np.sin(x*1.1-d))*ss(1,4,s)*ss(1.5,3,a)),t); w=1-ss(1.9,4.2,a); xl=np.where((x>=255)&(x<272),bank_u(x),h); xl=np.where((x>=268)&(x<284),4.,xl); xl=np.where((x>172)&(x<188.5),np.where(x<187.4,3.9,h),xl); return h*(1-w)+xl*w
def meta():
    gx,gd=np.meshgrid(np.arange(120,340,2.),np.arange(0,36,2.),indexing='ij'); hg=np.round(land(gx,gd)*10).astype(int)
    return dict(hg=dict(x0=120,d0=0,s=2,nx=110,nd=18,h=hg.ravel().tolist()),W=W,H=H,GR=GR,S=S,wl=WL,thorn=THORN,lionA=LIONA,lionB=LIONB,herd=HERD,ele=ELE,trunk=[TRUNK[0],GR-TRUNK[2],GR-TRUNK[1]],bank=BK,pool=[183,265],tops=[int(t) if t<90 else 60 for t in tops()])
if __name__=='__main__':
    R=rows(); json.dump(dict(rows=R,par=meta()),open('/home/claude/work/sav/level.json','w')); print(len(R),len(R[0]),sum(r.count('o') for r in R))
