from lit import *; import kitchen as K
fresh(); [ob(k,p,k) for k,p in K.build().items()]; evening()
t=grid=K.grid((-60,-14,0),(400,0,0),(0,84,0),4,2); t.C[:]=.9; ob('table',t,'quartz')
cam((66,-150,26),(66,134,22),1500,640,21); shot('/tmp/k1.png',40,0.)
cam((14,-24,6),(14,134,6),393,800,30); shot('/tmp/k2.png',48,0.); cam((160,-24,6),(160,134,6),393,800,30); shot('/tmp/k3.png',48,0.); cam((85,-24,80),(85,134,80),393,800,30); shot('/tmp/k4.png',32,0.)
