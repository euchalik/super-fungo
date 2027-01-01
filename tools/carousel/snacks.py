"""what the ants carry, kick and throw where there is no dinner table: a candy apple, a peanut, a popcorn ball, a carton of popcorn -> models/ant_fair.json"""
import sys,types,numpy as np,math; sys.path.insert(0,'.'); from machine import K,lathe,box,nr
glq=types.ModuleType('glq'); exec(open('/home/claude/super-fungo/tools/cactus/glqc.py').read().replace('np.round(n*127/8)*8','np.round(n*127/2)*2'),glq.__dict__); rng=np.random.default_rng(5); parts=[]
def ball(o,c,r,col,n=12,bump=0,sd=0,sq=(1,1,1)):
    a=np.linspace(0,2*math.pi,n+1); b=np.linspace(0,math.pi,n//2+2); A,B=np.meshgrid(a,b); d=np.stack([np.sin(B)*np.cos(A),np.sin(B)*np.sin(A),np.cos(B)],-1); R=1+bump*(np.sin(d[...,0]*5+sd)*np.sin(d[...,1]*5+sd*2)*np.sin(d[...,2]*5+sd*3)) if bump else 1+0*A; P=(d*(R*r)[...,None]*np.array(sq)).reshape(-1,3)+c; m=n+1; F=np.array([[i*m+j,(i+1)*m+j,(i+1)*m+j+1] for i in range(len(b)-1) for j in range(n)]+[[i*m+j,(i+1)*m+j+1,i*m+j+1] for i in range(len(b)-1) for j in range(n)]); N=nr(d.reshape(-1,3)/np.array(sq)); C=np.array(col)*(1+.25*((R.reshape(-1)-1)/max(bump,1e-6))[:,None]*(1 if bump else 0)); o.put('m',P,N,F,C)
def pop(o,c,r,sd):
    q=np.random.default_rng(sd)
    for i in range(4): d=nr(q.normal(size=3)); ball(o,np.array(c)+d*r*.5,r*.62,(1.,.93,.74) if i else (.96,.74,.34),8,.16,sd+i)
def add(name,o):
    for m,q in o.done().items(): parts.append(dict(name='ax_'+name,mat='ax_'+name,pos=np.stack([q['P'][:,0],q['P'][:,2],-q['P'][:,1]],1),nrm=np.stack([q['N'][:,0],q['N'][:,2],-q['N'][:,1]],1),col=np.c_[np.clip(q['C'],0,1),np.ones(len(q['P']))],idx=q['F'],uv=q['UV']))
o=K(); lathe(o,'m',[(.02,-.46),(.24,-.47),(.42,-.34),(.50,-.06),(.47,.20),(.34,.39),(.14,.40),(.03,.33)],(0,0,0),22,(.80,.045,.06)); lathe(o,'m',[(.02,-.475),(.26,-.49),(.45,-.36),(.47,-.26)],(0,0,0),22,(.55,.03,.05)); lathe(o,'m',[(.055,.30),(.055,.98),(.0,1.0)],(0,0,0),8,(.90,.74,.48)); add('berry',o)
o=K(); h=np.linspace(-.48,.48,15); r=.02+np.sqrt(np.clip(1-(h/.49)**2,0,1))*.27*(1-.22*np.exp(-(h/.13)**2)); lathe(o,'m',np.c_[r,h],(0,0,0),18,(.80,.58,.30)); 
for i in range(9): a=i/9*2*math.pi; lathe(o,'m',[(.018,-.36),(.022,0),(.018,.36)],(math.cos(a)*.245,math.sin(a)*.245,0),5,(.64,.43,.20))
add('seed',o)
o=K()
for i in range(20): z=1-2*(i+.5)/20; a=i*2.39996; s=math.sqrt(1-z*z); pop(o,(s*math.cos(a)*.23,s*math.sin(a)*.23,z*.23),.15,i)
add('pea',o)
o=K(); n=10      # the carton: cream and blue stripes, flared, scalloped lip
for side in range(4):
    a=side*math.pi/2; R=np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]]).T; hw=.86 if side%2==0 else .50; d=.50 if side%2==0 else .86
    for i in range(n): x0=-1+2*i/n; x1=-1+2*(i+1)/n; c=(.95,.90,.78) if i%2 else (.13,.30,.56); q=np.array([[x0*hw*.86,-d*.86,0],[x1*hw*.86,-d*.86,0],[x1*hw,-d,.78],[(x0+x1)/2*hw,-d,.86],[x0*hw,-d,.78]])@R.T; N=np.tile(np.array([0,-1,-.12])@R.T,(5,1)); o.put('m',q,N,[[0,1,2],[0,2,3],[0,3,4]],c)
q=np.array([[-.74,-.43,.0],[.74,-.43,.0],[.74,.43,.0],[-.74,.43,.0]]); o.put('m',q,np.tile([0,0,-1.],(4,1)),[[0,2,1],[0,3,2]],(.8,.75,.65))
for i in range(34): pop(o,(rng.uniform(-.68,.68),rng.uniform(-.34,.34),.80+rng.uniform(-.05,.14)),.17,50+i)
add('roll',o); glq.write('/home/claude/super-fungo/models/ant_fair.json',parts); print(sum(len(p['idx']) for p in parts),'tris')
