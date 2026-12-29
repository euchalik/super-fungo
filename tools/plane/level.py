# writes the Airplane level's map (rows of characters) and its numbers for the game: /home/claude/work/pl/level.json
import json,math,sys
sys.path.insert(0,'/home/claude/super-fungo/tools/plane'); from spec import *
G=[['.']*W for _ in range(H)]
def put(x,z,ch):                 # the tile whose bottom is at height z
    r=GR-1-int(z); c=int(x)
    if 0<=r<H and 0<=c<W: G[r][c]=ch
def rect(x0,x1,z0,z1,ch='#'):    # columns x0..x1-1, heights z0..z1-1
    for x in range(int(x0),int(x1)):
        for z in range(int(z0),int(z1)): put(x,z,ch)
def orb(x,z):
    r=GR-1-int(z); c=int(x)
    if 0<=r<H and 0<=c<W and G[r][c]=='.': G[r][c]='o'
for r in range(GR,H):
    for c in range(0,WR+6): G[r][c]='#'
rect(0,WL,0,52); rect(WR,WR+4,0,52)
for b in B:
    rect(b,b+BW,9,CUSH)
    for k in range(4): rect(b+P*k,b+P*k+2,CUSH,ARM)
for x in BELTS:
    for z in range(1,ARM): put(x,z,'|')
for z in range(1,CUSH-1): put(BELT0,z,'|')
put(BELT0,CUSH-1,'=')
for i,x0 in enumerate(SEATS):
    rect(x0+1,x0+P+(1 if i%3<2 else 0),TOP-1,TOP,'=')      # on to the next seat of the block
    if i in VINES:
        c=int(sc(i))
        for cc in range(c-VWIDE.get(i,0),c+VWIDE.get(i,0)+1):
            for z in range(CUSH+(3 if i in STEP and STEP[i] in ('pack','books') and x0+4<=cc<x0+11 else 1 if i in VWIDE else 0),TOP-1): put(cc,z,'|')
    if i in STEP:
        t=dict(duffel=(4,11,3),bottle=(4,10,2),pillow=(5,11,3),books=(4,11,3),laptop=(4,12,1),pack=(4,11,3))[STEP[i]]; rect(x0+t[0],x0+t[1],CUSH,CUSH+t[2])
rect(CASE[0],CASE[1],0,CASE[2]); rect(CART[0],CART[1],0,CART[2])
rect(WL,WR,47,48)                        # (v1251) the roof, all the way across: his lasso holds anywhere on it
for a_,b_ in BINS: rect(a_,b_,ZB-1,ZB)
rect(130,WR,ZB-1,47)                     # the shut bin by the window
for a_,b_,h_ in THINGS: rect(a_,b_,ZB,ZB+h_)
for c in range(TOWEL[0],TOWEL[1]):
    for z in range(TOWEL[2],46): put(c,z,'|')
for a_,b_,z_,_y in PERCH: rect(a_,b_,z_-1,z_,'=')
rect(int(CUP[0])-1,int(CUP[0])+2,CUSH,CUSH+CUP[2])       # the trampoline cup
rect(B[1]+4,B[1]+10,0,3)                 # a backpack on the floor under seat 3
rect(B[2]+18,B[2]+24,0,2)                # a bottle lying under seat 7
put(4,1,'P')
for i,x0 in enumerate(SEATS):
    for k in (4,8,12): orb(x0+k,1 if i not in (3,7) else 4)
    for k in (4,7,10): orb(x0+k,CUSH+(1 if i not in STEP else 4))
    for k in (4,8,12): orb(x0+k,TOP+(1 if k!=12 else 2))
