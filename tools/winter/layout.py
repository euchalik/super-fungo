#!/usr/bin/env python3
"""(v793, Eric: "New level. I want a side scrolling ground and winter wonderland. Pine trees. Blue glow. Some glistening ice.
Snow piles. Snow falling on and off. Surprise me. Some large pines some babies. Snowing.") SNOWFALL: the level's layout.
One list of things, written out twice: as the game's tile rows + WN_PARAMS (out/level_snow.js) and as layout.json for the
Blender builders, so what is drawn is what he walks on.
The ground is ONE SMOOTH LINE of snow (prof: its height every quarter tile), not a stack of tiles: he walks straight up the
drifts and down the banks. Tiles are only the things that stand on it: fence rails, boughs, boulders ('=': one-way ledges).
Columns left to right, rows top to bottom (a row is a tile); G is the row of the snow where its height is 0.
He jumps 4 tiles high and about 5.6 far."""
import json, os, math, random
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','out')
W,H,G=300,52,40
Q=4                                                          # samples of the ground line per tile
# ---- the snow line: (x, height in tiles above G), eased from point to point ----
CP=[(0,3.2),(3,2.6),(6,0.5),(9,0.15),(12,0.0),(31,0.0),
    (34.5,0.9),(38.5,0.2),(43,1.6),(48,0.4),(53,2.1),(58,0.6),(61,0.3),
    (66,-2.0),(100,-2.0),(104.5,0.0),(110,0.0),(115.5,0.45),(121,0.0),(128,0.0),
    (150,9.0),(156,9.0),(184,0.4),(186.5,0.5),(189.6,1.5),
    (190.4,-3.6),(200.6,-3.6),(201.4,0.6),(206,0.3),(214,0.0),(228,0.3),(240,0.2),
    (251,0.8),(258,2.0),(272,2.0),(280,0.6),(289,0.9),(294,2.2),(297,3.4),(300,3.6)]
FLAT=[(12,31),(66,100),(150,189.5),(105,110),(258,272)]        # no ripple here (the yard under the fence, the ice, the hilltop, under the trees)
def ease(u): return u*u*(3-2*u)
def base(x):
    for (x0,h0),(x1,h1) in zip(CP,CP[1:]):
        if x<=x1:
            u=(x-x0)/max(1e-6,x1-x0); return h0+(h1-h0)*ease(max(0,min(1,u)))
    return CP[-1][1]
def ripple(x):
    k=1.0
    for a,b in FLAT+[(189.5,201.5)]:
        k=min(k, max(0.0, min(1.0, max(a-x, x-b)/2.5)))
    return k*(0.10*math.sin(x*0.83+1.3)+0.07*math.sin(x*1.71+0.4)+0.05*math.sin(x*0.37))
def gh(x): return base(x)+ripple(x)
PROF=[round(gh(i/Q),4) for i in range(W*Q+1)]
def grow(x): return G-gh(x)                                  # the row (fractional) of the snow at x
POND=dict(x0=66.0, x1=100.0, h=-2.0)
CREEK=dict(x0=190.4, x1=200.6, water=-1.25, bed=-3.6)
# ice floes on the creek: left end x, width, the row of their tops (they bob and sink a little under him)
FLOE=[dict(x=191.0,w=2.3), dict(x=194.2,w=2.2), dict(x=197.4,w=2.4)]
for F in FLOE: F['row']=G-(CREEK['water']+0.34)
# ---- the big pines: trunk (behind the path), boughs left and right of it as ledges ----
def boughs(tid, cx, half, span, rows, first='L'):
    out=[]; side=first
    for r in rows:
        if side=='L': c0,c1=int(math.floor(cx-half-span)), int(math.floor(cx-half))-1
        else: c0,c1=int(math.ceil(cx+half)), int(math.ceil(cx+half+span))-1
        out.append(dict(id='%s_%d'%(tid,len(out)), tree=tid, side=side, c0=c0, c1=c1, row=r)); side='R' if side=='L' else 'L'
    return out
TREES=[dict(id='p1', x=115.5, r=1.7, top=G-30, lean=0.03),
       dict(id='p2', x=228.0, r=1.45, top=G-24, lean=-0.04),
       dict(id='p3', x=265.0, r=2.4,  top=G-40, lean=0.02)]
