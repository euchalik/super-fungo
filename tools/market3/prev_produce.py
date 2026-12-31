import sys; sys.path.insert(0,'.'); from stage import *; import produce as P
fresh(); L=[('apple',P.apple(1,2)),('pink',P.apple(2,2,'pink')),('green',P.apple(3,2,'green')),('or',P.orange(1,2)),('cut',P.halfcut()),('lem',P.orange(1,2,'lemon')),('lime',P.orange(1,2,'lime')),('tom',P.tomato(1,2)),('on',P.onion(1,2)),('onr',P.onion(2,2,'r')),('pot',P.potato(1,2)),
 ('cab',P.lettuceish(1,2)),('mel',P.watermelon(1,2,3.2,2.3)),('bun',P.bunch(1,lod=2)),('pine',P.pineapple(1,2)),('pep',P.pepper(1,2)),('leaf',P.leafy(1,2)),('car',P.carrot(1)),('cant',P.cantaloupe(1,2,1.8)),('egg',P.eggplant(1,2)),('pear',P.pear(1,2)),('cutm',P.halfcut('melon',1,2.2))]
x=0;row=0
for i,(n,d) in enumerate(L):
    V=np.vstack([p.V for p in d.values()]); w=np.ptp(V[:,0]); 
    if x+w>25: x=0; row+=1
    M=rot_x(-1.0) if n.startswith('cut') else np.eye(3); V=V@M.T
    for m,p in d.items(): ob(n+m,p.xf(M=M,t=(x-V[:,0].min(),0,-V[:,2].min()-row*6.2)),m)
    x+=w+.5
f=box(20,.1,20).xf(t=(12,6,-8)); f.UV=P.uvc('char',np.full(len(f.V),.5),np.full(len(f.V),.5)); ob('w',f,'F_matte',False)
world(k=.6); area(12,-14,16,24,6,5200,(1,.95,.88),(-.75,0,0) if 0 else (.75,0,0)); area(-12,-8,4,4,16,900,(.8,.9,1),(1.2,0,-1.0))
render('/tmp/pr.png',(12,-46,-5),(12,0,-6.5),1500,1300,28,64)
