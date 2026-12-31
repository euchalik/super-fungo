"""what the ants carry, kick and throw (models/bq3_props.json), lit live"""
import food as FD, glq, numpy as np, math; from food import *
def roll_(): r=rnd(3); P,N,F=solid(rollshape(r,.95),(-1.1,-1.1,-.7),(1.1,1.1,1.0),.07,2600); d=Dish(); d.put('roll',P+[0,0,.475],F,N,crust(P,N,sd=5)); return d
def berry_(): d=Dish(); berry(d,(0,0,0),.50,3,.0); return d
def pea_(): d=Dish(); s=rv([(0,-1),(.5,-.87),(.87,-.5),(1,0),(.87,.5),(.5,.87),(0,1)],20,.3); d.put('fruit',s.V*.36,s.F,None,(.42,.62,.20)); return d
def seed_():
    d=Dish(); f=lambda p:ell(p,(0,0,0),(.60*1.,.34,.24))+.10*np.maximum(0,p[...,0])*.6; P,N,F=solid(f,(-.8,-.5,-.4),(.8,.5,.4),.045,1200); a=np.arctan2(P[:,2]*1.4,P[:,1]); st=sstep(.15,.45,np.abs(np.sin(a*4.))); d.put('fruit',P,F,N,mix((.90,.86,.76),(.10,.09,.09),st)); return d
def petal_():
    d=Dish(); f=lambda p:(lambda u,w:smax(np.abs(p[...,2]-.18-.10*p[...,0]**2*.45-.16*(p[...,1]/np.maximum(w,.1))**2)-.075,(np.abs(p[...,1])-w)*.8,.06))(None,.78*np.sqrt(np.clip(1-(np.abs(p[...,0])/1.72)**2.6,0,1))); P,N,F=solid(f,(-1.9,-1,-.1),(1.9,1,1.1),.06,2600); v=np.abs(np.sin(P[:,1]*14+P[:,0]))**5; d.put('petal',P,F,N,mix(mix((.98,.72,.06),(.90,.48,.03),np.clip((-P[:,0]-.6)/1.1,0,1)),(.86,.52,.04),v*.35)); return d
ps=[]; g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1)
for k,f in dict(roll=roll_,berry=berry_,pea=pea_,seed=seed_,petal=petal_).items():
    for m,(P,N,C,F) in f().join().items(): L=(np.full((len(P),1),1.05)*[1.05,1.,.92] if m=='petal' else (.62+.42*np.clip(N[:,2],-1,1)+.20*np.clip(-N[:,1],0,1))[:,None]*np.array([1.05,1.0,.92])); ps.append(dict(name=k,mat='px_%s__%s'%(k,m),pos=g(P),nrm=g(N),col=np.c_[np.sqrt(np.clip(L*C**2.2/4,0,1)),L.mean(1)/2],idx=F)); print(k,m,len(F),np.round(P.min(0),2),np.round(P.max(0),2))
glq.write(MD+'bq3_props.json',ps)