BOUGH=boughs('p1',115.5,1.5,6,[37,34,31,28,25],'L')+boughs('p2',228.0,1.5,6,[36,33,30],'L')+boughs('p3',265.0,2.0,7,[35,32,29,26,23,20,17],'L')
# ---- the fence by the start: three posts, two rails (snow on them: the ledges), a string of big bulbs ----
FENCE=dict(posts=[14.5,22.5,30.5], c0=15, c1=29, rows=[G-3,G-6], d=0.0)
# ---- boulders frozen into the pond: 2 wide, tops 2 above the ice ----
ROCK=[dict(c=76,row=G+2-2,w=2), dict(c=88,row=G+2-2,w=2)]
# ---- baby pines (x, height in tiles, kind 0..2): he brushes one and it shakes its snow off and lights up ----
BABY=[(33.5,5.0,0),(40.2,3.4,1),(47.0,7.0,2),(55.3,4.2,1),(60.5,3.0,0),(106.5,4.0,1),
      (148.6,3.4,1),(162.0,4.6,0),(170.5,3.6,1),(178.2,5.4,2),
      (205.0,3.2,1),(211.0,5.0,0),(216.2,3.6,2),(219.4,6.2,0),(238.3,4.4,1),(242.0,7.2,2),(247.3,3.4,0),(252.4,5.0,1),
      (278.3,4.6,2),(284.0,6.4,0),(289.2,3.6,1)]
BABY=[dict(x=x,h=h,k=k,row=round(grow(x),3)) for (x,h,k) in BABY]
# ---- snow piles he bursts through (orbs inside) ----
PILE=[37.0,44.6,51.0,58.2,119.0,208.2,214.0,236.2,245.0,281.0]
PILE=[dict(x=x,row=round(grow(x),3),r=1.25+0.2*((i*7)%3)) for i,x in enumerate(PILE)]
# ---- the snowman: come down on his hat and he throws you ----
SNOWMAN=dict(x=133.0, row=round(grow(133.0),3), bx=133.0, bd=6.0,
  # (v1208) HE IS THE CLIMB, and he is a real snowman (the one he was, v1204; a felt hat pushed down on his head; stick arms up and out
  # with a big mitten upright on each). Fungo is stepped back in depth onto each part (d: its depth at its left end and its right end).
  # Up him: the pine's boughs beside him -> the top of his left mitten -> his scarf on his shoulder -> the brim of his hat -> the top
  # of his hat (jump from it: it springs you). His right mitten is a perch off his other shoulder. His carrot and his hat's crown
  # are solid: walked into, not through.
  # (v1212, Eric: "allow walking on the stick arms") [x, row, depth] along the top of each: mitten, its cuff, the stick, up over his shoulder to the scarf
  arms=[[[124.0,27.98,3.4],[124.6,27.98,3.35],[125.1,28.2,3.35],[126.2,28.62,3.4],[127.0,29.62,3.8],[129.0,30.06,4.7],[129.4,30.05,4.0],[130.1,29.1,3.0],[130.8,28.3,2.6],[131.2,27.98,2.6],[131.5,27.98,2.6]],
        [[134.7,27.98,2.7],[135.0,27.98,2.6],[135.4,28.3,2.6],[136.0,29.0,2.9],[136.7,29.92,4.0],[137.1,29.88,4.6],[139.0,29.57,3.95],[139.8,28.64,3.3],[140.5,28.58,3.15],[141.3,28.12,2.9],[141.6,27.98,2.85],[142.2,27.98,2.8]]],
  nose=[132.25,133.75,G-13.5,G-12.3],                             # (v1210, Eric: "It shouldn't be a wall"; "jump through the brim"; "bounce on nose") nothing on him blocks; his carrot bounces
  ledges=[dict(k='ball',c0=124,c1=126,row=G-3,d=[0.3,0.3]), dict(k='mL',c0=123,c1=124,row=G-12,d=[3.6,3.6]), dict(k='mR',c0=141,c1=142,row=G-12,d=[3.4,3.4]),
          dict(k='scarf',c0=129,c1=131,row=G-12,d=[5.9,3.1]), dict(k='scarf',c0=134,c1=136,row=G-12,d=[3.1,5.9]),
          dict(k='brim',c0=129,c1=136,row=G-15,d=[6.0,6.0],arc=3.2), dict(k='top',c0=131,c1=134,row=G-18,d=[6.0,6.0])])
