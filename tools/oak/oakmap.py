"""Great Oak, taller (v1186, Eric: "Taller, more sections" + treehouse up top + squirrels; storm at dusk).
Old rows 31..109 move down 40 (the three sections and the roots stay as they were). Rows 0..70 are new:
section 4 (limbs K L2 M2 N2, leap to the trunk's lightning scar, out to limb P), section 5 (limbs P Q R S, leap to the
squirrels' drey ledges, out to limb U), then limb V, a rope ladder and the treehouse deck with the portal."""
import re, json
s=open('/home/claude/super-fungo/index.html').read()
def arr(name):
    a=s.index('const %s = ['%name); b=s.index('];',a); return re.findall(r'"([^"]*)"',s[a:b])
F=arr('LEVEL_OAK'); Bk=arr('LEVEL_OAK_BACK')
a=s.index('const OAK_PARAMS = '); b=s.index('window.OAK_PARAMS = OAK_PARAMS;')
P=json.loads(s[a+len('const OAK_PARAMS = '):b].strip().rstrip(';'))
W=25; SH=40; H=110+SH
NF=[list('#'+'.'*23+'#') for _ in range(H)]; NB=[list('.'*25) for _ in range(H)]
for r in range(31,110): NF[r+SH]=list(F[r]); NB[r+SH]=list(Bk[r])
def put(G,r,c,t):
    for i,ch in enumerate(t): G[r][c+i]=ch
def limb(r,x0,x1): put(NF,r,x0,'='*(x1-x0+1))
def ledge(r,x0,x1): put(NB,r,x0,'='*(x1-x0+1))
def orbs(G,r,xs):
    for x in xs: G[r][x]='o'
limbs=[]; ledges=[]
def L(n,r,x0,x1,orb=True):
    limb(r,x0,x1); limbs.append(dict(n=n,row=r,x0=x0,x1=x1))
    if orb: orbs(NF,r-1,range(x0+1,x1,2))
def Lb(n,r,x0,x1,kind,orb=True):
    ledge(r,x0,x1); ledges.append(dict(n=n,row=r,x0=x0,x1=x1,kind=kind))
    if orb: orbs(NB,r-1,range(x0+1,x1,2))
# section 4: up the limbs, the squirrels' acorn limb (M2, wide), then onto the lightning scar
L('K',70,5,11); L('L2',67,11,17); L('M2',64,15,23,orb=False); L('N2',61,8,15)
NF[63][17]='o'; NF[63][21]='o'
Lb('X1',59,10,15,'scar'); Lb('X2',56,15,20,'scar'); Lb('X3',53,10,15,'scar'); Lb('X4',50,5,10,'scar')
NB[52][11]='5'
# section 5
L('P',48,4,11); L('Q',45,10,16); L('R',42,15,21); L('S',39,8,15)
Lb('Y1',37,10,15,'drey'); Lb('Y2',34,15,20,'drey'); Lb('Y3',31,10,15,'drey'); Lb('Y4',28,5,10,'drey')
# the crown: U, V, the rope ladder up to the treehouse deck, the portal on it
L('U',26,4,11); L('V',23,11,20)
for r in range(17,23): NF[r][21]='|'
limb(16,4,20); limbs.append(dict(n="DECK",row=16,x0=4,x1=20,deck=True))
orbs(NF,15,[6,8,10]); NF[15][16]='F'
leaps=[dict(x=l['x'],row=l['row']+SH,to=l['to']) for l in P['leaps']]+[dict(x=12,row=61,to='X1'),dict(x=11,row=39,to='Y1')]
oldL=[dict(l,row=l['row']+SH) for l in P['limbs'] if l['row']>=31]
oldB=[dict(l,row=l['row']+SH) for l in P['ledges'] if l['row']>=31]
P2=dict(P); P2.update(H=H, GR=P['GR']+SH, canopy=21,
  ramp=dict(P['ramp'], y0=P['ramp']['y0']+SH, y1=P['ramp']['y1']+SH),
  rampTops={k:v+SH for k,v in P['rampTops'].items()},
  limbs=sorted(oldL+limbs,key=lambda l:-l['row']), ledges=sorted(oldB+ledges,key=lambda l:-l['row']), leaps=leaps,
  ivy=[dict(i,top=i['top']+SH,bottom=i['bottom']+SH) for i in P['ivy']],
  liana=dict(P['liana'],top=P['liana']['top']+SH,bottom=P['liana']['bottom']+SH),
  treehouse=dict(row=16,x0=4,x1=20,ladder=21,ladderTop=17,ladderBot=22), acornSpot=dict(row=64,x=20.5),
  squirrels=[dict(limb='L2'),dict(limb='Q'),dict(limb='U'),dict(limb='C')])
rows=[''.join(r) for r in NF]; brows=[''.join(r) for r in NB]
json.dump(dict(front=rows,back=brows,P=P2),open('/home/claude/oak/oak_new.json','w'))
for i in range(0,75): print('%3d %s   %s'%(i,rows[i],brows[i]))
