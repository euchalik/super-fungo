"""CORAL REEF, remade (v1282, Eric: "Improve the quality of the underwater world. The eels need to be new big creatures and remake level as you want"). Tiles: x along, u up (0 = the sand, row GR), d away. python3 plan.py -> work/rf/level.json"""
import numpy as np, json
W,H,GR=294,60,46
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# what he stands on: (first column, last, top). kind: s sand, r reef rock
LAND=[(1,15,0,'s'),(16,19,2,'r'),(20,26,4,'r'),(27,33,0,'s'),(34,37,3,'r'),(38,46,6,'r'),(47,49,3,'r'),(50,66,0,'s'),(67,69,3,'r'),(70,80,6,'r'),(81,84,3,'r'),(85,102,0,'s'),(103,112,15,'r'),
      (113,190,-7,'s'),(191,200,9,'r'),(201,204,6,'r'),(205,208,3,'r'),(209,230,0,'s'),(231,240,13,'r'),(241,W-2,0,'s')]
TAB=[(9,13,4),(28,32,9),(88,92,6),(95,99,10),(246,250,4)]      # table corals he lands on: first, last column, top
VENT=[(102,0,16.5),(113,-7,16.5),(190,-7,10.5),(230,0,14.5),(241,0,14.5)]      # column, foot, how high the bubbles carry
JELLY=[dict(x=65,u=13.,r=2.0,h=6.),dict(x=86.5,u=11.5,r=1.9,h=6.),dict(x=209,u=6.,r=2.1,h=7.)]
CLAM=dict(x=23.,u=4,h=9.)
EEL=dict(x0=46.6,x1=70.4,u=6.)            # the moray's back between the two rocks
SHARK=dict(a=135.5,b=165.5,u=5.4,d=1.3)   # the whale shark's middle, at either end of its round
OCTO=dict(x=218.,d=8.2,u=2.75); LIFT=dict(x=227.,lo=1.2,hi=13.1,hw=2.4)
MANTA=dict(a=(251.,11.4),b=(277.,2.6),k=.72)
LET={'1':(30,10.2),'2':(58,10.5),'3':(108,18),'4':(150.5,13.5),'5':(262,10.5)}
ORB=[(6,1),(11,5.2),(17.5,3),(21.5,5.2),(23,10),(23,13),(28.5,10.2),(31.5,10.2),(35.5,4.2),(42,7.2),(44,7.2),(51,8.2),(54.5,8.6),(61.5,8.6),(65,16.5),(65,2),(58,1.2),(74,7.2),(77,7.2),(86.5,15),(90,7.2),(97,11.2),(102,6),(102,12),(105,16.2),(110.5,16.2),(120,13.5),(130,12),(140,12),(161,12),(171,12),(179,11.5),(140,-5.5),(164,-5.5),(195,10.2),(203,7.2),(209,11),(212,1.2),(220,1.2),(227,8),(227,15.5),(234,14.2),(238,14.2),(248,5.2),(257,12.2),(269,8),(280,1.2)]
URCH=[61,94,214,257,270]      # black urchins on the sand: their spines hurt
P0=(4,0); GATE=(285,0)
def tops():
    T=np.full(W,-9.)
    for a,b,u,_ in LAND: T[a:b+1]=u
    T[0]=T[W-1]=99; return T
def rows():
    T=tops(); g=[['.']*W for _ in range(H)]
    for c in range(W):
        for r in range(H):
            if GR-r<=T[c]: g[r][c]='#'
    for a,b,u in TAB:
        for c in range(a,b+1): g[GR-u][c]='='
    def put(ch,x,u): r,c=int(round(GR-u-1)),int(x); assert g[r][c]=='.',(ch,x,u,g[r][c]); g[r][c]=ch
    for x,u in ORB: put('o',x,u)
    for k,(x,u) in LET.items(): put(k,x,u)
    for x in URCH: put('U',x,0)
    for x,u,_ in VENT: put('V',x,u)
    put('P',*P0); put('F',*GATE); return [''.join(q) for q in g]
# ---- the floor everywhere: sand by the path, falling away toward us and into the deep
ROCK=[(a,b,u) for a,b,u,k in LAND if k=='r']
def floor(x):      # the sand under the path, smooth where the tiles step (rock stands on the steps)
    T=tops(); T=T.copy(); 
    for a,b,u in ROCK: T[a:b+1]=np.nan
    T[0]=T[1]; T[W-1]=T[W-2]; i=np.arange(W); ok=~np.isnan(T); T=np.interp(i,i[ok],T[ok]); q=np.asarray(x,float)-.5
    K=np.array([(-80,0),(100,0),(104,0),(112.6,-7),(190.6,-7),(198,0),(380,0)],float); return np.interp(np.asarray(x,float),K[:,0],K[:,1])
def sand(x,d):
    x=np.asarray(x,float); d=np.asarray(d,float); a=np.abs(d); q=ss(1.3,5.,a); dune=.34*np.sin(x*.21+d*.17)+.22*np.sin(x*.47-d*.33+1)+.12*np.sin(x*.9+d*.7)
    fr=-np.where(d<0,1,0)*(np.clip(-d-2.2,0,30)*.30); bk=np.where(d>0,1,0)*(ss(6,22,d)*2.2-np.clip(d-26,0,60)*.16); return floor(x)-.02+q*dune+fr+bk
def meta(): return dict(W=W,H=H,GR=GR,tab=TAB,vent=VENT,jelly=JELLY,clam=CLAM,eel=EEL,shark=SHARK,octo=OCTO,lift=LIFT,manta=MANTA)
if __name__=='__main__':
    R=rows(); json.dump(dict(rows=R,par=meta()),open('/home/claude/work/rf/level.json','w')); print('\n'.join(r[:200] for r in R[26:56]))
