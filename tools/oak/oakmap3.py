"""Great Oak v1189 remake. Eric: "Inside? I didn't see anything inside. This level is lame. The tree house is pointless.
... Remake this level". Answers: inside = tunnels AND a hollow chamber; treehouse dropped; set pieces: squirrels throw acorns,
lightning drops a limb, owl in the dark, woodpecker holds.
OUTSIDE (cols 0-24): root ramp; limbs A B; the bracket-fungus wall (back); limbs C D E; the WOODPECKER HOLDS up the trunk
(back): holes it drills as you climb, they crumble; the knothole IN. INSIDE (cols 40-64, a separate space: the camera goes in
with him): the hollow chamber, heartwood beams across it (front), beetle galleries bored in its back wall (back), a hanging
root, the OWL; the knothole OUT at the top. OUTSIDE again: the squirrels' limbs (they pop out of knotholes and throw
acorns), the LIGHTNING LIMB (struck under him, it cracks and falls), the scar it left (back), the crown and the portal."""
import re, json
s=open('/home/claude/super-fungo/index.html').read()
def arr(name):
    a=s.index('const %s = ['%name); b=s.index('];',a); return re.findall(r'"([^"]*)"',s[a:b])
F0=arr('LEVEL_OAK')
a=s.index('const OAK_PARAMS = '); b=s.index('const OAKTREE_META')
P0=json.loads(s[a+len('const OAK_PARAMS = '):b].strip().rstrip(';'))
W=66; H=150; IX0=40; IX1=64          # the inside: cols 40-64
NF=[list('#'+'.'*23+'#'+'.'*(W-25)) for _ in range(H)]; NB=[list('.'*W) for _ in range(H)]
for r in range(136,150): NF[r]=list(F0[r][:25]+'.'*(W-25))
limbs=[]; ledges=[]; beams=[]; gals=[]
def put(G,r,c,t):
    for i,ch in enumerate(t): G[r][c+i]=ch
def orbs(G,r,xs):
    for x in xs:
        if G[r][x]=='.': G[r][x]='o'
def L(n,r,x0,x1,orb=True,**kw):
    put(NF,r,x0,'='*(x1-x0+1)); limbs.append(dict(n=n,row=r,x0=x0,x1=x1,**kw))
    if orb: orbs(NF,r-1,range(x0+1,x1,2))
def Lb(n,r,x0,x1,kind,orb=True,**kw):
    put(NB,r,x0,'='*(x1-x0+1)); ledges.append(dict(n=n,row=r,x0=x0,x1=x1,kind=kind,**kw))
    if orb: orbs(NB,r-1,range(x0+1,x1,2))
# ---------------- OUTSIDE, the lower trunk
L('A',134,16,22); L('B',131,9,15)
Lb('G1',129,10,15,'fungus'); Lb('G2',126,15,20,'fungus'); Lb('G3',123,10,15,'fungus'); Lb('G4',120,5,10,'fungus'); NB[122][12]='1'
L('C',118,4,11); L('D',115,10,17); L('E',112,16,22); NF[114][14]='E'
# the woodpecker holds: two tiles each, drilled as he comes, crumbling after he lands
for n,r,x0 in [('K1',110,17),('K2',107,12),('K3',104,8)]: Lb(n,r,x0,x0+2,'hold',orb=False)   # three tiles wide: real shelves, not slivers
NB[103][10]='2'
Lb('KIN',101,6,13,'door')                      # the ledge under the knothole that takes him in (the hole at x 10, row 99-100)
# ---------------- INSIDE (a separate space: walls, a floor and a ceiling round it)
for r in range(63,103):
    NF[r][IX0]='#'; NF[r][IX1]='#'
put(NF,102,IX0,'#'*(IX1-IX0+1)); put(NF,63,IX0,'#'*(IX1-IX0+1))
def Bm(n,r,x0,x1,orb=True):
    put(NF,r,x0,'='*(x1-x0+1)); beams.append(dict(n=n,row=r,x0=x0,x1=x1))
    if orb: orbs(NF,r-1,range(x0+1,x1,2))
def Gb(n,r,x0,x1,orb=True):
    Lb(n,r,x0,x1,'gallery',orb=orb); gals.append(n)
put(NF,101,IX0+1,'='*(IX1-IX0-1))                   # the floor of rotten heartwood (walkable)
Bm('I1',98,44,49); Bm('I2',95,50,55)
Gb('J1',93,52,57); Gb('J2',90,57,62); Gb('J3',87,52,57); NB[89][59]='3'
Bm('I3',85,46,51); NF[84][47]='^'; NF[84][50]='C'
for r in range(77,85): NF[r][45]='|'           # the hanging root
Bm('I4',76,41,46); Bm('I5',73,46,52)
Gb('J4',71,51,56); Gb('J5',68,56,61)
Lb('KOUT',66,55,61,'doorin',orb=False)          # the top gallery: the knothole out at x 59, rows 64-65
# ---------------- OUTSIDE again, the upper trunk
Lb('KO',66,8,14,'doorout',orb=False)            # he comes out here (a knothole above it at x 11)
L('F',64,9,16)
L('W1',61,17,23,wind=True); L('W2',58,9,16); L('W3',55,2,8,wind=True); L('W4',52,7,14)
L('LZ',49,14,22,struck=True)                    # the lightning limb
L('M',46,8,15)
Lb('X1',44,9,14,'scar'); Lb('X2',41,14,19,'scar'); Lb('X3',38,9,14,'scar'); Lb('X4',35,4,9,'scar'); NB[40][16]='4'
L('P',33,3,10); L('Q',30,9,15); L('R',27,14,21); L('S',24,7,14); L('T',21,12,19); NF[26][17]='5'
NF[20][17]='F'
leaps=[dict(x=12,row=131,to='G1'), dict(x=17,row=112,to='K1'), dict(x=11,row=46,to='X1')]
P=dict(P0); P.update(H=H, W=W, GR=144, canopy=19, limbs=sorted(limbs,key=lambda l:-l['row']), ledges=sorted(ledges,key=lambda l:-l['row']),
  leaps=leaps, ivy=[], liana=None, hollow=None, treehouse=None, acornSpot=None, squirrels=[],
  inside=dict(x0=IX0, x1=IX1, r0=63, r1=102, cx=(IX0+IX1)/2, beams=beams, galleries=gals, root=dict(x=45, r0=77, r1=84),
              owl=dict(x=60.5, row=81, d=8.0), doorIn=dict(x=13.0, row=101, to=[52.6, 101], arch=[1.3, 3.3]), doorOut=dict(x=61.7, row=66, to=[9.3, 66])),
  woodpecker=dict(holds=['K1','K2','K3'], start=[19.5,-111.0]),
  throwers=[dict(x=3.2,u=-62.5,side=1),dict(x=21.6,u=-56.5,side=-1),dict(x=4.0,u=-50.5,side=1)],
  struck='LZ')
rows=[''.join(r) for r in NF]; brows=[''.join(r) for r in NB]
for ch in '12345PFC^':
    assert sum(r.count(ch) for r in rows+brows)>=1, ch
json.dump(dict(front=rows,back=brows,P=P),open('/home/claude/oak/oak_v3.json','w'))
if __name__=='__main__':
    for i in range(14,150): print('%3d %s   %s'%(i,rows[i],brows[i]))
