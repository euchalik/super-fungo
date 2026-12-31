import sys; from lit import *; import kitchen as K; from lit import KIND
KIND.update(stone=(1,1,1,.3,0),peel=(1,1,1,.45,0),leafk=(1,1,1,.5,0),bread=(1,1,1,.85,0),bean=(1,1,1,.45,0),pasta=(1,1,1,.6,0),woodx=(1,1,1,.5,0),tea=(1,1,1,.1,0),towel=(1,1,1,.95,0))
fresh(); B=K.build(); print({k:len(p.F) for k,p in B.items()},sum(len(p.F) for p in B.values()))
[ob(k,p,k) for k,p in B.items() if k!='glass']; evening()
for i,(x,w) in enumerate(((8,46),(48,46),(105,52),(166,56),(212,40),(250,40))): cam((x,20,30),(x,118,19),760,440,2*math.degrees(math.atan(w*.58/2/98))); shot('/tmp/k%d.png'%i,28,0.)