# ---- the sled: waits on the hilltop; step on and it goes: down the run, off the lip, over the creek ----
def sled_path():
    g=20.0; dt=1/30.0; x=152.2; v=0.0; t=0.0; pts=[]; air=False; vy=0.0; y=gh(x)
    while t<30:
        if not air:
            s=(gh(x+0.05)-gh(x-0.05))/0.1; ang=math.atan(s)
            a=-g*math.sin(ang) - 0.02*g*math.cos(ang)*(1 if v>0 else 0) - 0.0045*v*abs(v)
            if x<157.5: a=max(a, 2.6)                           # a shove off the flat of the hilltop
            if x>203: a=-max(2.2, v*1.3)                        # the far side: it ploughs to a stop
            v=max(0.0, v+a*dt); nx=x+v*math.cos(ang)*dt
            if x<189.5<=nx:
                air=True; x=189.5; y=gh(x); vx=v*math.cos(0.31); vy=v*math.sin(0.31)+1.8; pts.append((t,x,y,0.31)); t+=dt; continue
            x=nx; y=gh(x); pts.append((t,x,y,ang))
            if x>203 and v<=0.02: break
        else:
            vy-=g*dt; x+=vx*dt; y+=vy*dt; pts.append((t,x,y,math.atan2(vy,vx)))
            if x>200.8 and y<=gh(x): air=False; y=gh(x); v=vx*0.92
        t+=dt
    return pts
SP=sled_path()
SLED=dict(x0=152.2, w=3.2, path=[[round(t,3),round(x,3),round(G-y,3),round(a,3)] for (t,x,y,a) in SP])
# ---- far behind: the neighborhood. Pines wrapped in lights, houses with lit eaves (x, depth in tiles, height) ----
rng=random.Random(11); BG=[]
x=-60.0
while x<W+80:
    d=rng.choice([52,64,78,96,118,146,180]); d+=rng.uniform(-6,6); hgt=rng.uniform(30,46)*(0.85+d/420.0)
    BG.append(dict(k='pine', x=round(x,1), d=round(d,1), h=round(hgt,1), v=rng.randrange(3), c=rng.choice(['teal','teal','teal','white','ice']), s=rng.randrange(1000)))
    x+=rng.uniform(13,27)
for hx,hd in ((52,128),(126,150),(182,122),(244,140),(318,132)):
    BG.append(dict(k='house', x=hx, d=hd, h=34.0, v=len([b for b in BG if b['k']=='house'])%2, s=rng.randrange(1000)))
MAILBOX=dict(x=11.5, d=26.0, h=14.0)
LET=[(31.6,G-8.6),(88.5,G-2.6),(111.5,G-17.6),(195.0,G-5.6),(270.0,G-22.6)]       # F U N G O
START=(9,G-2); PORTAL=(260,G-25)
g=[['.']*W for _ in range(H)]
def put(c,r,ch,force=False):
    c=int(round(c)); r=int(round(r))
    if 0<=r<H and 0<=c<W and (force or g[r][c]=='.'): g[r][c]=ch
# the snow, as tiles (the game walks the smooth line: these only say "ground is under here")
TOP=[]
for c in range(W):
    t=int(round(grow(c+0.5))); TOP.append(t)
    for r in range(max(0,t),H): g[r][c]='#'
for c in (0,1,W-2,W-1):
    for r in range(H): g[r][c]='#'                              # the ends are walls
for B in BOUGH:
    for c in range(B['c0'],B['c1']+1): put(c,B['row'],'=')
for r in FENCE['rows']:
    for c in range(FENCE['c0'],FENCE['c1']+1): put(c,r,'=')
for R in ROCK:
    for c in range(R['c'],R['c']+R['w']): put(c,R['row'],'=')
for S_ in SNOWMAN['ledges']:
    for c in range(S_['c0'],S_['c1']+1): put(c,S_['row'],'=')
# orbs
def orb(x,r): put(x,r,'o')
def over(x0,x1,step=2,up=1.6):
    x=x0
    while x<=x1: orb(x, grow(x)-up); x+=step
def line(c0,c1,row,step=2):
    c=c0
    while c<=c1: orb(c,row); c+=step
line(16,28,G-8,3)                                              # along the top rail
line(17,27,G-5,5)
over(33,61,3.5)
for P_ in PILE:
    for k in (-1,0,1): orb(P_['x']+k*0.9, P_['row']-0.9-(0.5 if k==0 else 0))
