"""Great Oak v1195 remake. Eric: "Remake the entire level this inside is shit." Answers: no inside; remake the outside too;
golden afternoon; set pieces: squirrels throwing acorns + "do some work here" (Claude's): spider-web trampolines, a vine
climb, breezy limbs, the squirrels' nest, the sunlit crown.
All one outside climb, cols 0-24. Back path only on the bracket-fungus stair (the jump-to-back hint)."""
import re, json
s=open('/home/claude/super-fungo/index.html').read()
def arr(name):
    a=s.index('const %s = ['%name); b=s.index('];',a); return re.findall(r'"([^"]*)"',s[a:b])
F0=arr('LEVEL_OAK')
a=s.index('const OAK_PARAMS = '); b=s.index('const OAKTREE_META')
P0=json.loads(s[a+len('const OAK_PARAMS = '):b].strip().rstrip(';'))
W=25; H=150
NF=[list('#'+'.'*23+'#') for _ in range(H)]; NB=[list('.'*W) for _ in range(H)]
for r in range(136,150): NF[r]=list(F0[r][:25])
limbs=[]; ledges=[]; webs=[]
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
def Web(n,r,x0,x1,wx):          # a short fork with a spider web strung across it: the web bounces him (^)
    L(n,r,x0,x1,orb=False,web=wx); NF[r-1][wx]='^'; webs.append(dict(n=n,row=r,x=wx))
# 1 ROOTS AND LOWER LIMBS (+ the fungus stair on the back path)
L('A',134,16,22); L('B',131,9,15)
Lb('G1',129,10,15,'fungus'); Lb('G2',126,15,20,'fungus'); Lb('G3',123,10,15,'fungus'); Lb('G4',120,5,10,'fungus'); NB[122][12]='1'
L('C',118,4,11); L('D',115,10,17); NF[114][14]='E'
# 2 SQUIRREL ALLEY
L('S1',112,16,22); L('S2',109,8,15); L('S3',106,14,21); L('S4',103,5,12); L('S5',100,11,18)
NF[102][6]='2'; NF[99][13]='C'
# 3 SPIDER WEBS
Web('WB1',97,18,22,21); NF[93][21]='3'
L('U1',91,12,20); L('U2',88,5,12)
Web('WB2',85,1,5,2)
L('U3',78,3,11)
# 4 THE VINE
for r in range(64,77): NF[r][13]='|'
L('V1',62,11,18); NF[61][17]='4'
# 5 BREEZY LIMBS
L('W1',59,17,23,wind=True); L('W2',56,8,15); L('W3',53,2,8,wind=True); L('W4',50,8,15); L('W5',47,16,22,wind=True)
NF[49][12]='C'
# 6 THE SQUIRRELS' NEST
L('X1',44,9,15); L('X2',41,2,9); L('X3',38,11,18); L('X4',35,4,11)
# 7 THE CROWN
L('P',32,12,19); L('Q',29,5,12); NF[28][6]='5'; L('R',26,12,19); L('T',23,6,17)
NF[22][15]='F'
leaps=[dict(x=12,row=131,to='G1')]
P=dict(P0); P.update(H=H, W=W, GR=144, canopy=19, limbs=sorted(limbs,key=lambda l:-l['row']), ledges=sorted(ledges,key=lambda l:-l['row']),
  leaps=leaps, ivy=[], liana=None, vine=dict(x=13,r0=64,r1=76,from_='V1'), hollow=None, treehouse=None, acornSpot=None, squirrels=[], webs=webs,
  inside=None, woodpecker=None, struck=None, mood='golden',
  throwers=[dict(x=21.6,u=-107.5,side=-1),dict(x=3.2,u=-104.5,side=1),dict(x=21.6,u=-101.5,side=-1),
            dict(x=21.6,u=-42.5,side=-1),dict(x=3.2,u=-39.5,side=1),dict(x=21.6,u=-36.5,side=-1)])
rows=[''.join(r) for r in NF]; brows=[''.join(r) for r in NB]
for ch in '12345PFC^|E':
    assert sum(r.count(ch) for r in rows+brows)>=1, ch
json.dump(dict(front=rows,back=brows,P=P),open('/home/claude/oak4/oak_v4.json','w'))
if __name__=='__main__':
    for i in range(18,150): print('%3d %s   %s'%(i,rows[i],brows[i]))
