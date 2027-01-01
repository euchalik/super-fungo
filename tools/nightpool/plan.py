"""NIGHT POOL, the plan (Dec 31, Eric: "New level. Nighttime pool and hottub in Palm Springs background. Let's do something fun and high quality. Fungo doesn't swim here." "This needs cool looking water").
His own yard, from 5 photos and 2 videos. Tiles: x along, u up (u=0 the deck, row GR), d away from us. 1 tile ~ 3 inches. python3 plan.py -> np/level.json"""
import numpy as np, json
W,H,GR=238,64,50
WL=-1.; SPA=6.            # the pool's water, the hot tub's
LAND=[(1,91,0),(92,95,7),(125,128,7),(187,194,-2),(195,196,-1),(197,W-1,0)]
CHAIR=(11,17,3); TABLE=(21,25,3); TAB2=(65,70,3); STEP=(88,91,4); TOWEL=(28,30,2); BENCH=(204,213,3)
RAMP=[3,4,4,5,6,6,7,8,9,9,9]      # under the cushion: what he walks on is the cloth itself (scene.py measures it)
def lounge(x0,flip): a=[3]*15+RAMP; return [(x0+i,t) for i,t in enumerate(a[::-1] if flip else a)]
L1=lounge(31,False)
UMB=[dict(x=60.6,d=2.2,hub=15.2,R=9.2),dict(x=74.4,d=2.2,hub=17.4,R=9.2)]
DROP=.20      # how steeply an open umbrella falls away
POOL=(133,187); SPAW=(96,125)
FLOATS=[dict(k='spa',n='bolster',x=100.2,hw=3.3,base=1.25,w=6),dict(k='spa',n='lime',x=119.,hw=3.4,base=.75,w=6),dict(k='pool',n='orange',x=137.4,hw=3.7,base=.85,w=-1),dict(k='pool',n='mat',x=148.,hw=5.6,base=.95,w=-1),dict(k='pool',n='flamingo',x=165.,hw=4.4,base=1.55,w=-1,x1=174.6),dict(k='pool',n='board',x=183.3,hw=2.5,base=.45,w=-1)]
BOUNCE=[dict(n='ball',x=156.9,u=-1,r=2.5),dict(n='jet',x=111.8,u=6,r=1.7),dict(n='bud',x=106.6,u=6,r=1.)]
LET={'1':(11.5,11.),'2':(62,18),'3':(112,19),'4':(158,11),'5':(208,7)}
ORB=[(6,1),(8,1),(14.5,6),(19,5),(23.5,5),(33,5.5),(38,5.5),(43,5.5),(49,8.5),(53,11.5),(67,15.5),(71,18),(78,18),(82,16),(67.5,5),(89.5,6),(93.5,9),(100,9.5),(106.5,13),(112,15),(119,9),(126.5,9),(130,6),(137,3),(145,3),(150,3),(156,7.5),(168,5),(172,5),(178,5),(183,3),(189,1),(192,1),(200,2),(206,5),(211,5),(221,2)]
P0=(4,0); GATE=(229,0)
def tops():
    T=np.full(W,-14.)
    for a,b,u in LAND: T[a:b+1]=u
    for a,b,u in (STEP,TOWEL,(129,130,4),(131,132,1),(86,87,2)): T[a:b+1]=u
    for x,t in L1: T[x]=t
    T[0]=T[W-1]=99; return T
def rows():
    T=tops(); g=[['.']*W for _ in range(H)]
    for c in range(W):
        for r in range(H):
            if GR-r<=T[c]: g[r][c]='#'
    for a,b,u in (CHAIR,TABLE,TAB2,BENCH):      # solid tops: he does not pass up through them
        for c in range(a,b+1): g[GR-u][c]='#'
    def put(ch,x,u): r,c=int(round(GR-u-1)),int(x); assert g[r][c]=='.',(ch,x,u,g[r][c]); g[r][c]=ch
    for x,u in ORB: put('o',x,u)
    for k,(x,u) in LET.items(): put(k,x,u)
    put('P',*P0); put('F',*GATE); return [''.join(q) for q in g]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---- the water's outline: an L; its front arm runs past the hot tub's tiled face
DB,DF,XL,XR=9.5,-26.,100.,197.
def inpool(x,d): x=np.asarray(x,float); d=np.asarray(d,float); return (x>XL)&(x<XR)&(d<DB)&((x>129.)|(d<-6.2))
LAMPS=[(150.,DB,-4.6),(181.,DB,-4.2),(108.,-6.2,-4.4)]      # under water, in the walls
if __name__=='__main__':
    R=rows(); json.dump(dict(rows=R,par=dict(W=W,H=H,GR=GR,wl=WL,spa=SPA,umb=UMB,drop=DROP,pool=POOL,spaw=SPAW,floats=FLOATS,bounce=BOUNCE,lamps=LAMPS,L1=[31,57])),open('/home/claude/work/np/level.json','w')); print('\n'.join(r for r in R[28:54]))
