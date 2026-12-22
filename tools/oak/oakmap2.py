"""Great Oak v1187 - the full overhaul (Eric: "complete overhaul"; set pieces: inside the hollow trunk, wind on the
outer limbs, still climbing up and leaping back and forth; rebuild all of it).
Bottom to top: the root ramp; limbs A B; the bracket-fungus wall G1-G4 (back); limbs C D E; THE HOLLOW: a tall open
hollow in the trunk, climbed inside on shelves H1-H10 (back, no front limbs alongside); limb F, then the WIND LIMBS
W1-W6 (long thin outer limbs that sway and give underfoot), the acorn limb W5; the lightning scar X1-X4 (back);
limbs P Q R S; the squirrels' dreys Y1-Y4 (back); limbs U V Z, the ladder and the treehouse deck with the portal."""
import re, json
s=open('/home/claude/super-fungo/index.html').read()
def arr(name):
    a=s.index('const %s = ['%name); b=s.index('];',a); return re.findall(r'"([^"]*)"',s[a:b])
F0=arr('LEVEL_OAK')
a=s.index('const OAK_PARAMS = '); b=s.index('window.OAK_PARAMS = OAK_PARAMS;')
P0=json.loads(s[a+len('const OAK_PARAMS = '):b].strip().rstrip(';'))
W=25; H=150
NF=[list('#'+'.'*23+'#') for _ in range(H)]; NB=[list('.'*25) for _ in range(H)]
for r in range(136,150): NF[r]=list(F0[r])              # the root ramp and the ground, as they were
limbs=[]; ledges=[]
def put(G,r,c,t):
    for i,ch in enumerate(t): G[r][c+i]=ch
def orbs(G,r,xs):
    for x in xs:
        if G[r][x]=='.': G[r][x]='o'
def L(n,r,x0,x1,orb=True,**kw):
    put(NF,r,x0,'='*(x1-x0+1)); limbs.append(dict(n=n,row=r,x0=x0,x1=x1,**kw))
    if orb: orbs(NF,r-1,range(x0+1,x1,2))
def Lb(n,r,x0,x1,kind,orb=True):
    put(NB,r,x0,'='*(x1-x0+1)); ledges.append(dict(n=n,row=r,x0=x0,x1=x1,kind=kind))
    if orb: orbs(NB,r-1,range(x0+1,x1,2))
# 1. up the root ramp (ends at row 137, x 20-23) and the first limbs
L('A',134,16,22); L('B',131,9,15)
# 2. the bracket-fungus wall
Lb('G1',129,10,15,'fungus'); Lb('G2',126,15,20,'fungus'); Lb('G3',123,10,15,'fungus'); Lb('G4',120,5,10,'fungus')
NB[122][12]='1'
# 3. limbs C D E (a beetle on D)
L('C',118,4,11); L('D',115,10,17); L('E',112,16,22)
NF[114][14]='E'
# 4. THE HOLLOW: in on H1, up the shelves inside, out at the top of H10
for n,r,x0,x1 in [('H1',110,14,19),('H2',107,8,13),('H3',104,13,18),('H4',101,7,12),('H5',98,12,17),
                  ('H6',95,6,11),('H7',92,11,16),('H8',89,15,20),('H9',86,9,14),('H10',83,13,18)]:
    Lb(n,r,x0,x1,'hollow')
NB[103][15]='2'; NB[88][17]='3'
NB[94][7]='^'; NB[94][10]='C'                              # the home mushroom and a chest on the shelf in the hollow's left side
# 5. limb F, then the wind limbs (long and thin, out at the edges; they sway and give)
L('F',81,12,19)
for n,r,x0,x1 in [('W1',78,17,23),('W2',75,9,16),('W3',72,2,8),('W4',69,7,14),('W5',66,15,22),('W6',63,8,15)]:
    L(n,r,x0,x1,orb=(n!='W5'),wind=True)
NF[65][17]='o'; NF[65][21]='o'
# 6. the lightning scar
Lb('X1',61,9,14,'scar'); Lb('X2',58,14,19,'scar'); Lb('X3',55,9,14,'scar'); Lb('X4',52,4,9,'scar')
NB[57][16]='4'
# 7. limbs P Q R S
L('P',50,3,10); L('Q',47,9,15); L('R',44,14,21); L('S',41,7,14)
# 8. the squirrels' dreys
Lb('Y1',39,9,14,'drey'); Lb('Y2',36,14,19,'drey'); Lb('Y3',33,9,14,'drey'); Lb('Y4',30,4,9,'drey')
NB[32][11]='5'
# 9. the crown: U V Z, the ladder at col 21 standing on Z, the treehouse deck (cols 4-20) with the portal
L('U',28,3,10); L('V',25,9,16); L('Z',22,14,21)
for r in range(17,22): NF[r][21]='|'
put(NF,16,4,'='*17); limbs.append(dict(n='DECK',row=16,x0=4,x1=20,deck=True))
orbs(NF,15,[6,8,10]); NF[15][16]='F'
leaps=[dict(x=21.0,row=137,to='A'), dict(x=12,row=131,to='G1'), dict(x=17,row=112,to='H1'), dict(x=11,row=63,to='X1'), dict(x=11,row=41,to='Y1')]
P=dict(P0); P.update(H=H, GR=144, canopy=21, limbs=sorted(limbs,key=lambda l:-l['row']), ledges=sorted(ledges,key=lambda l:-l['row']),
  leaps=leaps[1:], ivy=[], liana=None,
  hollow=dict(x0=4.2, x1=20.8, r0=79.5, r1=113.5, depth=3.4),
  treehouse=dict(row=16,x0=4,x1=20,ladder=21,ladderTop=17,ladderBot=21), acornSpot=dict(row=66,x=20.5),
  squirrels=[dict(limb='C'),dict(limb='P'),dict(limb='Q'),dict(limb='V')])
rows=[''.join(r) for r in NF]; brows=[''.join(r) for r in NB]
for ch in '12345PFC^':
    assert sum(r.count(ch) for r in rows+brows)>=1, ch
json.dump(dict(front=rows,back=brows,P=P),open('/home/claude/oak/oak_v2.json','w'))
if __name__=='__main__':
    for i in range(0,150): print('%3d %s   %s'%(i,rows[i],brows[i]))
