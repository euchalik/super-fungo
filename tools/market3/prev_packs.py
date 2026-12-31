import sys; sys.path.insert(0,'.'); from stage import *; import packs as K, produce as P
fresh(); L=[K.carton(5.4,6.8,1.4,*K.ART['cereal']),K.can(K.G(2,2,2)),K.can(K.G(0,2,2),R=.9,H=3.2,soda=True),K.bottle(K.G(0,2,2),R=1.45,H=8.3),K.bottle(K.PK(36),kind='glass',R=.95,H=6.6,col=(.25,.10,.03),cap=(.8,.65,.2)),K.bag(K.BAG(2)),K.jug(K.PK(56),col=(.12,.33,.72)),K.milk(),
 K.tub(K.NB['tub']),K.jar(),K.bread(),K.cheese(),K.eggs(),K.bar(0),K.gum(0),K.gum(4),K.mag(3),K.carton(7,1.1,5,K.ART['pizza'][1],K.ART['pizza'][1],K.ART['pizza'][0],tsub=(0,0,1,1)),K.carton(4,2,3.5,*K.ART['pops'],fsub=(.05,.55,.95,.95)),K.carton(3.4,4.4,1.4,*K.ART['broc']),K.carton(5,5,1.5,K.NN(8)),K.bag(K.PK(46))]
x=0;row=0
for i,d in enumerate(L):
    V=np.vstack([p.V for p in d.values()]); w=np.ptp(V[:,0])
    if x+w>31: x=0; row+=1
    M=rot_z(.30)
    for m,p in d.items(): ob(str(i)+m,p.xf(M=M,t=(x+w/2,0,-row*9.2)),m)
    x+=w+1.1
f=box(30,.1,30).xf(t=(15,7,-8)); f.UV=P.uvc('char',np.full(len(f.V),.5),np.full(len(f.V),.5)); ob('w',f,'F_matte',False)
world(k=.7); area(15,-16,20,30,8,9500,(1,.95,.88),(.75,0,0)); area(-14,-10,2,4,20,1500,(.8,.9,1),(1.2,0,-1.0))
render('/tmp/pr.png',(15,-62,-3),(15,0,-6),1500,1350,26,64,'Standard')