for x in (51,53,55): orb(x,CASE[2]+1)
for x in (108,111,114): orb(x,CART[2]+1)
for z in (18,20,22,24,26): orb(int(CUP[0])+(z-16)//5,z)         # up from the cup to the portal
FT=[[sc(i)+(3.0 if j%2==0 else -1.2), 1 if j%2==0 else -1] for j,i in enumerate(FEET)]      # the foot that kicks and steps, and which way its pair lies
for (fx,sd) in FT:      # the other shoe of each pair rests in his way: the orbs there float over it
    for c in range(int(fx-4.2*sd-2.4),int(fx-4.2*sd+2.5)):
        if G[H-1-(H-GR)-1][c]=='o': G[H-1-(H-GR)-1][c]='.'; orb(c,4)
for r in range(GR-9,GR):      # (v1252) Monica's floor is kept clear
    for c in range(146,WR):
        if G[r][c]=='o': G[r][c]='.'
SHOE=[]                 # the six shoes' tops: height at 0, .5 .. 3.5 behind the toe, across -1.6 .. 1.6
import numpy as np
FP={p['name']:p for p in np.load('/home/claude/work/legs/feet.npy',allow_pickle=True)}
for k in ('boot','chukka','canvas','combat','oxford','bare'):
    q=FP[k+('-leg' if k=='bare' else '-shoe')]['pos']; T=FP[k+('-leg' if k=='bare' else '-shoe')]['idx']; w=np.random.default_rng(1).dirichlet((1,1,1),12); q=np.concatenate([q]+[(q[T]*a[None,:,None]).sum(1) for a in w]); t=[]
    for s_ in np.arange(0,3.51,.5):
        r=[]
        for x_ in np.arange(-1.6,2.41,.2): m=(np.abs(-q[:,2]-s_)<.3)&(np.abs(q[:,0]-x_)<.14); r.append(round(float(q[m,1].max()),2) if m.any() else 0)
        t.append(r)
    SHOE.append(t); print(k,[max(r) for r in t],'edges at 2.5:',t[5][:4],t[5][-4:])
for (x,z) in ((11,43),(14,43),(19,40),(24,43),(39,42),(43,40),(48,40),(52,42),(61,40),(66,40),(71,40),(77,41),(87,43),(91,43),(96,40),(110,41),(114,39),(118,38)): orb(x,z)      # in the bins and across the aisles between them
put(4,ZB+1,'1'); put(53,CASE[2]+3,'2'); put(int(sc(4)),5,'3'); put(112,CART[2]+3,'4')
# ---- the wing
arr=WARR[0]
for x in range(WTE,WTE+WCH):
    t=wing_top(x+.5); b=wing_bot(x+.5)
    for z in range(int(math.floor(b)),int(round(t))): put(x,z,'#')
for (xr,xh,lift) in SPOIL:
    for x in range(xr,xh):
        k=1-(x+.5-xr)/(xh-xr); top=wing_top(x+.5)+lift*k
        for z in range(int(round(wing_top(x+.5))),int(round(top))): put(x,z,'#')
for x in range(NAC['x0'],NAC['x1']):
    t=nac_top(x+.5)
    for z in range(int(t)-6,int(round(t))): put(x,z,'#')
for x in range(WTE+WCH-2,PYL[1]):   # the pylon's nose: a slope from the leading edge down to the engine
    k=(x+.5-(WTE+WCH-2))/(PYL[1]-(WTE+WCH-2)); top=wing_top(WTE+WCH-2.5)*(1-k)+nac_top(PYL[1]+.5)*k
    for z in range(int(nac_top(x+.5) or 0),int(round(top))): put(x,z,'#')
for x in range(arr-18,arr-4,4): orb(x,int(round(wing_top(x+.5)))+1)
for x in range(arr+6,WTE+WCH-4,5):
    hop=3 if (x//5)%3==0 else 1; orb(x,int(round(wing_top(x+.5)))+hop)
for x in range(PYL[1]+2,GATE-2,3): orb(x,int(round(nac_top(x+.5)))+1)
put(WTE+4,int(round(wing_top(WTE+4.5)))+2,'5')
put(GATE,int(round(nac_top(GATE+.5)))+1,'F')
rows=[''.join(r) for r in G]
par=dict(GR=GR,P=P,B=B,BW=BW,seats=SEATS,sc=[sc(i) for i in range(9)],cush=CUSH,belts=BELTS,arm=ARM,top=TOP,wl=WL,wr=WR,vines={str(k):v for k,v in VINES.items()},fab=[[int(sc(i))-w,int(sc(i))+w+1] for i,w in VWIDE.items()]+[[TOWEL[0],TOWEL[1]]],tow=list(TOWEL),zb=ZB,px=PX,bins=[list(q) for q in BINS],belt0=BELT0,feet=FT,shoe=SHOE,case=CASE,cart=CART,port=list(PORT),cup=list(CUP),beltorbs=[[b+.5,z] for b in BELTS for z in (13.4,9.8,6.2)],perch=[list(q) for q in PERCH],arr=[arr,wing_top(arr+.5)],split=188,winy=WINY,winp=WINP,winz=WINZ,
  wte=WTE,wch=WCH,spoil=SPOIL,nac=NAC,gate=GATE,
  wtop=[round(wing_top(x+.5),3) for x in range(WTE,WTE+WCH)])
json.dump(dict(rows=rows,par=par),open('/home/claude/work/pl/level.json','w'))
print('orbs',sum(r.count('o') for r in rows),'size',W,H)
if 'show' in sys.argv:
    for r in rows[14:]: print(r[:165])