line(68,98,G+2-2,3)                                            # skating the pond
for R in ROCK: line(R['c'],R['c']+1,R['row']-2,1)
for B in BOUGH:
    line(B['c0']+1,B['c1']-1,B['row']-2,2)
for S_ in SNOWMAN['ledges']:                                   # on the snowman: over his mittens and the brim of his hat
    if S_['k'] in ('top','scarf','ball'): continue
    for c in ((129, 135) if S_['k'] == 'brim' else range(S_['c0'], S_['c1']+1, 2)): orb(c+0.5, S_['row']-1.6)
for k in range(4): orb(131.5+k, G-18-1.6)                      # along the top of his hat
for k in range(7): orb(133.0+(k-3)*1.3, G-26.5-2.2*math.cos((k-3)/3*1.2))     # high over it: only the hat's spring reaches them
over(131,149,3,1.7)
for (t,x,r,a) in SLED['path'][::9]:
    if 158<x<212: orb(x, r-2.6)
for F in FLOE: orb(F['x']+F['w']/2, F['row']-2.2)
over(203,256,4,1.7)
over(274,292,3,1.7)
for i,(c,r) in enumerate(LET): put(c,r,str(i+1),True)
put(START[0],START[1],'P',True); put(PORTAL[0],PORTAL[1],'F',True)
for dc in (-1,1):
    if g[PORTAL[1]][PORTAL[0]+dc]=='o': g[PORTAL[1]][PORTAL[0]+dc]='.'
rows=[''.join(r) for r in g]; norb=sum(r.count('o') for r in rows)
P=dict(W=W,H=H,G=G,Q=Q,prof=PROF,top=TOP,pond=POND,creek=CREEK,floe=FLOE,trees=TREES,bough=BOUGH,fence=FENCE,rock=ROCK,baby=BABY,pile=PILE,
       snowman=SNOWMAN,sled=SLED,bg=BG,mailbox=MAILBOX,start=START,portal=PORTAL)
js='/* WN_BEGIN Snowfall: written by winter/tools/layout.py (the same layout builds the Blender models) */\nconst LEVEL_SNOW = '+json.dumps(rows)+';\nconst WN_PARAMS = '+json.dumps(P,separators=(',',':'))+';\n/* WN_END */\n'
os.makedirs(OUT,exist_ok=True); open(os.path.join(OUT,'level_snow.js'),'w').write(js); json.dump(P,open(os.path.join(OUT,'layout.json'),'w'))
try:
    import cv2, numpy as np
    S_=6; im=np.zeros((H*S_,W*S_,3),np.uint8); im[:]=(60,40,20)
    col={'#':(230,220,200),'=':(90,160,90),'o':(90,220,255),'P':(255,255,255),'F':(255,80,255)}
    for r in range(H):
        for c in range(W):
            ch=g[r][c]
            if ch!='.': im[r*S_:(r+1)*S_, c*S_:(c+1)*S_]=col.get(ch,(80,80,255))
    for i in range(W*Q): cv2.line(im,(int(i/Q*S_),int((G-PROF[i])*S_)),(int((i+1)/Q*S_),int((G-PROF[i+1])*S_)),(255,120,0),1)
    for (t,x,r,a) in SLED['path'][::3]: cv2.circle(im,(int(x*S_),int(r*S_)),1,(0,0,255),-1)
    for F in FLOE: cv2.rectangle(im,(int(F['x']*S_),int(F['row']*S_)),(int((F['x']+F['w'])*S_),int((F['row']+0.4)*S_)),(255,255,120),-1)
    for B_ in BABY: cv2.line(im,(int(B_['x']*S_),int(B_['row']*S_)),(int(B_['x']*S_),int((B_['row']-B_['h'])*S_)),(60,200,60),2)
    cv2.imwrite(os.path.join(OUT,'layout.png'),im)
except Exception as e: print('no picture',e)
sl=SLED['path']; mx=max(range(W*Q), key=lambda i: abs(PROF[i+1]-PROF[i]) if not (189.5*Q<i<202*Q) else 0); print('ok',W,H,'orbs',norb,'sled',len(sl),'frames, ends x',sl[-1][1],'t',sl[-1][0],'max slope deg',round(max(abs(math.degrees(math.atan((PROF[i+1]-PROF[i])*Q))) for i in range(W*Q) if not (189.5*Q<i<202*Q)),1))
