"""the map (v1286): one turn of the machine, rim unrolled. GR = the deck. Writes work/cs/level.json"""
import json
W,H,GR=246,54,47; X0,DP=25.5,13; HB=17
ROW=["horse","horse_palomino","rooster","dragon","giraffe","horse_bay","horse_black","tub","horse_palomino","rooster","dragon","giraffe","tub","horse","horse_bay","horse_black"]
STEP=[0,4,8,11,14]
g=[['.']*W for _ in range(H)]
for r in range(GR,H):
    for c in range(W): g[r][c]='#'
for r in range(H): g[r][0]=g[r][W-1]='#'
for i in STEP:
    x=int(X0+DP*i)-7
    for k in range(3):
        for c in range(x+2*k,x+7):
            for h in range(k+1): g[GR-1-h][c]='#'
for i in range(16):
    c=int(X0+DP*i)
    for h in range(8,20):
        if (ROW[i]=='tub' and h>=9) or (ROW[i]=='giraffe' and h>=9): g[GR-1-h][c]='|'
    for x in range(c+2,c+12):
        if x<W-1: g[GR-HB][x]='='
def put(ch,x,h):
    r,c=GR-1-int(h),int(x); assert g[r][c]=='.',(ch,x,h,g[r][c]); g[r][c]=ch
ORB=[(10,1),(13,2)]
for i in range(16):
    c=int(X0+DP*i); k=ROW[i]; st=i in STEP
    if k=='tub': ORB+=[(c-1,8),(c+1,12),(c+2,15)]
    else: ORB+=[(c-3,10 if k!='giraffe' else 10),(c+6,11 if i%2 else 13)]
    ORB+=[(c+5,17+1),(c+8,17+1)] if i%2==0 else [(c+7,17+1)]
    if i%2==1: ORB+=[(c+5,1),(c+7,2)] if not (i+1) in STEP else [(c+4,1)]
L={'1':(25+DP+7,14.),'2':(25+DP*5+7,20),'3':(25+DP*7-0-2,14),'4':(25+DP*10+7,20),'5':(25+DP*13+7,15)}
for k,(x,h) in L.items(): put(k,x,h)
for x,h in ORB:
    if g[GR-1-int(h)][int(x)]=='.': put('o',x,h)
put('P',5,0); put('F',237,0)
par=dict(W=W,H=H,GR=GR,X0=X0,DP=DP,N=16,HB=HB,HR=22,amp=1.25,lift=.32,bob=4.6,rev=54,row=ROW,step=[int(X0+DP*i)-7 for i in STEP],ld=1.72,ad=2.1,ringH=13.45)
json.dump(dict(rows=[''.join(r) for r in g],par=par),open('/home/claude/work/cs/level.json','w')); print(W,H,sum(r.count('o') for r in g),'orbs')
